"""Append-only, hash-chained local research experiment ledger.

The ledger stores reproducibility metadata only. It never reads account data,
connects to MT5, or interprets a research run as trading authorization.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import date, datetime, timezone
import re
from pathlib import Path
from typing import Any


class ExperimentLedgerError(ValueError):
    pass


_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_COST_PROVENANCE_KEYS = {
    "status", "reason", "source_id", "document_sha256", "effective_from",
    "effective_to", "instrument", "account_type", "currency",
    "spread_basis", "spread_unit", "commission_basis", "commission_unit",
    "slippage_basis", "slippage_unit",
}


def _validate_cost_provenance(evidence: Any) -> None:
    if not isinstance(evidence, dict) or any(
        not isinstance(key, str) or not isinstance(value, str) or not value.strip()
        for key, value in evidence.items()
    ):
        raise ExperimentLedgerError("costs must be an object of non-empty string fields")
    if set(evidence) - _COST_PROVENANCE_KEYS:
        raise ExperimentLedgerError("costs contains unsupported provenance fields")
    status = evidence.get("status")
    if status == "UNVERIFIED":
        if not evidence.get("reason"):
            raise ExperimentLedgerError("UNVERIFIED costs require a reason")
        return
    if status != "VERIFIED":
        raise ExperimentLedgerError("costs.status must be VERIFIED or UNVERIFIED")
    required = _COST_PROVENANCE_KEYS - {"status", "reason"}
    missing = required - set(evidence)
    if missing:
        raise ExperimentLedgerError("VERIFIED costs are missing: " + ", ".join(sorted(missing)))
    if not _SHA256_RE.fullmatch(evidence["document_sha256"]):
        raise ExperimentLedgerError("costs.document_sha256 must be lowercase SHA-256")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", evidence["effective_from"]) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", evidence["effective_to"]):
        raise ExperimentLedgerError("costs effective dates must use YYYY-MM-DD")
    try:
        effective_from = date.fromisoformat(evidence["effective_from"])
        effective_to = date.fromisoformat(evidence["effective_to"])
    except ValueError as exc:
        raise ExperimentLedgerError("costs effective dates must use YYYY-MM-DD") from exc
    if effective_from > effective_to:
        raise ExperimentLedgerError("costs effective date range is reversed")


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ExperimentLedgerError(f"record is not canonical JSON: {exc}") from exc


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_ledger(path: str | Path) -> dict[str, Any]:
    ledger_path = Path(path)
    if not ledger_path.exists():
        return {"valid": True, "records": 0, "head_sha256": "0" * 64}
    previous = "0" * 64
    count = 0
    seen_ids: set[str] = set()
    with ledger_path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.endswith("\n"):
                raise ExperimentLedgerError(f"truncated ledger line {line_no}")
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ExperimentLedgerError(f"invalid JSON at line {line_no}") from exc
            if not isinstance(record, dict):
                raise ExperimentLedgerError(f"ledger record at line {line_no} must be a JSON object")
            claimed = record.pop("record_sha256", None)
            experiment_id = record.get("experiment_id")
            if not isinstance(experiment_id, str) or not experiment_id:
                raise ExperimentLedgerError(f"missing experiment_id at line {line_no}")
            if experiment_id in seen_ids:
                raise ExperimentLedgerError(f"duplicate experiment_id at line {line_no}")
            seen_ids.add(experiment_id)
            if record.get("previous_sha256") != previous:
                raise ExperimentLedgerError(f"hash-chain mismatch at line {line_no}")
            # A valid hash chain alone does not establish semantic schema compliance.
            _validate_cost_provenance(record.get("costs"))
            actual = hashlib.sha256(_canonical(record)).hexdigest()
            if claimed != actual:
                raise ExperimentLedgerError(f"record hash mismatch at line {line_no}")
            previous = actual
            count += 1
    return {"valid": True, "records": count, "head_sha256": previous}


def append_experiment(path: str | Path, record: dict[str, Any]) -> dict[str, Any]:
    """Append one immutable record after verifying the existing hash chain."""
    if not isinstance(record, dict) or not record:
        raise ExperimentLedgerError("record must be a non-empty dictionary")
    if not isinstance(record.get("experiment_id"), str) or not record["experiment_id"].strip():
        raise ExperimentLedgerError("experiment_id must be a non-empty string")
    required = {
        "experiment_id", "dataset_sha256", "source_row_count", "source_time_range",
        "code_commit", "strategy_version", "config", "config_sha256",
        "split", "costs", "outputs", "metrics", "test_status", "limitations",
    }
    missing = sorted(required - record.keys())
    if missing:
        raise ExperimentLedgerError(f"missing required fields: {', '.join(missing)}")
    if not isinstance(record["dataset_sha256"], str) or len(record["dataset_sha256"]) != 64:
        raise ExperimentLedgerError("dataset_sha256 must be a 64-character SHA-256 hex digest")
    try:
        int(record["dataset_sha256"], 16)
    except ValueError as exc:
        raise ExperimentLedgerError("dataset_sha256 must be hexadecimal") from exc
    if isinstance(record["source_row_count"], bool) or not isinstance(record["source_row_count"], int) or record["source_row_count"] < 1:
        raise ExperimentLedgerError("source_row_count must be a positive integer")
    time_range = record["source_time_range"]
    if not isinstance(time_range, dict) or set(time_range) != {"start_utc", "end_utc"}:
        raise ExperimentLedgerError("source_time_range must contain start_utc and end_utc")
    try:
        start = datetime.fromisoformat(time_range["start_utc"])
        end = datetime.fromisoformat(time_range["end_utc"])
        if start.tzinfo is None or start.utcoffset() is None or end.tzinfo is None or end.utcoffset() is None or end < start:
            raise ValueError("timestamps must be aware and ordered")
    except (TypeError, ValueError) as exc:
        raise ExperimentLedgerError("source_time_range must contain ordered timezone-aware ISO timestamps") from exc
    code_commit = record["code_commit"]
    if not isinstance(code_commit, str) or len(code_commit) not in (40, 64):
        raise ExperimentLedgerError("code_commit must be a 40- or 64-character hexadecimal revision")
    try:
        int(code_commit, 16)
    except ValueError as exc:
        raise ExperimentLedgerError("code_commit must be hexadecimal") from exc
    if not isinstance(record["strategy_version"], str) or not record["strategy_version"].strip():
        raise ExperimentLedgerError("strategy_version must be a non-empty string")
    if not isinstance(record["config"], dict):
        raise ExperimentLedgerError("config must be a dictionary")
    split = record["split"]
    if not isinstance(split, dict) or set(split) != {"train", "validation", "test"}:
        raise ExperimentLedgerError("split must contain exactly train, validation, and test ranges")
    normalized_ranges: dict[str, tuple[int, int]] = {}
    for name in ("train", "validation", "test"):
        bounds = split[name]
        if (not isinstance(bounds, (list, tuple)) or len(bounds) != 2
                or any(isinstance(value, bool) or not isinstance(value, int) for value in bounds)):
            raise ExperimentLedgerError(f"split {name} must be a two-integer half-open range")
        start_index, stop_index = bounds
        if start_index < 0 or start_index >= stop_index or stop_index > record["source_row_count"]:
            raise ExperimentLedgerError(f"split {name} range is outside source rows or empty")
        normalized_ranges[name] = (start_index, stop_index)
    if not (normalized_ranges["train"][1] <= normalized_ranges["validation"][0]
            and normalized_ranges["validation"][1] <= normalized_ranges["test"][0]):
        raise ExperimentLedgerError("split ranges must be chronological and non-overlapping")
    costs = record["costs"]
    _validate_cost_provenance(costs)
    _canonical(costs)
    if record["config_sha256"] != hashlib.sha256(_canonical(record["config"])).hexdigest():
        raise ExperimentLedgerError("config_sha256 does not match canonical config")
    if not isinstance(record["test_status"], str) or record["test_status"] not in {"PASS", "FAIL", "BLOCKED", "NOT_RUN"}:
        raise ExperimentLedgerError("test_status must be PASS, FAIL, BLOCKED, or NOT_RUN")
    if not isinstance(record["limitations"], list) or not record["limitations"]:
        raise ExperimentLedgerError("limitations must be a non-empty list")
    if not isinstance(record["outputs"], dict) or not isinstance(record["metrics"], dict):
        raise ExperimentLedgerError("outputs and metrics must be dictionaries")

    ledger_path = Path(path)
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    state = verify_ledger(ledger_path)
    if ledger_path.exists():
        with ledger_path.open("r", encoding="utf-8") as existing:
            for line in existing:
                if json.loads(line).get("experiment_id") == record["experiment_id"]:
                    raise ExperimentLedgerError("experiment_id already exists; records are immutable")
    payload = dict(record)
    payload.setdefault("created_at_utc", datetime.now(timezone.utc).isoformat())
    payload["previous_sha256"] = state["head_sha256"]
    digest = hashlib.sha256(_canonical(payload)).hexdigest()
    envelope = dict(payload)
    envelope["record_sha256"] = digest
    encoded = _canonical(envelope) + b"\n"

    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = os.open(ledger_path, flags, 0o600)
    try:
        with os.fdopen(fd, "ab", closefd=False) as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(fd)
    return {"experiment_id": record["experiment_id"], "record_sha256": digest,
            "previous_sha256": state["head_sha256"]}
