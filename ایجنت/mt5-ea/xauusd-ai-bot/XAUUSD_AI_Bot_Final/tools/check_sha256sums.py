#!/usr/bin/env python3
"""Verify SHA256SUMS.txt against the package tree (stdlib only).

Exits 1 on any mismatch / missing / extra file. Regenerate after intentional
changes with:
    find . -type f ! -name SHA256SUMS.txt ! -name "*.pyc" \\
        ! -path "*/__pycache__/*" ! -path "./.pytest_cache/*" -print0 \\
        | sort -z | xargs -0 sha256sum > SHA256SUMS.txt
(run from the package root, i.e. XAUUSD_AI_Bot_Final/). SHA256SUMS.txt itself
is excluded from its own listing by convention.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", ".git"}


def actual_files(root: Path):
    out = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if rel.parts[0] in EXCLUDE_DIRS or "__pycache__" in rel.parts:
            continue
        if path.name == "SHA256SUMS.txt" and len(rel.parts) == 1:
            continue
        if path.suffix == ".pyc":
            continue
        out["./" + rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def listed_files(root: Path):
    out = {}
    for line in (root / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, _, name = line.partition("  ")
        out[name.strip()] = digest.strip()
    return out


def main() -> int:
    actual = actual_files(ROOT)
    listed = listed_files(ROOT)
    problems = []
    for name, digest in listed.items():
        if name not in actual:
            problems.append(f"EXTRA in SHA256SUMS.txt (no such file): {name}")
        elif actual[name] != digest:
            problems.append(f"MISMATCH: {name}")
    for name in actual:
        if name not in listed:
            problems.append(f"MISSING from SHA256SUMS.txt: {name}")
    if problems:
        print("SHA256SUMS DRIFT:")
        for prob in problems:
            print(" -", prob)
        return 1
    print(f"SHA256SUMS OK ({len(actual)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
