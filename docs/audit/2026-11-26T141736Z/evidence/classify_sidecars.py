"""Classify evidence sidecar mismatches as tampering vs checkout line-ending conversion.

For each listed evidence file, compare three hashes against the recorded sidecar digest:
the git blob (authoritative commit bytes), the LF->CRLF normalised blob, and the
worktree file. Writes nothing.
"""

from __future__ import annotations

import hashlib
import pathlib
import subprocess

REPO = r"C:\GuardianF1\wt-58878fd"
BASE = "ایجنت/xauusd-guardian/evidence/"
FILES = [
    "d008-closure-20261122T163504Z.txt",
    "d008-integration-20261122T184709Z.txt",
    "phase2-clock-recheck-20261121T171004Z.txt",
    "phase3-bom-correction-20261119T212414Z.txt",
    "phase3-docfix-20261120T1045Z.txt",
    "phase5-F1-remediation-20261124T1741Z.txt",
    "phase5-F1-remediation-round2-20261124T1747Z.txt",
]

for name in FILES:
    rel = BASE + name
    sidecar = pathlib.Path(REPO, rel + ".sha256").read_bytes().decode("utf-8-sig").strip()
    recorded = sidecar.split()[0].lower()
    blob = subprocess.run(
        ["git", "-C", REPO, "cat-file", "blob", "58878fd:" + rel],
        capture_output=True,
        check=True,
    ).stdout
    worktree = pathlib.Path(REPO, rel).read_bytes()

    h_blob = hashlib.sha256(blob).hexdigest()
    h_crlf = hashlib.sha256(blob.replace(b"\n", b"\r\n")).hexdigest()
    h_wt = hashlib.sha256(worktree).hexdigest()

    if h_blob == recorded:
        verdict = "BLOB_MATCH"
    elif h_crlf == recorded:
        verdict = "CRLF_NORMALISED_MATCH"
    else:
        verdict = "REAL_MISMATCH"

    print(
        f"{verdict:24s} rec={recorded[:10]} blob={h_blob[:10]} crlf={h_crlf[:10]} "
        f"wt={h_wt[:10]} worktree_has_crlf={b'\r' in worktree}  {name}"
    )
