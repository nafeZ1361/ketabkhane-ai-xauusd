#!/usr/bin/env python3
"""Doc-vs-reality drift check.

This is the exact logic the `Governance — Drift Sentinel` workflow runs, extracted
into a script so it can also run locally (and from the opt-in `.githooks/pre-push`)
hook) in about a second instead of only failing on a daily CI schedule.

Checks (all must pass):
  1. every issue row in docs/OPEN_ISSUES.md carries a known status;
  2. EVERY doc-claimed test count (CURRENT_STATE, AI_MEMORY/01_STATE, vault/STATUS,
     .github/skills/guardian-verify) must equal the count pytest actually collects
     (previously a single matching claim was enough — DEC-2026-037);
  3. vault/STATUS.md points at an existing authoritative doc;
  4. every `config/gates.yaml` pin quoted in docs matches validation/gates.sha256.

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
FA2EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

# Current-state test-count claims, anchored to the exact lines that state the
# size of the suite (historical sentences such as "N tests were added then"
# are deliberately NOT treated as claims).
#   (doc, regex whose group(1) is the claimed root-suite count)
ROOT_COUNT_CLAIMS = (
    ("docs/CURRENT_STATE.md", r"^- آزمون‌ها:\s*([0-9۰-۹٠-٩]+)\s*آزمون"),
    ("AI_MEMORY/01_STATE.md", r"^- تست:\s*([0-9۰-۹٠-٩]+)\s*آزمون"),
    ("vault/STATUS.md", r"Tests:\s*([0-9]+)\s*passed\s*\(root\)"),
    ("vault/STATUS.md", r"`tests/`\s*-\s*([0-9]+)\s*unittest tests"),
    (".github/skills/guardian-verify/SKILL.md", r"Root research suite\s*—\s*expect\s*([0-9]+)\s*passed"),
    (".github/skills/guardian-verify/SKILL.md", r"root\s*\*\*([0-9]+)\*\*"),
)
#   (doc, regex whose group(1) is the claimed nested-suite count)
NESTED_COUNT_CLAIMS = (
    ("vault/STATUS.md", r"([0-9]+)\s*passed\s*\(nested\)"),
    (".github/skills/guardian-verify/SKILL.md", r"Nested Guardian suite\s*—\s*expect\s*([0-9]+)\s*passed"),
    (".github/skills/guardian-verify/SKILL.md", r"nested\s*\*\*([0-9]+)\*\*"),
)
NESTED_ROOT = "ایجنت/xauusd-guardian"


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


def _claims(doc_rel: str, patterns) -> list[tuple[str, int]]:
    """[(pattern, claimed_count)] for every anchored claim present in the doc."""
    path = ROOT / doc_rel
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8").translate(FA2EN)
    out = []
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.MULTILINE)
        if match and match.groups():
            out.append((pattern, int(match.group(1))))
    return out


def _collected_nested() -> int | None:
    """Number of tests pytest collects for the nested Guardian suite, or None."""
    nested = ROOT / NESTED_ROOT
    if not (nested / "pyproject.toml").is_file():
        return None
    env = dict(os.environ)
    env["PYTHONPATH"] = str(nested / "src")
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "--co", "-q"],
        capture_output=True, text=True, cwd=nested, env=env,
    ).stdout
    m = re.search(r"(\d+)\s+tests?\s+collected", out)
    if m:
        return int(m.group(1))
    return sum(int(x) for x in re.findall(r":\s*(\d+)", out))


def _gates_pin() -> str:
    pin = ROOT / "validation" / "gates.sha256"
    return pin.read_text(encoding="utf-8").strip() if pin.is_file() else ""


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

    # 2) EVERY anchored current-state test-count claim must equal what pytest collects.
    actual, how = _collected_tests()
    print(f"actual collected tests : {actual} ({how})")
    for doc_rel, pattern in ROOT_COUNT_CLAIMS:
        for _, claimed in _claims(doc_rel, (pattern,)):
            print(f"  {doc_rel}: claims {claimed}")
            if claimed != actual:
                problems.append(f"test-count drift in {doc_rel}: claims {claimed}, pytest collects {actual}")

    nested_actual = _collected_nested()
    if nested_actual is not None:
        print(f"actual nested tests    : {nested_actual}")
    for doc_rel, pattern in NESTED_COUNT_CLAIMS:
        for _, claimed in _claims(doc_rel, (pattern,)):
            if nested_actual is not None and claimed != nested_actual:
                problems.append(f"nested test-count drift in {doc_rel}: claims {claimed}, "
                                f"pytest collects {nested_actual}")

    # 3) vault/STATUS.md must point at an existing authoritative doc.
    vstat = (ROOT / "vault/STATUS.md").read_text(encoding="utf-8")
    m = re.search(r"Authoritative state:\s*`([^`]+)`", vstat)
    if not m:
        problems.append("vault/STATUS.md: no 'Authoritative state' pointer")
    elif not (ROOT / m.group(1)).exists():
        problems.append(f"vault/STATUS.md points to missing file: {m.group(1)}")

    # 4) Gates pin integrity: validation/gates.sha256 must equal sha256(config/gates.yaml),
    #    and docs/CURRENT_STATE.md must quote the current pin prefix.
    import hashlib

    gates_file = ROOT / "config" / "gates.yaml"
    pin = _gates_pin()
    if not pin:
        problems.append("validation/gates.sha256 is missing")
    else:
        actual_pin = hashlib.sha256(gates_file.read_bytes()).hexdigest() if gates_file.is_file() else ""
        if actual_pin != pin:
            problems.append(f"gates pin mismatch: validation/gates.sha256={pin[:12]}… "
                            f"but sha256(config/gates.yaml)={actual_pin[:12]}…")
        state = (ROOT / "docs/CURRENT_STATE.md").read_text(encoding="utf-8")
        if pin[:8] not in state:
            problems.append(f"docs/CURRENT_STATE.md does not quote the current config_hash prefix {pin[:8]}")

    if problems:
        print("\nDRIFT DETECTED:")
        for problem in problems:
            print(f" - {problem}")
        return 1
    print("\nNo document/repo drift detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
