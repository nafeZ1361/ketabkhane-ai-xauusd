"""Render a compact PR/decision status table from a JSON snapshot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path, required=True)
    args = parser.parse_args()
    payload = json.loads(args.json.read_text(encoding="utf-8"))
    rows = payload.get("rows", payload if isinstance(payload, list) else [])
    print("| PR | branch | head | CI | decision | state |")
    print("|---:|---|---|---|---|---|")
    for r in rows:
        print(
            f"| {r.get('pr','')} | {r.get('branch','')} | {str(r.get('head_sha',''))[:10]} | "
            f"{r.get('ci_success','')}/{r.get('ci_total','')} | {r.get('decision','')} | {r.get('merge_state','')} |"
        )
    print(f"\nrows={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
