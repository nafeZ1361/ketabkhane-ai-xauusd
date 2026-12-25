#!/usr/bin/env python
"""Independent S0 reconstruction (inspector tool, evidence-only).

S0 ("before any audit edit") cannot be re-walked without reverting the tree, which the
inspection protocol forbids. Instead this reconstructs the S0 *manifest digest* from:

  * the inspector's own S1a manifest (path, type, size, sha256 per entry), and
  * the pre-edit bytes held in git for every path the audit is claimed to have edited
    (`git show HEAD:<path>`), plus the explicit set of paths added after S0.

If the reconstructed digest equals the published S0 digest, then the delta S0->S1a is
exactly {added paths} U {edited paths}, and every other byte in the project surface was
unchanged. Deviation means something else changed and must be explained.

Usage:
  python reconstruct_s0.py --manifest <S1a tsv> --repo <root> \
      --revert <p1> [--revert ...] --drop <p1> [--drop ...]
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_head_bytes(repo: str, rel: str) -> bytes:
    out = subprocess.run(
        ["git", "-C", repo, "show", f"HEAD:{rel}"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if out.returncode != 0:
        raise SystemExit(f"git show failed for {rel}: {out.stderr.decode('utf-8', 'replace')}")
    return out.stdout


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--revert", action="append", default=[])
    ap.add_argument("--drop", action="append", default=[])
    args = ap.parse_args(argv)

    rows: dict[str, tuple[str, int, str]] = {}
    order: list[str] = []
    with open(args.manifest, "r", encoding="utf-8", newline="") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            path, typ, size, digest = line.split("\t")
            rows[path] = (typ, int(size), digest)
            order.append(path)

    changed = []
    for rel in args.revert:
        blob = git_head_bytes(args.repo, rel)
        key = rel.replace("\\", "/")
        if key not in rows:
            raise SystemExit(f"revert target not present in manifest: {key}")
        old = rows[key]
        new = ("file", len(blob), sha256_bytes(blob))
        if old[2] != new[2]:
            changed.append((key, old[2], new[2], old[1], new[1]))
        rows[key] = new

    for rel in args.drop:
        key = rel.replace("\\", "/")
        rows.pop(key, None)

    kept = sorted(rows.keys(), key=lambda p: p.encode("utf-8"))
    canonical = "".join(f"{p}\t{rows[p][0]}\t{rows[p][1]}\t{rows[p][2]}\n" for p in kept)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    print(f"entries={len(kept)}")
    print(f"reconstructed_sha256={digest}")
    print(f"reverted_paths_changed={len(changed)}")
    for p, old, new, osz, nsz in changed:
        print(f"  REVERT {p} size {osz}->{nsz} sha {old[:12]}->{new[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
