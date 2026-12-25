#!/usr/bin/env python
"""CRLF-preserving, BOM-preserving Markdown append/prepend (audit instrument).

The workspace Markdown files are stored as CRLF on disk. Editing them through a
normalising editor silently rewrites every line ending, which pollutes the S1
snapshot with unauthorised byte changes. This tool touches only the inserted
text and leaves every existing byte intact.

Usage:
  python append_md.py --file <target> --payload <utf8-lf-file> [--mode append|prepend]
"""

from __future__ import annotations

import argparse
import sys

BOM = b"\xef\xbb\xbf"


def read_text(path: str) -> tuple[str, bool, str]:
    with open(path, "rb") as fh:
        raw = fh.read()
    has_bom = raw.startswith(BOM)
    body = raw[len(BOM):] if has_bom else raw
    text = body.decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    return text, has_bom, newline


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--payload", required=True)
    ap.add_argument("--mode", choices=["append", "prepend"], default="append")
    args = ap.parse_args(argv)

    text, has_bom, newline = read_text(args.file)
    with open(args.payload, "r", encoding="utf-8") as fh:
        block = fh.read()

    block = block.replace("\r\n", "\n").replace("\n", newline)
    if not block.endswith(newline):
        block += newline

    if args.mode == "prepend":
        new_text = block + text
    else:
        if text and not text.endswith(newline):
            text += newline
        new_text = text + block

    data = new_text.encode("utf-8")
    if has_bom:
        data = BOM + data
    with open(args.file, "wb") as fh:
        fh.write(data)

    print(f"file={args.file} mode={args.mode} bom={has_bom} newline={'CRLF' if newline == chr(13)+chr(10) else 'LF'}")
    print(f"bytes_before={len(text.encode('utf-8')) + (3 if has_bom else 0)} bytes_after={len(data)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
