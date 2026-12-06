"""Lint UTF-8, headings and relative Markdown links."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    failures = []
    for path in args.paths:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            failures.append(f"{path}: not UTF-8: {exc}")
            continue
        if not text.lstrip().startswith("#"):
            failures.append(f"{path}: missing heading")
        for target in re.findall(r"\]\(([^)#]+)\)", text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (path.parent / target.split("?")[0]).resolve()
            if not resolved.exists():
                failures.append(f"{path}: broken link {target}")
    if failures:
        print("\n".join(failures))
        return 1
    print(f"doc_lint PASS ({len(args.paths)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
