"""Normalise the Phase 12 plan to real newlines and correct the stale gate claim.

The file was committed as a single line containing literal backslash-n
sequences, so it renders as one paragraph. Content is preserved byte-for-byte
apart from the newline normalisation and the two corrected statements.
"""

from __future__ import annotations

import pathlib

PLAN = pathlib.Path(
    r"C:\GuardianP12\wt\ایجنت\xauusd-guardian\PHASE12_DEMO_EXECUTION_PLAN.md"
)

OLD_STATUS = (
    "Status: **PREPARATION — PHASE 11 ACCEPTED; BLOCKED ON A-04/RISK, A-09, "
    "AND EXECUTION-BOUNDARY REMEDIATION (2026-12-02)**"
)
NEW_STATUS = (
    "Status: **PREPARATION — PHASE 11 ACCEPTED; BLOCKED ON A-04/RISK AND "
    "INDEPENDENT INSPECTION (2026-12-02)**"
)

OLD_CLAIM = (
    "The repository snapshot currently has an **empty approvals/ directory**: "
    "no A-09.json is present and no A-04 authorization record is present."
)
NEW_CLAIM = (
    "The repository snapshot contains a valid `A-09.json` — its body hashes to its own "
    "`record_sha256` and its `prev_sha256` matches `A-08.record_sha256` — and **no `A-04`** "
    "authorization record. The execution boundary is frozen in "
    "`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md` and `scripts/phase12_boundary.py`."
)

OLD_TESTS = (
    "Its unit tests cover the A-09/A-04 blocker path and the alternative "
    "fixed-volume-contract path."
)
NEW_TESTS = (
    "Its unit tests cover the A-09/A-04 blocker path, the alternative "
    "fixed-volume-contract path, digest and chain verification of the approval "
    "record, and the frozen boundary contract (positive/negative cases plus one "
    "mutation probe per guard)."
)


def main() -> int:
    raw = PLAN.read_bytes()
    text = raw.decode("utf-8")
    normalised = text.replace("\\n", "\n")
    for old, new in ((OLD_STATUS, NEW_STATUS), (OLD_CLAIM, NEW_CLAIM), (OLD_TESTS, NEW_TESTS)):
        if normalised.count(old) != 1:
            raise SystemExit(f"anchor count {normalised.count(old)} != 1: {old[:60]!r}")
        normalised = normalised.replace(old, new, 1)
    PLAN.write_text(normalised, encoding="utf-8", newline="\n")
    print("bytes_before", len(raw), "bytes_after", len(normalised.encode()))
    print("real_newlines", normalised.count("\n"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
