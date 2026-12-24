#!/usr/bin/env python
"""Apply one exact-substring mutation to a file, newline-safe (audit instrument).

Reads the target with universal newlines, replaces exactly one occurrence, and writes
back using the file's own newline convention. Refuses unless the occurrence count is 1.
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    args = ap.parse_args(argv)

    with open(args.file, "rb") as fh:
        raw = fh.read()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8").replace("\r\n", "\n")

    with open(args.old, "r", encoding="utf-8") as fh:
        old = fh.read().replace("\r\n", "\n")
    with open(args.new, "r", encoding="utf-8") as fh:
        new = fh.read().replace("\r\n", "\n")

    count = text.count(old)
    print(f"occurrences={count} newline={'CRLF' if newline == chr(13) + chr(10) else 'LF'}")
    if count != 1:
        return 3

    out = text.replace(old, new, 1).replace("\n", newline)
    with open(args.file, "wb") as fh:
        fh.write(out.encode("utf-8"))
    print("mutated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
