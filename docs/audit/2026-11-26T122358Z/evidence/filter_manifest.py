#!/usr/bin/env python
"""Re-serialise a manifest without given path prefixes, and hash it (audit instrument).

Purpose: the agent platform writes continuously into `.zwork/` (gitignored scratch:
run notes, artifact mirrors, attachments). A manifest that includes it can never be
reproduced. This tool derives the comparable "project surface" manifest from an
already-captured one, without re-walking the tree.
"""

from __future__ import annotations

import argparse
import hashlib
import sys


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--drop", action="append", default=[])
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
            if any(path == d.rstrip("/") or path.startswith(d.rstrip("/") + "/") for d in args.drop):
                dropped += 1
                continue
            keep.append(line)

    keep.sort(key=lambda l: l.split("\t")[0].encode("utf-8"))
    canonical = "".join(l + "\n" for l in keep)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(canonical)

    print(f"source={args.src}")
    print(f"dropped={dropped} kept={len(keep)}")
    print(f"manifest_sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
