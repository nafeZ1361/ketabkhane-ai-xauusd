"""ML-012 experiment runner: meta-labeling classifier with strict config,
chronological purged splits, and always-on JSON + manifest evidence.

This module completes the ML-012 item from
``MASTER_REMAINING_WORK_EXECUTION_PLAN_20261218.md`` (section 8, ML
Education), which recorded three defects in the earlier runner attempt:

1. a configuration-key error (the runner read a misspelled/absent key),
2. a string/numeric comparison issue (config values compared as strings),
3. missing final JSON/manifest evidence.

Each defect is removed by design here and pinned by regression tests in
``tests/test_ml012_runner.py``:

1. Config is validated against a closed schema *before* any data is read;
   an unknown or misspelled key fails immediately, naming the key.
2. Numeric config values must be real JSON numbers (int/float, never bool,
   never str, never NaN/Inf); all downstream comparisons operate on
   validated numbers only.
3. A successful run always writes strict JSON (result + model) and a
   SHA-256 manifest; a failed run writes nothing claimable. Existing
   evidence files are never overwritten.

Research only: the output carries ``execution_authority: NONE``. No
prediction from this module may be consumed as a trading signal, and no
code path here connects to a broker or terminal.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path

from .. import __version__
from ..fracdiff import frac_diff_ffd
from ..meta_labeling import get_triple_barriers
from ..regime import calculate_atr
from ..report import dumps_strict, sha256_file
from ..schema import load_candles
from ..strategies import sma
from ..validation import validate

EXECUTION_AUTHORITY = "NONE"


class RunnerError(ValueError):
    """Raised when the experiment cannot run or cannot be evaluated honestly."""


_CONFIG_SCHEMA = {
    # key: (kind, default)  kind in {"int", "float"}
    "d": ("float", 0.5),
    "thres": ("float", 1e-4),
    "pt_points": ("float", 150.0),
    "sl_points": ("float", 100.0),
    "point_size": ("float", 0.01),
    "max_holding_bars": ("int", 1440),
    "event_step": ("int", 1),
    "fast_window": ("int", 5),
    "slow_window": ("int", 20),
    "atr_period": ("int", 14),
    "train_fraction": ("float", 0.6),
    "val_fraction": ("float", 0.2),
    "test_fraction": ("float", 0.2),
    "min_train_events": ("int", 30),
    "min_val_events": ("int", 10),
    "min_test_events": ("int", 10),
    "learning_rate": ("float", 0.1),
    "epochs": ("int", 300),
    "l2": ("float", 1e-4),
    "seed": ("int", 42),
}


def validate_config(raw) -> dict:
    """Validate a raw config mapping against the closed schema.

    Unknown keys, missing type-correct values, booleans, numeric strings
    and non-finite numbers are all rejected with the offending key named.
    Returns a plain dict of validated values (ints stay int, floats float).
    """
    if not isinstance(raw, dict):
        raise RunnerError(f"config must be a JSON object, got {type(raw).__name__}")
    unknown = sorted(set(raw) - set(_CONFIG_SCHEMA))
    if unknown:
        raise RunnerError(
            "unknown config key(s): " + ", ".join(unknown)
            + " (known keys: " + ", ".join(sorted(_CONFIG_SCHEMA)) + ")")
    cfg = {}
    for key, (kind, default) in _CONFIG_SCHEMA.items():
        value = raw.get(key, default)
        if isinstance(value, bool):
            raise RunnerError(f"config key {key!r} must be a number, got bool")
        if kind == "int":
            if not isinstance(value, int):
                raise RunnerError(
                    f"config key {key!r} must be an integer, got {type(value).__name__}: {value!r}")
            cfg[key] = value
        else:
            if isinstance(value, str):
                raise RunnerError(
                    f"config key {key!r} must be a number, got string {value!r} "
                    "(numeric strings are rejected: comparisons must be numeric)")
            if not isinstance(value, (int, float)):
                raise RunnerError(
                    f"config key {key!r} must be a number, got {type(value).__name__}: {value!r}")
            number = float(value)
            if not math.isfinite(number):
                raise RunnerError(f"config key {key!r} must be finite, got {number!r}")
            cfg[key] = number
    _check_ranges(cfg)
    return cfg


def _check_ranges(cfg: dict) -> None:
    def require(cond, msg):
        if not cond:
            raise RunnerError(msg)

    require(0.0 < cfg["d"] <= 1.0, "config 'd' must be in (0, 1]")
    require(cfg["thres"] > 0, "config 'thres' must be positive")
    require(cfg["pt_points"] >= 0 and cfg["sl_points"] >= 0,
            "config 'pt_points'/'sl_points' must not be negative")
    require(cfg["point_size"] > 0, "config 'point_size' must be positive")
    require(cfg["max_holding_bars"] >= 1, "config 'max_holding_bars' must be >= 1")
    require(cfg["event_step"] >= 1, "config 'event_step' must be >= 1")
    require(1 <= cfg["fast_window"] < cfg["slow_window"],
            "config requires 1 <= 'fast_window' < 'slow_window'")
    require(cfg["atr_period"] >= 1, "config 'atr_period' must be >= 1")
    total = cfg["train_fraction"] + cfg["val_fraction"] + cfg["test_fraction"]
    require(abs(total - 1.0) <= 1e-9, f"split fractions must sum to 1.0, got {total!r}")
    for key in ("train_fraction", "val_fraction", "test_fraction"):
        require(0.0 < cfg[key] < 1.0, f"config {key!r} must be in (0, 1)")
    for key in ("min_train_events", "min_val_events", "min_test_events"):
        require(cfg[key] >= 2, f"config {key!r} must be >= 2 (single-class splits are unevaluable)")
    require(cfg["learning_rate"] > 0, "config 'learning_rate' must be positive")
    require(cfg["epochs"] >= 1, "config 'epochs' must be >= 1")
    require(cfg["l2"] >= 0, "config 'l2' must not be negative")


def load_config_file(path) -> dict:
    path = Path(path)
    if not path.is_file():
        raise RunnerError(f"config file not found: {path}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RunnerError(f"config file is not valid JSON: {exc}") from exc
    return validate_config(raw)


FEATURE_NAMES = ("fracdiff", "ma_distance", "atr_momentum", "range_ratio")


def _build_events(candles, cfg):
    """Causal features + triple-barrier labels for sampled event bars."""
    closes = [c.close for c in candles]
    fd = frac_diff_ffd(closes, cfg["d"], cfg["thres"])
    fast = sma(closes, cfg["fast_window"])
    slow = sma(closes, cfg["slow_window"])
    atr = calculate_atr(candles, cfg["atr_period"])
    period = cfg["atr_period"]

    starts = range(0, len(candles), cfg["event_step"])
    barriers = {ev.entry_index - 1: ev for ev in get_triple_barriers(
        candles, list(starts), pt_points=cfg["pt_points"], sl_points=cfg["sl_points"],
        max_holding_bars=cfg["max_holding_bars"], point_size=cfg["point_size"])}

    events = []  # dicts: index, entry_index, exit_index, features, label
    skipped_warmup = 0
    for idx in starts:
        ev = barriers.get(idx)
        if ev is None:
            continue  # event too close to the end to label
        if fd[idx] is None or fast[idx] is None or slow[idx] is None or atr[idx] is None or idx < period:
            skipped_warmup += 1
            continue
        atr_value = atr[idx]
        if atr_value <= 0:
            skipped_warmup += 1
            continue
        lo = max(0, idx - 4)
        recent_range = sum(candles[i].high - candles[i].low for i in range(lo, idx + 1)) / (idx + 1 - lo)
        features = (
            fd[idx],
            (fast[idx] - slow[idx]) / closes[idx],
            (closes[idx] - closes[idx - period]) / atr_value,
            recent_range / atr_value,
        )
        if not all(math.isfinite(v) for v in features):
            raise RunnerError(f"non-finite feature computed at index {idx}: {features!r}")
        events.append({
            "index": idx,
            "entry_index": ev.entry_index,
            "exit_index": ev.exit_index,
            "features": features,
            "label": ev.label,
        })
    return events, skipped_warmup


def _split_events(events, cfg):
    """Chronological split with purge of label windows crossing boundaries."""
    n = len(events)
    n_train = int(n * cfg["train_fraction"])
    n_val = int(n * cfg["val_fraction"])
    train = events[:n_train]
    val = events[n_train:n_train + n_val]
    test = events[n_train + n_val:]
    if not val or not test:
        raise RunnerError(f"not enough events to form splits: total={n}")
    val_entry_start = val[0]["entry_index"]
    test_entry_start = test[0]["entry_index"]
    purged_train = [e for e in train if e["exit_index"] >= val_entry_start]
    train = [e for e in train if e["exit_index"] < val_entry_start]
    purged_val = [e for e in val if e["exit_index"] >= test_entry_start]
    val = [e for e in val if e["exit_index"] < test_entry_start]
    return train, val, test, len(purged_train) + len(purged_val)


def _standardize(train_events, split_events):
    dim = len(FEATURE_NAMES)
    means, stds = [], []
    for j in range(dim):
        column = [e["features"][j] for e in train_events]
        mean = sum(column) / len(column)
        var = sum((v - mean) ** 2 for v in column) / len(column)
        std = math.sqrt(var)
        if std <= 0 or not math.isfinite(std):
            raise RunnerError(f"feature {FEATURE_NAMES[j]!r} is constant on the train split")
        means.append(mean)
        stds.append(std)

    def transform(evts):
        return [[(e["features"][j] - means[j]) / stds[j] for j in range(dim)] for e in evts]

    return means, stds, transform


def _sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def validate_prediction(value) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RunnerError(f"prediction must be a number, got {type(value).__name__}")
    p = float(value)
    if not math.isfinite(p) or not 0.0 <= p <= 1.0:
        raise RunnerError(f"prediction out of range [0, 1]: {p!r}")
    return p


def _predict_row(weights, bias, row) -> float:
    if not all(math.isfinite(v) for v in row):
        raise RunnerError(f"non-finite feature row rejected: {row!r}")
    z = bias + sum(w * x for w, x in zip(weights, row))
    return validate_prediction(_sigmoid(z))


def _train_logistic(X, y, cfg):
    dim = len(X[0])
    weights = [0.0] * dim
    bias = 0.0
    lr = cfg["learning_rate"]
    l2 = cfg["l2"]
    n = len(X)
    for _ in range(cfg["epochs"]):
        grad_w = [0.0] * dim
        grad_b = 0.0
        for xi, yi in zip(X, y):
            err = _sigmoid(bias + sum(w * x for w, x in zip(weights, xi))) - yi
            for j in range(dim):
                grad_w[j] += err * xi[j]
            grad_b += err
        for j in range(dim):
            weights[j] -= lr * (grad_w[j] / n + l2 * weights[j])
        bias -= lr * grad_b / n
    if not all(math.isfinite(w) for w in weights) or not math.isfinite(bias):
        raise RunnerError("training diverged to non-finite weights (fail-closed, no model emitted)")
    return weights, bias


def _auc(scores, labels):
    # Mann-Whitney rank AUC with average ranks for ties.
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    ranks = [0.0] * len(scores)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and scores[order[j + 1]] == scores[order[i]]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0  # 1-based average rank
        for k in range(i, j + 1):
            ranks[order[k]] = avg_rank
        i = j + 1
    pos = sum(labels)
    neg = len(labels) - pos
    rank_sum_pos = sum(r for r, lab in zip(ranks, labels) if lab == 1)
    return (rank_sum_pos - pos * (pos + 1) / 2.0) / (pos * neg)


def _metrics(scores, labels):
    tp = fp = tn = fn = 0
    for p, y in zip(scores, labels):
        pred = 1 if p >= 0.5 else 0
        if pred == 1 and y == 1:
            tp += 1
        elif pred == 1:
            fp += 1
        elif y == 1:
            fn += 1
        else:
            tn += 1
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    brier = sum((p - y) ** 2 for p, y in zip(scores, labels)) / len(labels)
    bins = []
    for b in range(5):
        lo, hi = b / 5.0, (b + 1) / 5.0
        members = [(p, y) for p, y in zip(scores, labels)
                   if (lo <= p < hi) or (b == 4 and p == 1.0)]
        if members:
            bins.append({
                "range": [round(lo, 2), round(hi, 2)],
                "count": len(members),
                "mean_predicted": round(sum(p for p, _ in members) / len(members), 6),
                "observed_rate": round(sum(y for _, y in members) / len(members), 6),
            })
        else:
            bins.append({"range": [round(lo, 2), round(hi, 2)], "count": 0,
                         "mean_predicted": None, "observed_rate": None})
    result = {
        "n": len(labels),
        "positives": sum(labels),
        "accuracy": round((tp + tn) / len(labels), 6),
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "roc_auc": round(_auc(scores, labels), 6),
        "brier": round(brier, 6),
        "confusion": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "calibration_5bin": bins,
    }
    for key in ("accuracy", "precision", "recall", "f1", "roc_auc", "brier"):
        if not math.isfinite(result[key]):
            raise RunnerError(f"non-finite metric {key}: evaluation is invalid, refusing to emit it")
    return result


def _check_split(name, evts, minimum):
    if len(evts) < minimum:
        raise RunnerError(
            f"{name} split has {len(evts)} events (< minimum {minimum}): refusing to evaluate on too little data")
    labels = {e["label"] for e in evts}
    if len(labels) < 2:
        raise RunnerError(
            f"{name} split is single-class (labels={sorted(labels)}): metrics would be meaningless, refusing")


def run_experiment(candles, raw_config=None) -> dict:
    """Run the full experiment in memory and return the result payload.

    Raises RunnerError on any integrity problem; never returns partial or
    placeholder metrics.
    """
    cfg = validate_config({} if raw_config is None else raw_config)
    if not candles:
        raise RunnerError("no candles: refusing to run ML experiment on empty input")
    report = validate(candles)
    if report.fatal:
        raise RunnerError(
            "data validation failed (fatal): " + ", ".join(sorted({i.code for i in report.issues})))

    events, skipped_warmup = _build_events(candles, cfg)
    if len(events) < cfg["min_train_events"] + cfg["min_val_events"] + cfg["min_test_events"]:
        raise RunnerError(
            f"only {len(events)} usable events after warmup; need at least "
            f"{cfg['min_train_events'] + cfg['min_val_events'] + cfg['min_test_events']}")
    train, val, test, purged = _split_events(events, cfg)
    _check_split("train", train, cfg["min_train_events"])
    _check_split("val", val, cfg["min_val_events"])
    _check_split("test", test, cfg["min_test_events"])

    means, stds, transform = _standardize(train, train)
    X_train = transform(train)
    y_train = [e["label"] for e in train]
    weights, bias = _train_logistic(X_train, y_train, cfg)

    def scores(evts):
        return [_predict_row(weights, bias, row) for row in transform(evts)]

    model_payload = {
        "model_version": None,  # filled below from canonical hash
        "kind": "logistic_regression_meta_labeler",
        "features": list(FEATURE_NAMES),
        "weights": weights,
        "bias": bias,
        "feature_mean": means,
        "feature_std": stds,
        "threshold": 0.5,
        "execution_authority": EXECUTION_AUTHORITY,
    }
    canonical = json.dumps(model_payload_without_version(model_payload), sort_keys=True,
                           allow_nan=False, ensure_ascii=False)
    model_version = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    model_payload["model_version"] = model_version

    def split_info(evts):
        return {
            "events": len(evts),
            "positives": sum(e["label"] for e in evts),
            "first_index": evts[0]["index"],
            "last_exit_index": max(e["exit_index"] for e in evts),
        }

    result = {
        "schema": "ml012-result/v1",
        "status": "OK",
        "task": "ML-012",
        "execution_authority": EXECUTION_AUTHORITY,
        "package_version": __version__,
        "python_version": sys.version.split()[0],
        "seed": cfg["seed"],
        "config": cfg,
        "dataset": {
            "rows": len(candles),
            "first_time_utc": candles[0].time.isoformat(),
            "last_time_utc": candles[-1].time.isoformat(),
        },
        "events": {
            "labeled": len(events),
            "skipped_warmup": skipped_warmup,
            "purged_boundary": purged,
        },
        "splits": {"train": split_info(train), "val": split_info(val), "test": split_info(test)},
        "metrics": {
            "train": _metrics(scores(train), y_train),
            "val": _metrics(scores(val), [e["label"] for e in val]),
            "test": _metrics(scores(test), [e["label"] for e in test]),
        },
        "model_version": model_version,
        "limitations": [
            "Research prototype on provided candles only; not validated on real market data unless the input dataset carries verified provenance.",
            "Triple-barrier labels assume stop-loss fills first when one bar touches both barriers (conservative).",
            "Logistic regression on 4 causal features; no hyperparameter search was performed.",
            "Costs, spread and slippage are not modeled in labels; probabilities are not tradable signals.",
            "Model output has execution_authority NONE and must pass Guardian validation before any other use.",
        ],
    }
    return {"result": result, "model": model_payload}


def model_payload_without_version(model_payload: dict) -> dict:
    clone = dict(model_payload)
    clone.pop("model_version", None)
    return clone



def validate_model_payload(payload: dict) -> dict:
    """Validate a serialized ML-012 model and its content-addressed version."""
    if not isinstance(payload, dict):
        raise RunnerError("model must be a JSON object")
    required = {"model_version", "kind", "features", "weights", "bias",
                "feature_mean", "feature_std", "threshold", "execution_authority"}
    if set(payload) != required:
        raise RunnerError(
            f"model schema mismatch: missing={sorted(required - set(payload))}, "
            f"extra={sorted(set(payload) - required)}")
    if payload["kind"] != "logistic_regression_meta_labeler":
        raise RunnerError("unsupported model kind")
    if payload["features"] != list(FEATURE_NAMES):
        raise RunnerError("model feature schema/version is incompatible")
    if payload["execution_authority"] != EXECUTION_AUTHORITY:
        raise RunnerError("model execution_authority must be NONE")
    dim = len(FEATURE_NAMES)
    for key in ("weights", "feature_mean", "feature_std"):
        values = payload[key]
        if not isinstance(values, list) or len(values) != dim:
            raise RunnerError(f"model {key} must contain exactly {dim} values")
        if any(isinstance(v, bool) or not isinstance(v, (int, float))
               or not math.isfinite(float(v)) for v in values):
            raise RunnerError(f"model {key} contains a non-finite or non-numeric value")
    if any(float(v) <= 0 for v in payload["feature_std"]):
        raise RunnerError("model feature_std values must be positive")
    for key in ("bias", "threshold"):
        value = payload[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise RunnerError(f"model {key} must be finite numeric")
    if not 0.0 <= float(payload["threshold"]) <= 1.0:
        raise RunnerError("model threshold must be in [0, 1]")
    version = payload["model_version"]
    if not isinstance(version, str) or len(version) != 64:
        raise RunnerError("model_version must be a SHA-256 hex digest")
    try:
        int(version, 16)
    except ValueError as exc:
        raise RunnerError("model_version must be a SHA-256 hex digest") from exc
    canonical = json.dumps(model_payload_without_version(payload), sort_keys=True,
                           allow_nan=False, ensure_ascii=False)
    actual = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if actual != version:
        raise RunnerError("model content hash does not match model_version")
    return payload


def load_model(path, *, expected_sha256: str | None = None) -> dict:
    """Load a saved model, optionally checking an externally pinned file digest.

    The embedded model_version detects accidental content changes. Callers
    requiring an external integrity anchor should supply expected_sha256 from
    a trusted source; a manifest stored beside the model is not itself a
    signature or trust anchor.
    """
    path = Path(path)
    if not path.is_file():
        raise RunnerError(f"model file not found: {path}")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise RunnerError(f"model file cannot be read: {path}: {exc}") from exc
    if expected_sha256 is not None:
        if (not isinstance(expected_sha256, str) or len(expected_sha256) != 64
                or any(char not in "0123456789abcdef" for char in expected_sha256)):
            raise RunnerError("expected_sha256 must be a lowercase SHA-256 hex digest")
        actual_sha256 = hashlib.sha256(raw).hexdigest()
        if actual_sha256 != expected_sha256:
            raise RunnerError("model file SHA-256 does not match expected_sha256")
    try:
        payload = json.loads(
            raw.decode("utf-8"),
            parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise RunnerError(f"model file is not strict UTF-8 JSON: {exc}") from exc
    return validate_model_payload(payload)


def predict_model(model, feature_rows) -> list[float]:
    """Predict probabilities from raw, ordered ML-012 feature rows.

    Rows must follow FEATURE_NAMES order. The model's training-only scaler is
    applied internally. This research API does not authorize trading signals.
    """
    payload = load_model(model) if isinstance(model, (str, Path)) else validate_model_payload(model)
    if not isinstance(feature_rows, (list, tuple)):
        raise RunnerError("feature_rows must be a sequence of rows")
    means, stds = payload["feature_mean"], payload["feature_std"]
    predictions = []
    for row_index, row in enumerate(feature_rows):
        if not isinstance(row, (list, tuple)) or len(row) != len(FEATURE_NAMES):
            raise RunnerError(
                f"feature row {row_index} must contain {len(FEATURE_NAMES)} values in {FEATURE_NAMES} order")
        scaled = []
        for j, value in enumerate(row):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                raise RunnerError(f"feature row {row_index} contains a non-finite or non-numeric value")
            scaled.append((float(value) - float(means[j])) / float(stds[j]))
        predictions.append(_predict_row(payload["weights"], payload["bias"], scaled))
    return predictions



def run_experiment_file(csv_path, out_dir, raw_config=None) -> dict:
    """Run the experiment and atomically publish a complete evidence directory.

    Result, model and manifest are staged together. A single same-filesystem
    directory rename publishes the complete set; a crash before that rename
    leaves no final output directory. Existing non-empty output is never changed.
    """
    csv_path = Path(csv_path)
    if not csv_path.is_file():
        raise RunnerError(f"input file not found: {csv_path}")
    out_dir = Path(out_dir)
    parent = out_dir.parent
    parent.mkdir(parents=True, exist_ok=True)
    lock_path = parent / f".{out_dir.name}.ml012-publication.lock"
    try:
        lock_fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise RunnerError(f"another ML-012 publication is in progress (lock exists): {lock_path}") from exc

    try:
        had_empty_output = out_dir.exists()
        if had_empty_output:
            if not out_dir.is_dir() or any(out_dir.iterdir()):
                raise RunnerError(f"refusing to overwrite non-empty output directory: {out_dir}")

        candles = load_candles(csv_path)
        outcome = run_experiment(candles, raw_config)
        result = outcome["result"]
        result["dataset"]["path"] = csv_path.name
        result["dataset"]["sha256"] = sha256_file(csv_path)

        strict_json = lambda value: json.loads(
            value, parse_constant=lambda token: (_ for _ in ()).throw(ValueError(token)))
        result_text = dumps_strict(result, indent=2) + "\n"
        model_text = dumps_strict(outcome["model"], indent=2) + "\n"
        strict_json(result_text)
        validate_model_payload(strict_json(model_text))

        with tempfile.TemporaryDirectory(prefix=f".{out_dir.name}.ml012-stage-", dir=parent) as stage_name:
            stage = Path(stage_name)
            result_path = stage / "ml012_result.json"
            model_path = stage / "ml012_model.json"
            manifest_path = stage / "ml012_manifest.json"
            result_path.write_text(result_text, encoding="utf-8", newline="\n")
            model_path.write_text(model_text, encoding="utf-8", newline="\n")
            manifest = {
                "schema": "ml012-manifest/v1",
                "task": "ML-012",
                "execution_authority": EXECUTION_AUTHORITY,
                "input": {"path": csv_path.name, "sha256": result["dataset"]["sha256"]},
                "outputs": {
                    "result": {"path": result_path.name, "sha256": sha256_file(result_path)},
                    "model": {"path": model_path.name, "sha256": sha256_file(model_path)},
                },
                "model_version": result["model_version"],
                "config_sha256": hashlib.sha256(
                    json.dumps(result["config"], sort_keys=True, allow_nan=False).encode("utf-8")).hexdigest(),
            }
            manifest_text = dumps_strict(manifest, indent=2) + "\n"
            manifest_path.write_text(manifest_text, encoding="utf-8", newline="\n")
            if sha256_file(result_path) != manifest["outputs"]["result"]["sha256"]:
                raise RunnerError("staged result hash verification failed")
            if sha256_file(model_path) != manifest["outputs"]["model"]["sha256"]:
                raise RunnerError("staged model hash verification failed")
            strict_json(manifest_text)

            # Remove only a pre-existing empty directory, then atomically publish
            # the fully populated staging directory in one filesystem operation.
            if out_dir.exists():
                out_dir.rmdir()
            try:
                os.rename(stage, out_dir)
            except OSError:
                # Restore only a directory that existed before this invocation.
                if had_empty_output and not out_dir.exists():
                    out_dir.mkdir()
                raise

        return {
            "result_path": out_dir / "ml012_result.json",
            "model_path": out_dir / "ml012_model.json",
            "manifest_path": out_dir / "ml012_manifest.json",
            "result": result,
            "model": outcome["model"],
            "manifest": manifest,
        }
    finally:
        os.close(lock_fd)
        try:
            lock_path.unlink()
        except FileNotFoundError:
            pass


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="ml012-runner", description="ML-012 meta-labeling experiment runner (research only)")
    parser.add_argument("--csv", required=True, help="input CSV/TSV candles file")
    parser.add_argument("--out", required=True, help="output directory (must not already contain ml012 evidence)")
    parser.add_argument("--config", default=None, help="optional JSON config file (strict schema)")
    args = parser.parse_args(argv)
    try:
        raw = json.loads(Path(args.config).read_text(encoding="utf-8")) if args.config else {}
        cfg = validate_config(raw)
        outcome = run_experiment_file(args.csv, args.out, cfg)
    except RunnerError as exc:
        print(f"ml012 error: {exc}", file=sys.stderr)
        return 2
    except (ValueError, OSError) as exc:
        print(f"ml012 error: {exc}", file=sys.stderr)
        return 2
    test = outcome["result"]["metrics"]["test"]
    print("OK")
    print(f"model_version: {outcome['result']['model_version']}")
    print(f"test n={test['n']} accuracy={test['accuracy']} f1={test['f1']} roc_auc={test['roc_auc']} brier={test['brier']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
