import json
from pathlib import Path

from scripts.phase12_gate import (
    GateStatus,
    boundary_contract_frozen,
    evaluate_phase12_gates,
    repository_gate_state,
    verify_approval_record,
)

ROOT = Path(__file__).parents[2]


def test_phase12_blocks_without_a09_and_risk_contract() -> None:
    result = evaluate_phase12_gates(
        approval_a09_present=False,
        approval_a09_hash_valid=False,
        approval_a04_present=False,
        execution_boundary_frozen=True,
        fixed_volume_contract_accepted=False,
        risk_manifest_frozen=True,
        independent_inspector_pass=True,
    )
    assert result.status is GateStatus.BLOCKED
    assert result.exit_code == 2
    assert "A09_MISSING" in result.blockers
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers


def test_phase12_accepts_a04_path_only_when_all_other_gates_pass() -> None:
    result = evaluate_phase12_gates(
        approval_a09_present=True,
        approval_a09_hash_valid=True,
        approval_a04_present=True,
        execution_boundary_frozen=True,
        fixed_volume_contract_accepted=False,
        risk_manifest_frozen=True,
        independent_inspector_pass=True,
    )
    assert result.status is GateStatus.PASS
    assert result.exit_code == 0
    assert result.blockers == ()


def test_fixed_volume_is_an_alternative_to_a04_but_not_to_other_gates() -> None:
    result = evaluate_phase12_gates(
        approval_a09_present=True,
        approval_a09_hash_valid=True,
        approval_a04_present=False,
        execution_boundary_frozen=True,
        fixed_volume_contract_accepted=True,
        risk_manifest_frozen=True,
        independent_inspector_pass=True,
    )
    assert result.status is GateStatus.PASS


def test_repository_snapshot_does_not_synthesize_missing_authorization() -> None:
    """A-09 exists at HEAD, so the truthful blocker is the missing risk contract.

    The intent of this test is unchanged: the repository alone must never yield
    PASS. What moved is the premise — A-09 was added after the first version of
    this test was written, so asserting A09_MISSING would now be false.
    """

    result = repository_gate_state(ROOT)
    assert result.status is GateStatus.BLOCKED
    assert result.exit_code == 2
    assert "A09_MISSING" not in result.blockers
    assert "A09_HASH_INVALID" not in result.blockers
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers
    assert "INSPECTOR_PASS_MISSING" in result.blockers


def test_repository_a09_record_verifies_and_chains_to_a08() -> None:
    valid, reason = verify_approval_record(ROOT / "approvals" / "A-09.json")
    assert (valid, reason) == (True, "VALID")
    a09 = json.loads((ROOT / "approvals" / "A-09.json").read_text(encoding="utf-8"))
    a08 = json.loads((ROOT / "approvals" / "A-08.json").read_text(encoding="utf-8"))
    assert a09["prev_sha256"] == a08["record_sha256"]


def test_tampered_record_body_is_rejected(tmp_path: Path) -> None:
    record = json.loads((ROOT / "approvals" / "A-09.json").read_text(encoding="utf-8"))
    record["scope"] = record["scope"] + " (tampered)"
    path = tmp_path / "A-09.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    valid, reason = verify_approval_record(path)
    assert valid is False
    assert reason == "DIGEST_MISMATCH"


def test_missing_or_malformed_record_is_rejected(tmp_path: Path) -> None:
    assert verify_approval_record(tmp_path / "absent.json") == (False, "MISSING")
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    assert verify_approval_record(broken) == (False, "UNREADABLE")


def test_execution_boundary_contract_is_frozen() -> None:
    assert boundary_contract_frozen(ROOT) is True
