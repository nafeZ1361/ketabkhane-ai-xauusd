#!/usr/bin/env python
"""Compare two canonical manifests produced by manifest.py (audit instrument).

Reports added / removed / changed entries and the count of identical ones.
Exit code 0 always; the caller reads the summary.
"""

from __future__ import annotations

import argparse
import sys


def load(path: str) -> dict[str, tuple[str, str, str]]:
    out: dict[str, tuple[str, str, str]] = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            path_, typ, size, digest = line.split("\t")
            out[path_] = (typ, size, digest)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    args = ap.parse_args(argv)

    a = load(args.before)
    b = load(args.after)

    added = sorted(set(b) - set(a))
    removed = sorted(set(a) - set(b))
    changed = sorted(p for p in set(a) & set(b) if a[p] != b[p])
    identical = len(set(a) & set(b)) - len(changed)

    print(f"before_entries={len(a)}")
    print(f"after_entries={len(b)}")
    print(f"identical={identical}")
    print(f"added={len(added)}")
    for p in added:
        print(f"  ADDED   {p}")
    print(f"removed={len(removed)}")
    for p in removed:
        print(f"  REMOVED {p}")
    print(f"changed={len(changed)}")
    for p in changed:
        print(f"  CHANGED {p}  {a[p][2][:12]} -> {b[p][2][:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
