"""Validate that the research input pins are fully represented in the hashed lock."""

from __future__ import annotations

import re
from pathlib import Path

from pip._vendor.packaging.utils import canonicalize_name

source_path = Path("requirements-research.in")
lock_path = Path("requirements-research.lock")

source_lines = source_path.read_text(encoding="utf-8").splitlines()
lock_lines = lock_path.read_text(encoding="utf-8").splitlines()

locked: dict[str, str] = {}
parsed_lock_lines = 0
for raw_line in lock_lines:
    line = raw_line.strip()
    if not line or line.startswith("#"):
        continue
    match = re.fullmatch(
        r"([A-Za-z0-9_.-]+)==([^\s]+)\s+--hash=sha256:([0-9a-f]{64})",
        line,
    )
    if not match:
        raise SystemExit(f"Malformed or unhashed lock entry: {line}")
    name, version = canonicalize_name(match.group(1)), match.group(2)
    if name in locked:
        raise SystemExit(f"Duplicate normalized lock entry: {name}")
    locked[name] = version
    parsed_lock_lines += 1

if parsed_lock_lines < 4:
    raise SystemExit(f"Unexpectedly small lock: {parsed_lock_lines} entries")

for raw_line in source_lines:
    line = raw_line.strip()
    if not line or line.startswith("#"):
        continue
    match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^\s]+)", line)
    if not match:
        raise SystemExit(f"Unsupported research input pin: {line}")
    name, version = canonicalize_name(match.group(1)), match.group(2)
    if locked.get(name) != version:
        raise SystemExit(
            f"Research lock mismatch: {name} expected {version}, got {locked.get(name)}"
        )

print(f"LOCK_INPUT_MATCH: {parsed_lock_lines} exact-version SHA-256 entries; all direct pins match.")
