"""Hash provenance audit for pinned research artifacts (ERR-0011, ERR-0012, ERR-0013).

Reads every committed version of each pinned file straight from Git blobs and reports
which commit produced each recorded digest. Digests are computed over raw bytes; the CRLF
rendering is checked only to explain a mismatch (it is never accepted as the pin).

Usage: python scripts/hash_provenance.py [--json]
Exit code 0 always; this is an evidence tool, the gate lives in scripts/check_hash_pins.py.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Digests recorded in the repository (pins and decision-log entries).
RECORDED = {
    "validation/gates.sha256": "26413711fe144ca3d93a7a1fe58153d8d99a331b5135c253b009ca05ca59a264",
    "validation/prereg/gap_sensitivity.sha256": "0bfb71eb2c7d1f40831f07189f6c48f4523ff54d2cbf3c429353a41525f00f77",
}
TRACKED = ["validation/gates.yaml", "config/gates.yaml", "validation/prereg/gap_sensitivity.md"]


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def commits_touching(path: str) -> list[str]:
    out = git("log", "--format=%H", "--follow", "--", path).decode().split()
    return out


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crlf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def main() -> int:
    report = {"pins": {}, "history": {}}
    versions: dict[str, tuple[str, str]] = {}  # digest -> (path, commit)
    for path in TRACKED:
        history = []
        for commit in commits_touching(path):
            if subprocess.run(["git", "cat-file", "-e", f"{commit}:{path}"], cwd=ROOT, capture_output=True).returncode != 0:
                continue  # path did not exist at this commit
            blob = git("show", f"{commit}:{path}")
            raw, crl = digest(blob), digest(crlf(blob))
            history.append({"commit": commit[:7], "raw": raw, "crlf": crl})
            versions.setdefault(raw, (path, commit[:7] + " raw"))
            versions.setdefault(crl, (path, commit[:7] + " CRLF"))
        report["history"][path] = history
    for pin_path, recorded in RECORDED.items():
        matched = versions.get(recorded)
        report["pins"][pin_path] = {
            "recorded": recorded,
            "matches": matched,  # None means no committed version of any tracked file produces it
        }
    print(json.dumps(report, ensure_ascii=False, indent=1) if "--json" in sys.argv else
          "\n".join(f"{p}: recorded {v['recorded'][:16]} -> {v['matches'] or 'NO MATCH'}" for p, v in report["pins"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
