"""Append-only experiment ledger with a hash chain."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "a4_ledger.jsonl"
GENESIS = "0" * 64


def _digest(body: dict) -> str:
    # Canonicalisation kept byte-identical to the historical format so
    # existing ledger rows still verify.
    payload = json.dumps(body, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(payload).hexdigest()


def _last_record_hash(path: Path) -> str:
    """Hash of the last row, read by scanning backwards from EOF.

    ``append`` needs only the tail, so it never parses the whole ledger
    (audit F23: previously O(n) parse per append, O(n^2) growth overall).
    A malformed tail line fails closed instead of silently re-genesis-ing.
    """
    if not path.exists():
        return GENESIS
    size = path.stat().st_size
    if size == 0:
        return GENESIS
    block = 8192
    chunks: list[bytes] = []
    pos = size
    with path.open("rb") as fh:
        while pos > 0:
            start = max(0, pos - block)
            fh.seek(start)
            chunks.append(fh.read(pos - start))
            data = b"".join(reversed(chunks))
            # Stop once a preceding newline is visible (last line complete)
            # or the start of the file has been reached.
            if start == 0 or b"\n" in data.rstrip(b"\r\n"):
                break
            pos = start
    lines = [line for line in data.decode("utf-8").splitlines() if line.strip()]
    if not lines:
        return GENESIS
    try:
        last = json.loads(lines[-1])
        prev = last["record_hash"]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise ValueError(f"ledger tail is malformed, refusing to append: {path}") from exc
    if not isinstance(prev, str) or not prev:
        raise ValueError(f"ledger tail has no usable record_hash: {path}")
    return prev


def append(record: dict, path: Path | None = None) -> dict:
    """Append one hash-chained record, failing closed on any tampering.

    The *full* chain is re-verified before every append (audit F23/Q1):
    a tail-only check would happily extend a ledger whose history had
    been rewritten. This is O(n) per append by design — experiment
    ledgers here are small, and integrity outranks append throughput.
    """
    if not isinstance(record, dict):
        raise TypeError("ledger record must be a dict")
    path = path or PATH
    if not verify_chain(path):
        raise ValueError(
            f"refusing to append to ledger with a broken hash chain: {path}"
        )
    prev = _last_record_hash(path)
    body = dict(record, prev_hash=prev)
    body.pop("record_hash", None)
    body["record_hash"] = _digest(body)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(body, ensure_ascii=False) + "\n")
    return body


def count(path: Path | None = None) -> int:
    path = path or PATH
    if not path.exists():
        return 0
    with path.open(encoding="utf-8") as fh:
        return sum(1 for line in fh if line.strip())


def verify_chain(path: Path | None = None) -> bool:
    """Recompute every row hash and link; False on any tampering/malformation."""
    path = path or PATH
    if not path.exists():
        return True
    prev = GENESIS
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                return False
            if not isinstance(row, dict):
                return False
            stored = row.pop("record_hash", None)
            if stored is None or row.get("prev_hash") != prev:
                return False
            if _digest(row) != stored:
                return False
            prev = stored
    return True
