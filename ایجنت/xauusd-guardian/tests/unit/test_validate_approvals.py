"""Tests for the read-only approval-record validator (T-015).

The validator must never modify a record, must be deterministic, and must
return a non-zero exit code when a record is structurally invalid - while
keeping a missing authorization profile separate from a malformed record.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

GUARDIAN = Path(__file__).resolve().parents[2]
SCRIPTS = GUARDIAN / "scripts"
VALIDATOR = SCRIPTS / "validate_approvals.py"
SCHEMA = GUARDIAN / "approvals" / "APPROVAL_RECORD.schema.json"
REAL_RECORDS = GUARDIAN / "approvals"

sys.path.insert(0, str(SCRIPTS))
import validate_approvals as validator  # noqa: E402


def make_record(**overrides: object) -> dict:
    body = {
        "approval_id": "A-77",
        "action": "test action",
        "scope": "tests/**",
        "phase": "1",
        "granted_utc": "2026-12-09T00:00:00+00:00",
        "approver": "tester",
        "expires": "none",
        "note": "",
        "prev_sha256": "GENESIS",
    }
    body.update(overrides)
    body["record_sha256"] = validator.recompute_record_hash(body)
    return body


def write_records(directory: Path, *bodies: dict) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for body in bodies:
        (directory / f"{body['approval_id']}.json").write_text(
            json.dumps(body, indent=2, sort_keys=True), encoding="utf-8"
        )


def run(directory: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), "--dir", str(directory), "--schema", str(SCHEMA), *extra],
        capture_output=True,
        text=True,
    )


@pytest.fixture(scope="module")
def schema() -> dict:
    return validator.load_schema(SCHEMA)


def test_valid_record_passes(tmp_path: Path, schema: dict) -> None:
    write_records(tmp_path, make_record())
    report = validator.validate_directory(tmp_path, schema)
    assert report["checked"] == 1
    assert report["structurally_invalid"] == 0
    assert report["chain_intact"] is True
    assert report["records"][0]["authorization_missing"]


def test_missing_required_field_is_reported(tmp_path: Path, schema: dict) -> None:
    body = make_record()
    body.pop("scope")
    write_records(tmp_path, body)
    report = validator.validate_directory(tmp_path, schema)
    errors = report["records"][0]["schema_errors"]
    assert any("record.scope: required field is missing" in error for error in errors)
    assert report["structurally_invalid"] == 1


def test_wrong_type_is_reported(tmp_path: Path, schema: dict) -> None:
    # Same id, so the file still matches A-*.json; the field type is what is wrong.
    write_records(tmp_path, make_record(action=123))
    report = validator.validate_directory(tmp_path, schema)
    errors = report["records"][0]["schema_errors"]
    assert any("record.action: expected string, got integer" in error for error in errors)


def test_invalid_enum_is_reported(tmp_path: Path, schema: dict) -> None:
    write_records(tmp_path, make_record(status="MAYBE"))
    report = validator.validate_directory(tmp_path, schema)
    errors = report["records"][0]["schema_errors"]
    assert any("record.status" in error and "not one of" in error for error in errors)


def test_additional_property_is_reported(tmp_path: Path, schema: dict) -> None:
    write_records(tmp_path, make_record(unexpected="value"))
    report = validator.validate_directory(tmp_path, schema)
    errors = report["records"][0]["schema_errors"]
    assert any("additional property not allowed" in error for error in errors)


def test_tampered_record_fails_the_hash_check(tmp_path: Path, schema: dict) -> None:
    body = make_record()
    body["action"] = "edited after signing"
    write_records(tmp_path, body)
    report = validator.validate_directory(tmp_path, schema)
    assert report["records"][0]["hash_ok"] is False
    assert report["structurally_invalid"] == 1


def test_broken_chain_is_reported(tmp_path: Path, schema: dict) -> None:
    first = make_record()
    second = make_record(approval_id="A-78", prev_sha256="sha256:" + "0" * 64)
    write_records(tmp_path, first, second)
    report = validator.validate_directory(tmp_path, schema)
    assert report["chain_intact"] is False


def test_all_existing_records_validate_and_stay_untouched() -> None:
    before = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(REAL_RECORDS.glob("A-*.json"))
    }
    result = run(REAL_RECORDS)
    after = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(REAL_RECORDS.glob("A-*.json"))
    }
    assert result.returncode == 0, result.stdout
    assert before == after
    assert len(before) == 6
    assert "6 checked, 6 structurally valid, 0 invalid" in result.stdout
    assert "hash chain    : intact" in result.stdout


def test_output_is_deterministic(tmp_path: Path) -> None:
    write_records(tmp_path, make_record())
    first = run(tmp_path, "--json")
    second = run(tmp_path, "--json")
    assert first.stdout == second.stdout
    assert first.returncode == second.returncode == 0


def test_exit_code_is_one_when_a_record_is_invalid(tmp_path: Path) -> None:
    body = make_record()
    body.pop("scope")
    write_records(tmp_path, body)
    assert run(tmp_path).returncode == 1


def test_strict_authorization_flips_the_exit_code_on_real_records() -> None:
    assert run(REAL_RECORDS).returncode == 0
    assert run(REAL_RECORDS, "--strict-authorization").returncode == 1


def test_missing_directory_is_a_usage_error(tmp_path: Path) -> None:
    assert run(tmp_path / "does-not-exist").returncode == 2


@pytest.mark.parametrize(
    "timestamp",
    ["2026-02-31T00:00:00Z", "2026-13-01T00:00:00Z", "2026-01-01T25:00:00Z", "2026-01-01T00:00:00+99:99"],
)
def test_calendar_invalid_datetime_is_rejected(tmp_path: Path, schema: dict, timestamp: str) -> None:
    write_records(tmp_path, make_record(granted_utc=timestamp))
    report = validator.validate_directory(tmp_path, schema)
    errors = report["records"][0]["schema_errors"]
    assert any("valid RFC 3339 date-time" in error for error in errors)
    assert report["structurally_invalid"] == 1


def test_natural_approval_order_is_used_for_chain_validation(tmp_path: Path, schema: dict) -> None:
    first = make_record(approval_id="A-09", prev_sha256="GENESIS")
    second = make_record(approval_id="A-10", prev_sha256=first["record_sha256"])
    write_records(tmp_path, second, first)
    report = validator.validate_directory(tmp_path, schema)
    assert report["chain_intact"] is True
