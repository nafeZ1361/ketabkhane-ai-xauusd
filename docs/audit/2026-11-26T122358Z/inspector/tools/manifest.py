#!/usr/bin/env python
"""Deterministic repository file manifest (audit instrument, evidence-only).

Rules implemented (audit protocol section 3):
  * every repository file is included: tracked, untracked and ignored;
  * `.git/` and the audit output directory are the only excluded paths;
  * each entry records normalized relative path, type, size and SHA-256;
  * entries are sorted deterministically (by the UTF-16-free codepoint order of
    the UTF-8 path bytes) and the canonical manifest is hashed with SHA-256;
  * symlinks are recorded, never followed outside the tree;
  * inaccessible paths are reported, never silently dropped;
  * no file content is printed or exported, only hashes.

Usage:
  python manifest.py --root <repo> --exclude <relpath-prefix> [--out <file>]
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys

CHUNK = 1 << 20


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def excluded(rel: str, prefixes: list[str]) -> bool:
    low = rel.lower()
    for p in prefixes:
        p_low = p.lower().rstrip("/")
        if low == p_low or low.startswith(p_low + "/"):
            return True
    return False


def build(root: str, exclude_prefixes: list[str]):
    root = os.path.abspath(root)
    entries: list[tuple[str, str, int, str]] = []
    problems: list[tuple[str, str]] = []
    symlinks_outside: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
        rel_dir = os.path.relpath(dirpath, root).replace("\\", "/")
        if rel_dir == ".":
            rel_dir = ""

        keep = []
        for d in dirnames:
            rel = f"{rel_dir}/{d}" if rel_dir else d
            if d == ".git" and rel == ".git":
                continue
            if excluded(rel, exclude_prefixes):
                continue
            if os.path.islink(os.path.join(dirpath, d)):
                # a symlinked directory: record it, do not descend
                target = os.readlink(os.path.join(dirpath, d))
                entries.append((rel, "symlink->dir", 0, hashlib.sha256(target.encode("utf-8")).hexdigest()))
                if os.path.isabs(target):
                    symlinks_outside.append(rel)
                continue
            keep.append(d)
        dirnames[:] = sorted(keep)

        for name in sorted(filenames):
            rel = f"{rel_dir}/{name}" if rel_dir else name
            if excluded(rel, exclude_prefixes):
                continue
            full = os.path.join(dirpath, name)
            try:
                if os.path.islink(full):
                    target = os.readlink(full)
                    digest = hashlib.sha256(target.encode("utf-8")).hexdigest()
                    entries.append((rel, "symlink", len(target.encode("utf-8")), digest))
                    if os.path.isabs(target):
                        symlinks_outside.append(rel)
                else:
                    entries.append((rel, "file", os.path.getsize(full), sha256_file(full)))
            except OSError as exc:
                problems.append((rel, f"{type(exc).__name__}: {exc.strerror or exc}"))

    entries.sort(key=lambda e: e[0].encode("utf-8"))
    return entries, problems, symlinks_outside


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    entries, problems, symlinks_outside = build(args.root, args.exclude)

    canonical = "".join(f"{p}\t{t}\t{s}\t{h}\n" for p, t, s, h in entries)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(canonical)

    total = sum(s for _, t, s, _ in entries if t == "file")
    print(f"root={os.path.abspath(args.root)}")
    print(f"entries={len(entries)}")
    print(f"bytes_file_capacity={total}")
    print(f"excluded_prefixes={args.exclude}")
    print(f"manifest_sha256={digest}")
    print(f"unreadable={len(problems)}")
    for rel, why in problems:
        print(f"  UNREADABLE {rel} :: {why}")
    print(f"symlinks={len(symlinks_outside) + sum(1 for _, t, _, _ in entries if t.startswith('symlink'))}")
    for rel in symlinks_outside:
        print(f"  ABSOLUTE_SYMLINK {rel} (target not followed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
