#!/usr/bin/env python3
"""Doc-vs-reality drift check.

This is the exact logic the `Governance — Drift Sentinel` workflow runs, extracted
into a script so it can also run locally (and from the opt-in `.githooks/pre-push`
hook) in about a second instead of only failing on a daily CI schedule.

Usage (from anywhere):  python scripts/check_doc_drift.py
Exit codes:             0 = no drift, 1 = drift detected (or environment broken)
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KNOWN_STATUSES = {"OPEN", "RESOLVED", "BLOCKED", "DEFERRED", "IN PROGRESS"}


def _collected_tests() -> tuple[int, str]:
    """Number of tests pytest collects for the root suite (version-robust)."""
    env = dict(os.environ)
    env.setdefault("PYTHONPATH", "src")
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "--co", "-q"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env=env,
    ).stdout
    m = re.search(r"(\d+)\s+tests?\s+collected", out)
    if m:
        return int(m.group(1)), "total-line"
    return sum(int(x) for x in re.findall(r":\s*(\d+)", out)), "per-file-sum"


def main() -> int:
    problems: list[str] = []

    # 1) Every issue row in docs/OPEN_ISSUES.md must carry a known status.
    issues = (ROOT / "docs/OPEN_ISSUES.md").read_text(encoding="utf-8")
    ids: set[str] = set()
    for line in issues.splitlines():
        if not line.strip().startswith("|"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 7 or not re.fullmatch(r"(ISSUE-\d{4}-\d{4}|[A-Z0-9_]{4,})", cols[0]):
            continue
        ids.add(cols[0])
        status = cols[5].split("(")[0].strip()  # col idx 5 == status column
        if status not in KNOWN_STATUSES:
            problems.append(f"{cols[0]}: unknown/unparsable status '{cols[5]}'")
    print(f"OPEN_ISSUES.md: {len(ids)} unique issue ids parsed")

    # 2) Claimed test counts must include what pytest actually collects.
    fa2en = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
    docs = (ROOT / "docs/CURRENT_STATE.md").read_text(encoding="utf-8") + "\n" + (
        ROOT / "AI_MEMORY/01_STATE.md"
    ).read_text(encoding="utf-8")
    claimed = {
        m.translate(fa2en)
        for m in re.findall(r"([\d٠-٩]+)\s*(?:آزمون|tests)", docs)
    }
    actual, how = _collected_tests()
    print(f"actual collected tests : {actual} ({how})")
    print(f"doc-claimed test counts: {sorted(claimed, key=int)}")
    if str(actual) not in claimed:
        problems.append(
            f"test-count drift: docs claim {sorted(claimed, key=int)}, pytest collects {actual}"
        )

    # 3) vault/STATUS.md must point at an existing authoritative doc.
    vstat = (ROOT / "vault/STATUS.md").read_text(encoding="utf-8")
    m = re.search(r"Authoritative state:\s*`([^`]+)`", vstat)
    if not m:
        problems.append("vault/STATUS.md: no 'Authoritative state' pointer")
    elif not (ROOT / m.group(1)).exists():
        problems.append(f"vault/STATUS.md points to missing file: {m.group(1)}")

    if problems:
        print("\nDRIFT DETECTED:")
        for problem in problems:
            print(f" - {problem}")
        return 1
    print("\nNo document/repo drift detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
