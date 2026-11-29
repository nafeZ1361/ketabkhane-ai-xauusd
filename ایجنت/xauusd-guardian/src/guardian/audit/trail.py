"""Tamper-evident append-only audit trail for Phase 5 safety events."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from guardian.observability.logging_setup import scrub_mapping


GENESIS = "sha256:GENESIS"
_SEAL_EVENT = "AUDIT_SEAL"
_FIELDS = ("seq", "prev_hash", "ts_utc", "event", "payload", "record_sha256")


class AuditIntegrityError(RuntimeError):
    """Raised when an audit trail is missing, altered, reordered, or malformed."""


def _canonical(value: Mapping[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _hash_record(record: Mapping[str, Any]) -> str:
    return "sha256:" + hashlib.sha256(_canonical(record)).hexdigest()


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


class TamperEvidentAuditTrail:
    """Append-only JSONL audit trail with a cryptographic hash chain and seal."""

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self.path = Path(path)
        if not self.path.name or self.path.name in {".", ".."}:
            raise ValueError("invalid audit trail path")

    def append(self, event: str, payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
        if type(event) is not str or not event.strip():
            raise ValueError("event must be a non-empty string")
        if event == _SEAL_EVENT:
            raise ValueError("AUDIT_SEAL is reserved")
        if payload is not None and not isinstance(payload, Mapping):
            raise TypeError("payload must be a mapping")
        if self.path.exists():
            records = self._read_and_verify()
            if records and records[-1]["event"] == _SEAL_EVENT:
                raise AuditIntegrityError("audit trail is sealed")
            seq = len(records) + 1
            prev_hash = records[-1]["record_sha256"] if records else GENESIS
        else:
            seq = 1
            prev_hash = GENESIS

        clean_payload = scrub_mapping(dict(payload or {}))
        base = {
            "seq": seq,
            "prev_hash": prev_hash,
            "ts_utc": _now_utc(),
            "event": event,
            "payload": clean_payload,
        }
        record = dict(base)
        record["record_sha256"] = _hash_record(base)
        self._append_record(record)
        return record

    def seal(self) -> dict[str, Any]:
        records = self._read_and_verify()
        if records and records[-1]["event"] == _SEAL_EVENT:
            return records[-1]
        seq = len(records) + 1
        previous_hash = records[-1]["record_sha256"] if records else GENESIS
        base = {
            "seq": seq,
            "prev_hash": previous_hash,
            "ts_utc": _now_utc(),
            "event": _SEAL_EVENT,
            "payload": {"final_seq": len(records), "final_hash": previous_hash},
        }
        record = dict(base)
        record["record_sha256"] = _hash_record(base)
        self._append_record(record)
        return record

    def verify(self, *, require_seal: bool = False) -> int:
        records = self._read_and_verify()
        if require_seal and (not records or records[-1]["event"] != _SEAL_EVENT):
            raise AuditIntegrityError("audit trail is not sealed")
        return len(records)

    def _append_record(self, record: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="") as handle:
            handle.write(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def _read_and_verify(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        previous = GENESIS
        expected_seq = 1
        sealed = False
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
            for line in lines:
                if not line:
                    raise AuditIntegrityError("blank audit record")
                value = json.loads(line)
                if type(value) is not dict or set(value) != set(_FIELDS):
                    raise AuditIntegrityError("audit record schema mismatch")
                if type(value["seq"]) is not int or value["seq"] != expected_seq:
                    raise AuditIntegrityError("audit sequence mismatch")
                if value["prev_hash"] != previous:
                    raise AuditIntegrityError("audit chain mismatch")
                base = {field: value[field] for field in _FIELDS if field != "record_sha256"}
                if value["record_sha256"] != _hash_record(base):
                    raise AuditIntegrityError("audit record hash mismatch")
                if type(value["event"]) is not str or not value["event"].strip():
                    raise AuditIntegrityError("audit event invalid")
                if not isinstance(value["payload"], dict):
                    raise AuditIntegrityError("audit payload invalid")
                if sealed:
                    raise AuditIntegrityError("audit records exist after seal")
                if value["event"] == _SEAL_EVENT:
                    payload = value["payload"]
                    if payload.get("final_seq") != expected_seq - 1 or payload.get("final_hash") != previous:
                        raise AuditIntegrityError("audit seal mismatch")
                    sealed = True
                records.append(value)
                previous = value["record_sha256"]
                expected_seq += 1
        except AuditIntegrityError:
            raise
        except Exception as exc:
            raise AuditIntegrityError("audit trail cannot be verified") from exc
        return records
