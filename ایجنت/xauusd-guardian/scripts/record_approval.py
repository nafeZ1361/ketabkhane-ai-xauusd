"""Write a hash-chained approval record under approvals/.

A hash proves the record was not edited afterwards. It does NOT prove human
identity — never describe these records as cryptographic signatures.

Usage:
    python scripts/record_approval.py --id A-01 ^
        --action "create project workspace" --scope "xauusd-guardian/**" ^
        --phase 1 --approver "icFixer.ir (human, AutoClaw chat)" --expires none
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.audit.evidence import sha256_text  # noqa: E402

APPROVALS = ROOT / "approvals"


def _approval_sort_key(path: Path) -> tuple[int, str]:
    match = re.fullmatch(r"A-(\d{2})", path.stem)
    if match is None:
        return (2**63 - 1, path.name)
    return (int(match.group(1)), path.name)


def _existing_approvals() -> list[Path]:
    return sorted(APPROVALS.glob("A-*.json"), key=_approval_sort_key)


def _is_append_id(approval_id: str) -> bool:
    if re.fullmatch(r"A-\d{2}", approval_id) is None:
        return False
    existing = _existing_approvals()
    target = APPROVALS / f"{approval_id}.json"
    return not existing or _approval_sort_key(target) > _approval_sort_key(existing[-1])


def _previous_hash() -> str:
    existing = _existing_approvals()
    if not existing:
        return "GENESIS"
    last = json.loads(existing[-1].read_text(encoding="utf-8"))
    return last["record_sha256"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    parser.add_argument("--action", required=True)
    parser.add_argument("--scope", required=True)
    parser.add_argument("--phase", required=True)
    parser.add_argument("--approver", required=True)
    parser.add_argument("--expires", default="none")
    parser.add_argument("--note", default="")
    args = parser.parse_args(argv)

    if re.fullmatch(r"A-\d{2}", args.id) is None:
        print("refusing invalid approval id; expected exactly two digits after A-")
        return 2

    APPROVALS.mkdir(exist_ok=True)
    target = APPROVALS / f"{args.id}.json"
    if target.exists():
        print(f"refusing to overwrite existing approval: {target}")
        return 1
    existing = _existing_approvals()
    if not _is_append_id(args.id):
        latest = existing[-1].stem if existing else "none"
        print(f"refusing non-append approval id {args.id}; latest is {latest}")
        return 1

    body = {
        "approval_id": args.id,
        "action": args.action,
        "scope": args.scope,
        "phase": args.phase,
        "granted_utc": datetime.now(timezone.utc).isoformat(),
        "approver": args.approver,
        "expires": args.expires,
        "note": args.note,
        "prev_sha256": _previous_hash(),
    }
    body["record_sha256"] = sha256_text(json.dumps(body, sort_keys=True))
    target.write_text(json.dumps(body, indent=2, sort_keys=True), encoding="utf-8")
    print(f"wrote {target}")
    print(f"record_sha256={body['record_sha256']}")
    print(f"prev_sha256={body['prev_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
