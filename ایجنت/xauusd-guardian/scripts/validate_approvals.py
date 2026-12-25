"""Read-only validator for Guardian approval records.

Never rewrites, repairs, normalises or deletes a record. It reads each
`approvals/A-*.json`, checks it against `approvals/APPROVAL_RECORD.schema.json`
(a deliberately small JSON-Schema subset, implemented with the standard library
because no schema library is installed and installing one is not authorized),
recomputes `record_sha256`, verifies the `prev_sha256` chain, and reports the
authorization-profile gap separately.

Exit codes
    0  every record is structurally valid and the chain is intact
    1  at least one record is structurally invalid, or the chain is broken
    2  usage error (schema missing/unreadable, no such directory)

`--strict-authorization` additionally exits 1 when any record lacks the
authorization-profile fields. Without it, that gap is reported but does not
change the exit code, because it is missing external evidence rather than a
malformed record.

Usage
    python scripts/validate_approvals.py
    python scripts/validate_approvals.py --json
    python scripts/validate_approvals.py --strict-authorization
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "approvals"
DEFAULT_SCHEMA = DEFAULT_DIR / "APPROVAL_RECORD.schema.json"


class SchemaUnsupported(RuntimeError):
    """Raised when the schema uses a keyword this validator does not implement."""


def _json_type_name(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int) and not isinstance(value, bool):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def _matches_type(value: object, expected: str) -> bool:
    actual = _json_type_name(value)
    if expected == actual:
        return True
    if expected == "number" and actual == "integer":
        return True
    return False


_DATETIME = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
)


def _is_valid_datetime(value: str) -> bool:
    if _DATETIME.fullmatch(value) is None:
        return False
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except (ValueError, OverflowError):
        return False


def _check_node(value: object, node: dict, path: str, errors: list[str]) -> None:
    """Validate one JSON value against one schema node (supported subset only)."""

    declared = node.get("type")
    if declared is not None:
        expected = declared if isinstance(declared, list) else [declared]
        if not any(_matches_type(value, name) for name in expected):
            errors.append(
                f"{path}: expected {' or '.join(expected)}, got {_json_type_name(value)}"
            )
            return

    if "enum" in node and value not in node["enum"]:
        allowed = ", ".join(json.dumps(item) for item in node["enum"])
        errors.append(f"{path}: {json.dumps(value)} is not one of [{allowed}]")

    if isinstance(value, str):
        minimum = node.get("minLength")
        if minimum is not None and len(value) < minimum:
            errors.append(f"{path}: shorter than minLength {minimum}")
        pattern = node.get("pattern")
        if pattern is not None and re.search(pattern, value) is None:
            errors.append(f"{path}: does not match pattern {pattern}")
        if node.get("format") == "date-time" and not _is_valid_datetime(value):
            errors.append(f"{path}: not a valid RFC 3339 date-time")

    if isinstance(value, dict):
        for field in node.get("required", []):
            if field not in value:
                errors.append(f"{path}.{field}: required field is missing")
        properties = node.get("properties", {})
        if node.get("additionalProperties") is False:
            for field in value:
                if field not in properties:
                    errors.append(f"{path}.{field}: additional property not allowed")
        for field, sub in properties.items():
            if field in value:
                _check_node(value[field], sub, f"{path}.{field}", errors)


def load_schema(schema_path: Path) -> dict:
    if not schema_path.is_file():
        raise SystemExit(f"schema not found: {schema_path}")
    return json.loads(schema_path.read_text(encoding="utf-8"))


def recompute_record_hash(body: dict) -> str:
    """Reproduce scripts/record_approval.py: sha256 of the body without record_sha256."""
    stripped = {key: value for key, value in body.items() if key != "record_sha256"}
    digest = hashlib.sha256(
        json.dumps(stripped, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return f"sha256:{digest}"


def validate_directory(records_dir: Path, schema: dict) -> dict:
    """Return a deterministic report. Pure function; touches nothing on disk."""

    def approval_order(path: Path) -> tuple[int, str]:
        match = re.fullmatch(r"A-(\d{2})", path.stem)
        return (int(match.group(1)), path.name) if match else (2**63 - 1, path.name)

    files = sorted(records_dir.glob("A-*.json"), key=approval_order)
    authorization_required = list(schema.get("x-authorization-required", []))
    reports: list[dict] = []
    expected_prev = "GENESIS"

    for path in files:
        entry: dict[str, object] = {
            "path": str(path.relative_to(records_dir.parent)),
            "schema_errors": [],
            "hash_ok": None,
            "chain_ok": None,
            "authorization_missing": [],
        }
        try:
            body = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            entry["schema_errors"] = [f"record: unreadable or invalid JSON ({error})"]
            reports.append(entry)
            continue

        errors: list[str] = []
        _check_node(body, schema, "record", errors)
        entry["schema_errors"] = errors

        if isinstance(body, dict) and "record_sha256" in body:
            entry["hash_ok"] = recompute_record_hash(body) == body.get("record_sha256")

        if isinstance(body, dict):
            previous = body.get("prev_sha256")
            entry["chain_ok"] = previous == expected_prev
            expected_prev = str(body.get("record_sha256", expected_prev))
            entry["authorization_missing"] = [
                field for field in authorization_required if field not in body
            ]

        reports.append(entry)

    structurally_invalid = [
        item for item in reports if item["schema_errors"] or item["hash_ok"] is False
    ]
    chain_broken = [item for item in reports if item["chain_ok"] is False]
    authorization_gaps = [
        item for item in reports if item["authorization_missing"]
    ]

    return {
        "schema_id": schema.get("$id", ""),
        "schema_dialect": schema.get("$schema", ""),
        "records_dir": str(records_dir.name),
        "checked": len(reports),
        "structurally_valid": len(reports) - len(structurally_invalid),
        "structurally_invalid": len(structurally_invalid),
        "chain_intact": not chain_broken,
        "records_with_authorization_gap": len(authorization_gaps),
        "records": reports,
    }


def render_text(report: dict) -> str:
    lines = [
        f"schema        : {report['schema_id']}",
        f"dialect       : {report['schema_dialect']}",
        f"records       : {report['checked']} checked, "
        f"{report['structurally_valid']} structurally valid, "
        f"{report['structurally_invalid']} invalid",
        f"hash chain    : {'intact' if report['chain_intact'] else 'BROKEN'}",
        f"authorization : {report['records_with_authorization_gap']} record(s) lack the "
        f"authorization profile",
    ]
    for item in report["records"]:
        lines.append("")
        lines.append(f"[{item['path']}]")
        lines.append(f"  schema_errors : {len(item['schema_errors'])}")
        for error in item["schema_errors"]:
            lines.append(f"    - {error}")
        lines.append(f"  record_sha256 : {'match' if item['hash_ok'] else 'MISMATCH'}")
        lines.append(f"  prev_sha256   : {'ok' if item['chain_ok'] else 'BROKEN'}")
        if item["authorization_missing"]:
            lines.append(
                "  missing for authorization: "
                + ", ".join(item["authorization_missing"])
            )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only approval-record validator")
    parser.add_argument("--dir", default=str(DEFAULT_DIR), help="directory holding A-*.json")
    parser.add_argument("--schema", default=str(DEFAULT_SCHEMA), help="schema file")
    parser.add_argument("--json", action="store_true", help="emit deterministic JSON")
    parser.add_argument(
        "--strict-authorization",
        action="store_true",
        help="exit 1 when any record lacks the authorization profile",
    )
    args = parser.parse_args(argv)

    records_dir = Path(args.dir)
    if not records_dir.is_dir():
        print(f"records directory not found: {records_dir}", file=sys.stderr)
        return 2

    schema = load_schema(Path(args.schema))
    report = validate_directory(records_dir, schema)

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_text(report))

    if report["structurally_invalid"] or not report["chain_intact"]:
        return 1
    if args.strict_authorization and report["records_with_authorization_gap"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
