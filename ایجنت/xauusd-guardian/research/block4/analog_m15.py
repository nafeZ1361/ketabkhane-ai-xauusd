"""Block 4: M15 analog report with purge, k>=20, baseline and OOS calibration."""

from __future__ import annotations

import argparse
import json
import math
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

WINDOW = 16
HORIZON = 8
K = 20
TRAIN_FRACTION = 0.7
STEP = 20


def load_m5(db: Path, symbol: str = "XAUUSD."):
    uri = quote(str(db.resolve()).replace("\\", "/"), safe="/:")
    conn = sqlite3.connect(f"file:{uri}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT time_utc,open,high,low,close,tick_volume,spread_points FROM bars "
            "WHERE timeframe='M5' AND symbol=? ORDER BY time_utc",
            (symbol,),
        ).fetchall()
    finally:
        conn.close()
    return rows


def resample_m15(rows):
    buckets = {}
    order = []
    for ts, o, h, l, c, v, s in rows:
        dt = datetime.fromisoformat(ts)
        key = dt.replace(minute=(dt.minute // 15) * 15, second=0, microsecond=0)
        if key not in buckets:
            buckets[key] = [o, h, l, c, v, s]
            order.append(key)
        else:
            b = buckets[key]
            b[1] = max(b[1], h)
            b[2] = min(b[2], l)
            b[3] = c
            b[4] += v
            b[5] = max(b[5], s)
    keys = sorted(order)
    out = np.zeros((len(keys), 6), dtype=float)
    for i, k in enumerate(keys):
        out[i] = buckets[k]
    return keys, out


def causal_z(x: np.ndarray, warm: int = 200) -> np.ndarray:
    n = len(x)
    cs = np.cumsum(x)
    cs2 = np.cumsum(x * x)
    idx = np.arange(1, n + 1, dtype=float)
    mean = cs / idx
    var = np.maximum(cs2 / idx - mean**2, 1e-12)
    mean = np.concatenate(([0.0], mean[:-1]))
    sd = np.sqrt(np.concatenate(([1.0], var[:-1])))
    z = (x - mean) / sd
    z[:warm] = 0.0
    return z


def features(bars: np.ndarray) -> np.ndarray:
    close, high, low, open_, vol, spread = (bars[:, i] for i in range(6))
    n = len(close)
    ret1 = np.zeros(n)
    ret1[1:] = close[1:] / close[:-1] - 1.0
    ret4 = np.zeros(n)
    ret4[4:] = close[4:] / close[:-4] - 1.0
    ret16 = np.zeros(n)
    ret16[16:] = close[16:] / close[:-16] - 1.0
    vol16 = np.zeros(n)
    for i in range(16, n):
        vol16[i] = np.std(ret1[i - 15 : i + 1])
    tr = np.maximum(high - low, np.maximum(np.abs(high - np.roll(close, 1)), np.abs(low - np.roll(close, 1))))
    atr = np.zeros(n)
    for i in range(14, n):
        atr[i] = tr[i - 13 : i + 1].mean()
    atr_pct = np.divide(atr, close, out=np.zeros(n), where=close > 0)
    rng = np.divide(high - low, close, out=np.zeros(n), where=close > 0)
    body = np.divide(close - open_, high - low, out=np.zeros(n), where=(high - low) > 0)
    spread_pct = np.divide(spread * 0.01, close, out=np.zeros(n), where=close > 0)
    raw = np.column_stack([ret1, ret4, ret16, vol16, atr_pct, rng, body, spread_pct])
    return np.column_stack([causal_z(raw[:, i]) for i in range(raw.shape[1])])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "research" / "xauusd_research.sqlite3")
    parser.add_argument("--out", type=Path, default=ROOT / "research" / "block4" / "analog_report.json")
    parser.add_argument("--max-bars", type=int, default=80000)
    args = parser.parse_args(argv)

    keys, bars = resample_m15(load_m5(args.db))
    if len(bars) > args.max_bars:
        keys, bars = keys[-args.max_bars :], bars[-args.max_bars :]
    z = features(bars)
    n = len(bars)
    train_end = int(n * TRAIN_FRACTION)
    if train_end < WINDOW + HORIZON + K + 100:
        print(json.dumps({"status": "BLOCKED", "error": "not enough bars"}))
        return 2

    def windows(ends):
        return np.stack([z[t - WINDOW + 1 : t + 1].ravel() for t in ends])

    pool_ends = np.arange(WINDOW - 1, train_end - HORIZON - 1, 1)
    query_ends = np.arange(train_end, n - HORIZON - 1, STEP)
    x_pool = windows(pool_ends)
    x_query = windows(query_ends)
    fwd = np.zeros(n)
    fwd[: n - HORIZON] = bars[HORIZON:, 3] / bars[: n - HORIZON, 3] - 1.0

    from sklearn.neighbors import NearestNeighbors

    nn = NearestNeighbors(n_neighbors=K, algorithm="brute", metric="euclidean").fit(x_pool)
    dist, idx = nn.kneighbors(x_query)
    analog_fwd = fwd[pool_ends[idx]]
    pred_up = (analog_fwd > 0).mean(axis=1)
    realized = (fwd[query_ends] > 0).astype(float)
    baseline_p = float((fwd[pool_ends] > 0).mean())
    brier = float(np.mean((pred_up - realized) ** 2))
    brier_base = float(np.mean((baseline_p - realized) ** 2))

    bins = np.linspace(0, 1, 6)
    calibration = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        mask = (pred_up >= lo) & (pred_up < hi if hi < 1 else pred_up <= hi)
        if mask.sum() >= 20:
            calibration.append(
                {"bin": [round(lo, 2), round(hi, 2)], "n": int(mask.sum()), "predicted": float(pred_up[mask].mean()), "observed": float(realized[mask].mean())}
            )

    regime = {"method": "hmm+ruptures", "state": None, "p": None, "change_points": None}
    try:
        from hmmlearn.hmm import GaussianHMM

        sample = z[:train_end:3]
        hmm = GaussianHMM(n_components=3, covariance_type="diag", n_iter=50, random_state=42).fit(sample)
        states = hmm.predict(z)
        regime["state"] = int(states[-1])
        regime["p"] = float(hmm.predict_proba(z[-1:])[0].max())
    except Exception as exc:  # pragma: no cover - optional layer
        regime["hmm_error"] = str(exc)
    try:
        import ruptures as rpt

        vol = np.array([np.std(fwd[max(0, i - 16) : i + 1]) for i in range(16, train_end)])
        algo = rpt.Binseg(model="l2", min_size=200).fit(vol)
        regime["change_points"] = len(algo.predict(n_bkps=5))
    except Exception as exc:  # pragma: no cover - optional layer
        regime["ruptures_error"] = str(exc)

    out = {
        "status": "PASS",
        "symbol": "XAUUSD.",
        "timeframe": "M15",
        "bars": n,
        "window": WINDOW,
        "horizon": HORIZON,
        "purge": HORIZON,
        "k": K,
        "train_end_utc": keys[train_end].isoformat(),
        "query_points": int(len(query_ends)),
        "baseline_p_up": baseline_p,
        "predicted_p_up_mean": float(pred_up.mean()),
        "brier": brier,
        "brier_baseline": brier_base,
        "brier_skill": float(1 - brier / brier_base) if brier_base else None,
        "calibration": calibration,
        "regime": regime,
        "analog_distance_mean": float(dist.mean()),
        "limitations": [
            "k=20 and 7 causal features; distances are Euclidean on z-scored windows",
            "M15 resampled from M5; no interpolation",
            "purge = one horizon; overlapping windows remain correlated",
            "spread column max per bucket, not a fill model",
            "context only; not an order signal",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("status", "bars", "query_points", "brier", "brier_baseline", "brier_skill")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
