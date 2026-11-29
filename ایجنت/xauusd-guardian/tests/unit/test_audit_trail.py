"""F7 tamper-evident audit trail tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from guardian.audit.trail import AuditIntegrityError, TamperEvidentAuditTrail


def test_append_and_verify_chain_survives_restart(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    first = TamperEvidentAuditTrail(path)
    one = first.append("FIREWALL_DENY", {"reason": "ORDER_SEND", "safe": True})
    second = TamperEvidentAuditTrail(path)
    two = second.append("KILL_SWITCH_ACTIVE", {"state": "ACTIVE"})
    assert one["seq"] == 1
    assert two["seq"] == 2
    assert second.verify() == 2


def test_audit_payload_is_redacted_before_serialization(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append(
        "ACCOUNT_EVENT",
        {
            "balance": 1000.0,
            "nested": {"token": "secret-value", "symbol": "XAUUSD."},
            "note": "login=99887766 password=hunter2",
        },
    )
    raw = path.read_text(encoding="utf-8")
    assert "1000.0" not in raw
    assert "secret-value" not in raw
    assert "hunter2" not in raw
    assert "99887766" not in raw
    assert "XAUUSD." in raw
    assert trail.verify() == 1


def test_payload_tampering_is_detected(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append("SAFE_EVENT", {"value": "original"})
    value = json.loads(path.read_text(encoding="utf-8"))
    value["payload"]["value"] = "tampered"
    path.write_text(json.dumps(value) + "\n", encoding="utf-8")
    with pytest.raises(AuditIntegrityError, match="hash mismatch"):
        trail.verify()


def test_record_deletion_is_detected(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append("ONE", {})
    trail.append("TWO", {})
    trail.seal()
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(lines[:2]) + "\n", encoding="utf-8")
    with pytest.raises(AuditIntegrityError):
        trail.verify(require_seal=True)


def test_record_reordering_is_detected(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append("ONE", {})
    trail.append("TWO", {})
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(reversed(lines)) + "\n", encoding="utf-8")
    with pytest.raises(AuditIntegrityError):
        trail.verify()


def test_append_refuses_to_extend_a_tampered_trail(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append("ONE", {})
    raw = path.read_text(encoding="utf-8").replace('"event":"ONE"', '"event":"TAMPERED"')
    path.write_text(raw, encoding="utf-8")
    with pytest.raises(AuditIntegrityError):
        trail.append("TWO", {})


def test_append_never_truncates_existing_records(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append("ONE", {})
    trail.append("TWO", {})
    assert len(path.read_text(encoding="utf-8").splitlines()) == 2


def test_sealed_trail_rejects_future_append(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append("ONE", {})
    trail.seal()
    with pytest.raises(AuditIntegrityError, match="sealed"):
        trail.append("TWO", {})


def test_seal_detects_tail_deletion(tmp_path: Path):
    path = tmp_path / "audit.jsonl"
    trail = TamperEvidentAuditTrail(path)
    trail.append("ONE", {})
    trail.seal()
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text(lines[0] + "\n", encoding="utf-8")
    with pytest.raises(AuditIntegrityError, match="not sealed"):
        trail.verify(require_seal=True)

# F7 acceptance run trigger after workflow registration.
