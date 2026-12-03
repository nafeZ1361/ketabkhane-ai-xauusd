"""Tests for the Phase 12 gate evaluator.

The gate is exercised against synthetic project roots, never against booleans:
the previous version accepted ``approval_a09_present=True``, which made it
possible to assert a PASS into existence. Each test below writes real record
files and asserts what the gate derives from them.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from phase12_support import approval, chain, risk_record, seal

from scripts import phase12_gate as gate
from scripts import phase12_manifest as manifest_module

ROOT = Path(__file__).resolve().parents[2]
CONTRACT_LINE = 'CONTRACT_VERSION = "phase12.execution_boundary.v2"\n'


def write(root: Path, relative: str, content: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    return path


def make_root(tmp_path: Path, *, with_manifest: bool = True, verdict: dict | None = None) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    records, risk = chain()
    assert risk is not None
    for record in records:
        write(root, f"approvals/{record['approval_id']}.json", json.dumps(record, indent=2))
    boundary = write(root, "scripts/phase12_boundary.py", CONTRACT_LINE)
    if with_manifest:
        import hashlib

        digest = hashlib.sha256(boundary.read_bytes()).hexdigest()
        body = {
            "schema": "phase12.artifact_manifest.v1",
            "phase": 12,
            "contract": "phase12.execution_boundary.v2",
            "artifacts": {"scripts/phase12_boundary.py": digest},
        }
        write(root, "evidence/phase12/risk-manifest.json", json.dumps(body, indent=2))
    if verdict is not None:
        write(root, "evidence/phase12/inspector-verdict.json", json.dumps(verdict, indent=2))
    return root


GOOD_VERDICT = {
    "verdict": "PASS",
    "phase": 12,
    "independence": "ESTABLISHED",
    "target_commit": "c6b8018bd28faa1e242cdf3ca40869bfc0a417d4",
}


# --- the repository snapshot must never pass on its own -------------------


def test_repository_snapshot_is_blocked() -> None:
    result = gate.evaluate_phase12_gate(ROOT)
    assert result.status is gate.GateStatus.BLOCKED
    assert result.exit_code == 2
    assert "EXECUTION_AUTHORIZATION_MISSING" in result.blockers
    assert "ACCOUNT_DATA_AUTHORIZATION_MISSING" in result.blockers
    assert "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED" in result.blockers
    assert "APPROVAL_CHAIN_INVALID" not in result.blockers
    assert "EXECUTION_AUTHORIZATION_UNUSABLE" in result.blockers
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers
    assert "INSPECTOR_PASS_MISSING" in result.blockers


def test_repository_gate_has_no_boolean_entry_point() -> None:
    """The old signature took seven booleans; that surface must be gone."""

    import inspect

    signature = inspect.signature(gate.evaluate_phase12_gate)
    assert list(signature.parameters) == ["root"]
    assert not hasattr(gate, "evaluate_phase12_gates")


def test_empty_project_is_blocked_with_every_reason() -> None:
    result = gate.evaluate_phase12_gate(Path("does-not-exist"))
    assert result.status is gate.GateStatus.BLOCKED
    assert set(result.blockers) >= {
        "EXECUTION_AUTHORIZATION_MISSING",
        "ACCOUNT_DATA_AUTHORIZATION_MISSING",
        "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED",
        "APPROVAL_CHAIN_INVALID",
        "EXECUTION_AUTHORIZATION_UNUSABLE",
        "RISK_DATA_CONTRACT_MISSING",
        "EXECUTION_BOUNDARY_NOT_FROZEN",
        "RISK_MANIFEST_NOT_FROZEN",
        "INSPECTOR_PASS_MISSING",
    }


# --- a fully consistent synthetic project ---------------------------------


def test_synthetic_verdict_without_trusted_candidate_sha_is_blocked(tmp_path: Path, monkeypatch) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    monkeypatch.delenv("GUARDIAN_EXPECTED_TARGET_SHA", raising=False)
    monkeypatch.delenv("GITHUB_EVENT_PATH", raising=False)
    monkeypatch.delenv("GITHUB_SHA", raising=False)
    result = gate.evaluate_phase12_gate(root)
    assert "INSPECTOR_PASS_MISSING" in result.blockers
    assert result.status is gate.GateStatus.BLOCKED


def test_inspector_verdict_must_match_trusted_candidate_sha(tmp_path: Path, monkeypatch) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    monkeypatch.setenv("GUARDIAN_EXPECTED_TARGET_SHA", GOOD_VERDICT["target_commit"])
    result = gate.evaluate_phase12_gate(root)
    assert gate.inspector_pass(root) is True
    assert "INSPECTOR_PASS_MISSING" not in result.blockers
    assert "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED" in result.blockers
    assert result.status is gate.GateStatus.BLOCKED, result.blockers


def test_stale_inspector_sha_is_rejected(tmp_path: Path, monkeypatch) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    monkeypatch.setenv("GUARDIAN_EXPECTED_TARGET_SHA", "0" * 40)
    assert gate.inspector_pass(root) is False


def test_missing_manifest_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, with_manifest=False, verdict=GOOD_VERDICT)
    result = gate.evaluate_phase12_gate(root)
    assert "RISK_MANIFEST_NOT_FROZEN" in result.blockers
    assert "EXECUTION_BOUNDARY_NOT_FROZEN" in result.blockers


def test_edited_boundary_source_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    write(root, "scripts/phase12_boundary.py", CONTRACT_LINE + "# edited\n")
    result = gate.evaluate_phase12_gate(root)
    assert "EXECUTION_BOUNDARY_NOT_FROZEN" in result.blockers


def test_boundary_without_the_declared_version_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    import hashlib

    stripped = write(root, "scripts/phase12_boundary.py", "# no version here\n")
    digest = hashlib.sha256(stripped.read_bytes()).hexdigest()
    body = {
        "schema": "phase12.artifact_manifest.v1",
        "phase": 12,
        "artifacts": {"scripts/phase12_boundary.py": digest},
    }
    write(root, "evidence/phase12/risk-manifest.json", json.dumps(body, indent=2))
    assert gate.boundary_contract_frozen(root) is False


def test_manifest_without_artifacts_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    body = {"schema": "phase12.artifact_manifest.v1", "phase": 12, "artifacts": {}}
    write(root, "evidence/phase12/risk-manifest.json", json.dumps(body, indent=2))
    assert gate.manifest_problems(root) == ["NO_ARTIFACTS"]


def test_manifest_with_wrong_phase_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    body = {
        "schema": "phase12.artifact_manifest.v1",
        "phase": 11,
        "artifacts": {"scripts/phase12_boundary.py": "0" * 64},
    }
    write(root, "evidence/phase12/risk-manifest.json", json.dumps(body, indent=2))
    assert "WRONG_PHASE" in gate.manifest_problems(root)


# --- risk path ------------------------------------------------------------


def test_absent_risk_record_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    (root / "approvals" / "A-06.json").unlink()
    execution = json.loads((root / "approvals" / "A-07.json").read_text(encoding="utf-8"))
    execution["prev_sha256"] = json.loads((root / "approvals" / "A-04.json").read_text(encoding="utf-8"))["record_sha256"]
    write(root, "approvals/A-07.json", json.dumps(seal(execution), indent=2))
    result = gate.evaluate_phase12_gate(root)
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers


def test_risk_record_not_named_in_prerequisites_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    execution = json.loads((root / "approvals" / "A-07.json").read_text(encoding="utf-8"))
    execution["prerequisites"] = ["A-04"]
    write(root, "approvals/A-07.json", json.dumps(seal(execution), indent=2))
    result = gate.evaluate_phase12_gate(root)
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers


def test_denied_risk_record_blocks(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    denied = risk_record("A-06", decision="DENIED", prev_sha256=json.loads((root / "approvals" / "A-04.json").read_text(encoding="utf-8"))["record_sha256"], prerequisites=("A-04",), single_use=False)
    write(root, "approvals/A-06.json", json.dumps(denied, indent=2))
    execution = json.loads((root / "approvals" / "A-07.json").read_text(encoding="utf-8"))
    execution["prev_sha256"] = denied["record_sha256"]
    write(root, "approvals/A-07.json", json.dumps(seal(execution), indent=2))
    result = gate.evaluate_phase12_gate(root)
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers


def test_risk_path_requires_phase_12(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    wrong_phase = risk_record("A-06", phase=11, prev_sha256=json.loads((root / "approvals" / "A-04.json").read_text(encoding="utf-8"))["record_sha256"], prerequisites=("A-04",), single_use=False)
    write(root, "approvals/A-06.json", json.dumps(wrong_phase, indent=2))
    execution = json.loads((root / "approvals" / "A-07.json").read_text(encoding="utf-8"))
    execution["prev_sha256"] = wrong_phase["record_sha256"]
    write(root, "approvals/A-07.json", json.dumps(seal(execution), indent=2))
    result = gate.evaluate_phase12_gate(root)
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers


# --- inspector verdict ----------------------------------------------------


@pytest.mark.parametrize(
    "verdict",
    [
        None,
        {**GOOD_VERDICT, "verdict": "FAIL"},
        {**GOOD_VERDICT, "verdict": "BLOCKED"},
        {**GOOD_VERDICT, "independence": "NOT_ESTABLISHED"},
        {**GOOD_VERDICT, "phase": 11},
        {**GOOD_VERDICT, "target_commit": None},
        {"verdict": "PASS"},
    ],
    ids=["absent", "fail", "blocked", "no-independence", "wrong-phase", "no-sha", "minimal"],
)
def test_inspector_verdict_cannot_self_certify(tmp_path: Path, verdict) -> None:
    root = make_root(tmp_path, verdict=verdict)
    result = gate.evaluate_phase12_gate(root)
    assert "INSPECTOR_PASS_MISSING" in result.blockers


def test_inspector_verdict_is_never_authorization(tmp_path: Path) -> None:
    """A PASS verdict clears its blocker but cannot supply the risk approval."""

    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    (root / "approvals" / "A-06.json").unlink()
    execution = json.loads((root / "approvals" / "A-07.json").read_text(encoding="utf-8"))
    execution["prev_sha256"] = json.loads((root / "approvals" / "A-04.json").read_text(encoding="utf-8"))["record_sha256"]
    execution["prerequisites"] = ["A-04"]
    write(root, "approvals/A-07.json", json.dumps(seal(execution), indent=2))
    result = gate.evaluate_phase12_gate(root)
    assert "INSPECTOR_PASS_MISSING" in result.blockers
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers
    assert "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED" in result.blockers
    assert result.status is gate.GateStatus.BLOCKED


# --- chain ----------------------------------------------------------------


def test_tampered_record_breaks_the_chain(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    record = json.loads((root / "approvals" / "A-07.json").read_text(encoding="utf-8"))
    record["decision"] = "DENIED"
    write(root, "approvals/A-07.json", json.dumps(record, indent=2))
    result = gate.evaluate_phase12_gate(root)
    assert "APPROVAL_CHAIN_INVALID" in result.blockers
    assert "EXECUTION_AUTHORIZATION_UNUSABLE" in result.blockers


def test_legacy_record_alone_is_unusable(tmp_path: Path) -> None:
    root = tmp_path / "legacy"
    root.mkdir()
    legacy = json.loads((ROOT / "approvals" / "A-09.json").read_text(encoding="utf-8"))
    write(root, "approvals/A-09.json", json.dumps(legacy, indent=2))
    result = gate.evaluate_phase12_gate(root)
    assert "EXECUTION_AUTHORIZATION_UNUSABLE" in result.blockers


# --- record verifier ------------------------------------------------------


def test_verify_approval_record_on_real_a09() -> None:
    assert gate.verify_approval_record(ROOT / "approvals" / "A-09.json") == (True, "VALID")


def test_verify_approval_record_missing_and_broken(tmp_path: Path) -> None:
    assert gate.verify_approval_record(tmp_path / "absent.json") == (False, "MISSING")
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    assert gate.verify_approval_record(broken) == (False, "UNREADABLE")


def test_tampered_copy_is_rejected(tmp_path: Path) -> None:
    record = json.loads((ROOT / "approvals" / "A-09.json").read_text(encoding="utf-8"))
    record["scope"] = record["scope"] + " (tampered)"
    path = tmp_path / "A-09.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    assert gate.verify_approval_record(path) == (False, "DIGEST_MISMATCH")


def test_gate_module_has_no_boolean_evidence() -> None:
    import ast

    source = (ROOT / "scripts" / "phase12_gate.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "evaluate_phase12_gate":
            annotations = [arg.annotation for arg in node.args.args]
            assert len(annotations) == 1
    assert "def evaluate_phase12_gates" not in source


def test_gate_main_runs_against_the_repository(capsys) -> None:
    code = gate.main([str(ROOT)])
    captured = capsys.readouterr().out
    assert code == 2
    assert "BLOCKED" in captured


def test_missing_a04_blocks_even_when_risk_and_execution_records_exist(tmp_path: Path) -> None:
    root = make_root(tmp_path, verdict=GOOD_VERDICT)
    (root / "approvals" / "A-04.json").unlink()
    result = gate.evaluate_phase12_gate(root)
    assert "ACCOUNT_DATA_AUTHORIZATION_MISSING" in result.blockers
    assert "RISK_DATA_CONTRACT_MISSING" in result.blockers
    assert "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED" in result.blockers
    assert result.status is gate.GateStatus.BLOCKED
