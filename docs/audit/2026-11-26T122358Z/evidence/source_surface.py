#!/usr/bin/env python
"""Derive the CODE-surface manifest from a captured manifest (audit instrument).

The inspector's finding stands: a whole-tree hash of this repository is dominated by
the 4051-file `ایجنت/xauusd-guardian/.venv/` and by generated `graphify-out/`, so it says
little about the project's own source. This tool produces a second, sharper digest over
the code surface only, plus a human-readable census.

Usage:
  python source_surface.py --in <manifest> --out <file>
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter

DROP_PREFIXES = (
    ".zwork",
    ".venv",
    "graphify-out",
    "artifacts",
    "data",
    ".agents",
    "docs/audit",
    "legacy",
)
DROP_SEGMENTS = ("__pycache__", ".pytest_cache", ".mypy_cache", ".venv", "node_modules", ".ruff_cache")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    keep: list[str] = []
    dropped = 0
    with open(args.src, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            path = line.split("\t")[0]
            segs = path.split("/")
            if any(path == p or path.startswith(p + "/") for p in DROP_PREFIXES):
                dropped += 1
                continue
            if any(s in DROP_SEGMENTS for s in segs):
                dropped += 1
                continue
            keep.append(line)

    keep.sort(key=lambda l: l.split("\t")[0].encode("utf-8"))
    canonical = "".join(l + "\n" for l in keep)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(canonical)

    census = Counter()
    for line in keep:
        path = line.split("\t")[0]
        top = path.split("/")[0] if "/" not in path else "/".join(path.split("/")[:2])
        census[top] += 1

    print(f"source={args.src}")
    print(f"dropped={dropped} kept={len(keep)}")
    print(f"code_surface_sha256={digest}")
    for k, v in sorted(census.items(), key=lambda kv: (-kv[1], kv[0]))[:20]:
        print(f"  {v:5d}  {k}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
