#!/usr/bin/env python
"""Independent evidence-integrity check (inspector tool, evidence-only).

For every ``*.sha256`` sidecar under the given evidence directory:
  * parse the expected digest and the file name it claims to cover;
  * recompute SHA-256 of the target with the inspector's own hasher;
  * report match / mismatch / missing target / malformed sidecar.
Also reports which evidence files have no sidecar at all (provenance gap), and scans
evidence text for full 40-hex commit ids to see whether any artefact pins a commit.

Read-only: opens files for reading only, writes nothing.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys

HEX40 = re.compile(r"\b[0-9a-f]{40}\b")
HEX7 = re.compile(r"\b[0-9a-f]{7,12}\b")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--sample", type=int, default=0, help="0 = check all sidecars")
    args = ap.parse_args(argv)

    root = args.evidence
    sidecars, plain = [], []
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            full = os.path.join(dirpath, name)
            (sidecars if name.endswith(".sha256") else plain).append(full)

    checked = []
    bad = []
    for side in sorted(sidecars):
        target_name = os.path.basename(side)[: -len(".sha256")]
        target = os.path.join(os.path.dirname(side), target_name)
        try:
            text = open(side, "r", encoding="utf-8-sig", errors="replace").read().lstrip("\ufeff").strip()
        except OSError as exc:
            bad.append((side, f"sidecar unreadable: {exc}"))
            continue
        parts = text.replace("*", " ").split()
        expected = parts[0].lower() if parts else ""
        claimed = parts[1] if len(parts) > 1 else target_name
        if not re.fullmatch(r"[0-9a-f]{64}", expected or ""):
            bad.append((side, f"malformed sidecar: {text[:60]!r}"))
            continue
        if not os.path.isfile(target):
            bad.append((side, f"target missing: {target_name}"))
            continue
        actual = sha256_file(target)
        checked.append((os.path.relpath(target, root).replace("\\", "/"), expected, actual,
                        os.path.basename(claimed)))
        if actual != expected:
            bad.append((side, f"MISMATCH expected {expected} actual {actual}"))

    print(f"evidence_root={os.path.abspath(root)}")
    print(f"files_total={len(plain) + len(sidecars)} plain_files={len(plain)} sidecars={len(sidecars)}")
    print(f"verified={len(checked)} mismatched_or_broken={len(bad)}")
    for rel, expected, actual, claimed in checked:
        status = "OK" if expected == actual else "MISMATCH"
        print(f"  {status} {rel} sha256={actual} sidecar_name={claimed}")
    for side, why in bad:
        print(f"  PROBLEM {os.path.relpath(side, root)} :: {why}")

    covered = {rel for rel, *_ in checked}
    uncovered = sorted(
        os.path.relpath(p, root).replace("\\", "/") for p in plain
        if os.path.relpath(p, root).replace("\\", "/") not in covered
    )
    print(f"files_without_sidecar={len(uncovered)}")
    for rel in uncovered:
        print(f"  NO_SIDECAR {rel}")

    print("--- commit pins in evidence text ---")
    pins = 0
    for p in sorted(plain + sidecars):
        try:
            data = open(p, "r", encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for m in HEX40.finditer(data):
            pins += 1
            print(f"  PIN40 {os.path.relpath(p, root)} {m.group(0)}")
        for m in HEX7.finditer(data):
            pass
    print(f"full_40hex_occurrences={pins}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
