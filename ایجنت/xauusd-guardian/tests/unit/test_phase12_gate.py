from pathlib import Path

from scripts.phase12_gate import GateStatus, evaluate_phase12_gates, repository_gate_state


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
    result = repository_gate_state(Path(__file__).parents[2])
    assert result.status is GateStatus.BLOCKED
    assert "A09_MISSING" in result.blockers
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers
