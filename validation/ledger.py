"""Append-only experiment ledger with a verified, locked hash chain."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from contextlib import contextmanager
from pathlib import Path

from xauusd_research.jsonutil import json_compatible, strict_dumps

PATH = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "a4_ledger.jsonl"
ZERO_HASH = "0" * 64


class LedgerIntegrityError(ValueError):
    """Raised when an existing ledger is malformed or its hash chain is invalid."""


@contextmanager
def _exclusive_lock(path: Path):
    """Lock a sibling runtime file using the host OS's native locking API."""
    lock_path = path.with_name(path.name + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0, os.SEEK_END)
            if lock.tell() == 0:
                lock.write(b"\0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _reject_json_constant(value: str):
    raise ValueError(f"non-standard JSON constant: {value}")


def _load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_constant=_reject_json_constant)
        except (json.JSONDecodeError, ValueError, UnicodeDecodeError) as exc:
            raise LedgerIntegrityError(f"invalid ledger JSON at line {line_no}: {exc}") from exc
        if not isinstance(row, dict):
            raise LedgerIntegrityError(f"ledger line {line_no} is not an object")
        rows.append(row)
    return rows


def _record_digest(body: dict) -> str:
    return hashlib.sha256(
        strict_dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def _verify_rows(rows: list[dict]) -> None:
    previous = ZERO_HASH
    for index, row in enumerate(rows, 1):
        recorded = row.get("record_hash")
        prev_hash = row.get("prev_hash")
        if not isinstance(recorded, str) or not isinstance(prev_hash, str):
            raise LedgerIntegrityError(f"ledger record {index} lacks hash fields")
        if prev_hash != previous:
            raise LedgerIntegrityError(f"ledger record {index} has a broken prev_hash link")
        body = {key: value for key, value in row.items() if key != "record_hash"}
        expected = _record_digest(body)
        if not hmac.compare_digest(recorded, expected):
            raise LedgerIntegrityError(f"ledger record {index} has an invalid record_hash")
        previous = recorded


def verify(path: Path | None = None) -> dict:
    """Verify every record without modifying the ledger."""
    path = Path(path or PATH)
    with _exclusive_lock(path):
        rows = _load(path)
        _verify_rows(rows)
    return {
        "status": "PASS", "records": len(rows),
        "last_hash": rows[-1]["record_hash"] if rows else ZERO_HASH,
    }


def append(record: dict, path: Path | None = None) -> dict:
    path = Path(path or PATH)
    if not isinstance(record, dict):
        raise TypeError("ledger record must be a dictionary")
    # The lock covers read/verify/append as one transaction. Thus no writer can
    # choose the same prev_hash concurrently or extend a corrupted chain.
    with _exclusive_lock(path):
        rows = _load(path)
        _verify_rows(rows)
        prev = rows[-1]["record_hash"] if rows else ZERO_HASH
        body = json_compatible(dict(record, prev_hash=prev))
        body["record_hash"] = _record_digest(body)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(strict_dumps(body, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    return body


def count(path: Path | None = None) -> int:
    return verify(path)["records"]
