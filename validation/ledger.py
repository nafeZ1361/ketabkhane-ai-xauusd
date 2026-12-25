"""Append-only experiment ledger with a hash chain."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "a4_ledger.jsonl"
GENESIS_HASH = "0" * 64


class LedgerIntegrityError(ValueError):
    """Raised when an experiment-ledger hash chain cannot be verified."""


def _load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows: list[dict] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise LedgerIntegrityError(f"invalid JSON at line {line_number}") from exc
        if not isinstance(row, dict):
            raise LedgerIntegrityError(f"record at line {line_number} is not an object")
        rows.append(row)
    return rows


def _record_hash(record: dict) -> str:
    body = dict(record)
    body.pop("record_hash", None)
    return hashlib.sha256(
        json.dumps(body, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def verify(path: Path | None = None, *, expected_count: int | None = None,
           expected_tail_hash: str | None = None) -> int:
    """Verify a ledger chain and optional externally persisted anchors.

    A hash chain detects edits and interior deletions.  A tail deletion cannot
    be inferred from the remaining records, so callers that need this
    guarantee must persist either ``expected_count`` or ``expected_tail_hash``
    outside the ledger and pass it here.
    """
    rows = _load(path or PATH)
    if expected_count is not None and len(rows) != expected_count:
        raise LedgerIntegrityError(
            f"record count mismatch: expected {expected_count}, got {len(rows)}"
        )
    previous = GENESIS_HASH
    for index, row in enumerate(rows, 1):
        if row.get("prev_hash") != previous:
            raise LedgerIntegrityError(f"previous hash mismatch at record {index}")
        actual = row.get("record_hash")
        expected = _record_hash(row)
        if not isinstance(actual, str) or actual != expected:
            raise LedgerIntegrityError(f"record hash mismatch at record {index}")
        previous = actual
    if expected_tail_hash is not None and previous != expected_tail_hash:
        raise LedgerIntegrityError("tail hash mismatch")
    return len(rows)


def append(record: dict, path: Path | None = None) -> dict:
    path = path or PATH
    verify(path)
    rows = _load(path)
    prev = rows[-1]["record_hash"] if rows else GENESIS_HASH
    body = dict(record, prev_hash=prev)
    body["record_hash"] = _record_hash(body)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(body, ensure_ascii=False) + "\n")
    return body


def count(path: Path | None = None) -> int:
    return len(_load(path or PATH))
