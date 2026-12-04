"""Append-only, hash-chained local research experiment ledger.

The ledger stores reproducibility metadata only. It never reads account data,
connects to MT5, or interprets a research run as trading authorization.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ExperimentLedgerError(ValueError):
    pass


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
            claimed = record.pop("record_sha256", None)
            experiment_id = record.get("experiment_id")
            if not isinstance(experiment_id, str) or not experiment_id:
                raise ExperimentLedgerError(f"missing experiment_id at line {line_no}")
            if experiment_id in seen_ids:
                raise ExperimentLedgerError(f"duplicate experiment_id at line {line_no}")
            seen_ids.add(experiment_id)
            if record.get("previous_sha256") != previous:
                raise ExperimentLedgerError(f"hash-chain mismatch at line {line_no}")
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
        "experiment_id", "dataset_sha256", "code_commit", "config",
        "split", "costs", "outputs", "metrics", "limitations",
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
    if not isinstance(record["limitations"], list) or not record["limitations"]:
        raise ExperimentLedgerError("limitations must be a non-empty list")
    if not isinstance(record["outputs"], dict) or not isinstance(record["metrics"], dict):
        raise ExperimentLedgerError("outputs and metrics must be dictionaries")

    ledger_path = Path(path)
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    state = verify_ledger(ledger_path)
    with ledger_path.open("r", encoding="utf-8") if ledger_path.exists() else open(os.devnull, "r", encoding="utf-8") as existing:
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
