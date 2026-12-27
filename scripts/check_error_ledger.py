"""Validate and extend docs/errors.jsonl, the append-only error-learning ledger.

Every recorded defect is either OPEN (with a reason) or FIXED (with a regression test
that exists in the repository). Records are hash-chained like validation/ledger.py, so
past entries cannot be silently edited.

Usage:
    python scripts/check_error_ledger.py                 # validate (exit 1 on problems)
    python scripts/check_error_ledger.py --append JSON   # validate, then append one record
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "docs" / "errors.jsonl"
REQUIRED = ("id", "date", "component", "symptom", "root_cause", "status", "regression_test", "fix_ref")
STATUSES = {"OPEN", "FIXED"}
GENESIS = "0" * 64


def record_hash(body: dict) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def effective_counts(rows: list[dict]) -> tuple[int, int, int, int]:
    """Return issue count, effective fixed count, open count, and resolution-event count."""
    issues = [row for row in rows if not row.get("resolves")]
    resolved = {row["resolves"] for row in rows if row.get("resolves")}
    fixed = sum(1 for row in issues if row.get("status") == "FIXED") + len(resolved)
    opened = sum(1 for row in issues if row.get("status") == "OPEN" and row.get("id") not in resolved)
    return len(issues), fixed, opened, len(resolved)


def check(path: Path = LEDGER, root: Path = ROOT) -> list[str]:
    problems: list[str] = []
    try:
        rows = load(path)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot parse ledger: {exc}"]
    prev = GENESIS
    seen: set[str] = set()
    records: dict[str, dict] = {}
    resolved: set[str] = set()
    for n, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            problems.append(f"#{n}: record must be a JSON object")
            continue
        rid = row.get("id", f"#{n}")
        missing = [k for k in REQUIRED if k not in row]
        if missing:
            problems.append(f"{rid}: missing fields {missing}")
            continue
        if row["id"] in seen:
            problems.append(f"{rid}: duplicate id")
        seen.add(row["id"])
        if row.get("prev_hash") != prev:
            problems.append(f"{rid}: hash chain broken (prev_hash mismatch)")
        body = {k: v for k, v in row.items() if k != "record_hash"}
        if row.get("record_hash") != record_hash(body):
            problems.append(f"{rid}: record_hash does not match content (edited after append?)")
        prev = row.get("record_hash", "")
        if row["status"] not in STATUSES:
            problems.append(f"{rid}: unknown status {row['status']!r}")
        target_id = row.get("resolves")
        if target_id is not None:
            if row["status"] != "FIXED":
                problems.append(f"{rid}: resolution event must have FIXED status")
            if not isinstance(target_id, str) or not target_id:
                problems.append(f"{rid}: resolves must be a non-empty earlier issue id")
            elif target_id not in records:
                problems.append(f"{rid}: resolves must reference an earlier OPEN issue: {target_id}")
            elif records[target_id]["status"] != "OPEN":
                problems.append(f"{rid}: resolves target is not OPEN: {target_id}")
            elif target_id in resolved:
                problems.append(f"{rid}: issue already resolved: {target_id}")
            else:
                resolved.add(target_id)
        if not (root / row["component"]).exists():
            problems.append(f"{rid}: component path does not exist: {row['component']}")
        if row["status"] == "FIXED":
            if not str(row["regression_test"]).strip() or not (root / row["regression_test"]).exists():
                problems.append(f"{rid}: FIXED but regression_test is missing or absent: {row['regression_test']!r}")
            if not row["fix_ref"]:
                problems.append(f"{rid}: FIXED without fix_ref")
        else:
            if not row.get("open_reason"):
                problems.append(f"{rid}: OPEN without open_reason")
        records[row["id"]] = row
    return problems

def append(record: dict, path: Path = LEDGER) -> dict:
    rows = load(path)
    prev = rows[-1]["record_hash"] if rows else GENESIS
    body = dict(record, prev_hash=prev)
    body["record_hash"] = record_hash(body)
    candidate_rows = rows + [body]
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in candidate_rows), encoding="utf-8")
    problems = check(tmp)
    tmp.unlink()
    if problems:
        raise ValueError("record rejected: " + "; ".join(problems))
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(body, ensure_ascii=False) + "\n")
    return body


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--append", metavar="JSON", help="append one record (JSON object, without prev_hash/record_hash)")
    args = parser.parse_args(argv)
    if args.append:
        try:
            body = append(json.loads(args.append))
        except (ValueError, KeyError, TypeError) as exc:
            print(f"REJECTED: {exc}")
            return 1
        print(f"appended {body['id']}")
    problems = check()
    rows = load(LEDGER)
    if problems:
        print("ERROR LEDGER: FAIL")
        for p in problems:
            print(" -", p)
        return 1
    issues, fixed, opened, resolutions = effective_counts(rows)
    print(f"ERROR LEDGER: PASS ({issues} issues, {fixed} fixed/resolved, {opened} open; {resolutions} append-only resolutions)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
