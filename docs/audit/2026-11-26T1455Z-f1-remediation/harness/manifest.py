"""Deterministic SHA-256 manifest over a tree (F1 freeze / inspection format).

Format verified by reproducing the prior independent audit's published digest
bb2af4192b6ea0150cfef6a293c30bf8d79fc7f7939c1b71fddf3f2bbc72316a exactly:

  line  = "<rel>\t<type>\t<size>\t<sha256>"      (LF, one per file)
  order = ascending by relative path (ordinal)
  text  = lines joined by LF, with one trailing LF
  manifest_sha256 = SHA-256 of that file's bytes

Excludes only the '.git' entry. ASCII only.
"""

from __future__ import annotations

import hashlib
import pathlib
import sys


def main() -> int:
    root = pathlib.Path(sys.argv[1]).resolve()
    out_prefix = pathlib.Path(sys.argv[2])
    rows: list[tuple[str, str, str, str]] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel == ".git" or rel.startswith(".git/"):
            continue
        data = path.read_bytes()
        rows.append((rel, "file", str(len(data)), hashlib.sha256(data).hexdigest()))
    rows.sort(key=lambda row: row[0])
    text = "\n".join("\t".join(row) for row in rows) + "\n"

    listing = out_prefix.with_suffix(".files.sha256")
    listing.parent.mkdir(parents=True, exist_ok=True)
    listing.write_bytes(text.encode("utf-8"))
    try:
        shown_root = root.relative_to(pathlib.Path.cwd()).as_posix()
    except ValueError:
        shown_root = root.as_posix()
    aggregate = hashlib.sha256(listing.read_bytes()).hexdigest()
    aggregate_text = (
        f"root={shown_root}\n"
        f"count={len(rows)}\n"
        f"listing_bytes={listing.stat().st_size}\n"
        f"manifest_sha256={aggregate}\n"
    )
    out_prefix.with_suffix(".manifest.sha256").write_text(
        aggregate_text, encoding="utf-8", newline=""
    )
    print(f"root={root}")
    print(f"count={len(rows)}")
    print(f"listing_bytes={listing.stat().st_size}")
    print(f"manifest_sha256={aggregate}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
