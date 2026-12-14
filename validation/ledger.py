"""Append-only experiment ledger with a hash chain."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "a4_ledger.jsonl"


def _load(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append(record: dict, path: Path | None = None) -> dict:
    path = Path(path) if path is not None else PATH
    rows = _load(path)
    prev = rows[-1]["record_hash"] if rows else "0" * 64
    body = dict(record, prev_hash=prev)
    body["record_hash"] = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(body, ensure_ascii=False) + "\n")
    return body


def count(path: Path | None = None) -> int:
    return len(_load(Path(path) if path is not None else PATH))


def gates_sha256(path: Path | None = None) -> str | None:
    """SHA-256 of the pre-registered gates file, or None if it is missing."""
    gate_file = path or (Path(__file__).resolve().parents[1] / "config" / "gates.yaml")
    if not gate_file.is_file():
        return None
    return hashlib.sha256(gate_file.read_bytes()).hexdigest()


def git_commit() -> str | None:
    """Short HEAD sha if the ledger lives inside a git checkout, else None."""
    import subprocess

    try:
        out = subprocess.run(
            ["git", "-C", str(Path(__file__).resolve().parents[1]), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5,
        )
        return out.stdout.strip() or None if out.returncode == 0 else None
    except Exception:  # pragma: no cover - git missing / timeout
        return None
