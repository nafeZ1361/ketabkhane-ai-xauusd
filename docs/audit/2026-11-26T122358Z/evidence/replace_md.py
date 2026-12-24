#!/usr/bin/env python
"""Byte-exact, newline-preserving substring replacement for Markdown (audit instrument).

Used only to correct text this audit itself wrote, without rewriting the rest of a
CRLF file. Fails loudly if the old text does not occur exactly once.
"""

from __future__ import annotations

import argparse
import sys

BOM = b"\xef\xbb\xbf"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    args = ap.parse_args(argv)

    with open(args.file, "rb") as fh:
        raw = fh.read()
    has_bom = raw.startswith(BOM)
    body = raw[len(BOM):] if has_bom else raw
    text = body.decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"

    def norm(p: str) -> str:
        with open(p, "r", encoding="utf-8") as fh:
            return fh.read().replace("\r\n", "\n").replace("\n", newline)

    old = norm(args.old)
    new = norm(args.new)

    count = text.count(old)
    print(f"occurrences={count}")
    if count != 1:
        print("REFUSED: expected exactly one occurrence")
        return 2

    out = text.replace(old, new)
    data = out.encode("utf-8")
    if has_bom:
        data = BOM + data
    with open(args.file, "wb") as fh:
        fh.write(data)
    print(f"file={args.file} bytes_before={len(raw)} bytes_after={len(data)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
