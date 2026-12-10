"""Adversarial regression tests for the Phase 12 Inspector trust boundary.

The current implementation is intentionally fail-closed. These tests make
sure candidate-authored reports and attestation-shaped files cannot turn a
local assertion into trusted workflow provenance.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts import phase12_gate as gate


@pytest.mark.parametrize(
    "report,proof",
    [
        ({"verdict": "PASS", "independence": "ESTABLISHED"}, {"signature": "missing"}),
        (
            {"verdict": "PASS", "independence": "ESTABLISHED", "target_commit": "0" * 40},
            {"repository": "attacker/fork", "workflow": ".github/workflows/evil.yml"},
        ),
        (
            {"verdict": "PASS", "independence": "ESTABLISHED", "target_commit": "1" * 40},
            {"repository": "nafeZ1361/ketabkhane-ai-xauusd", "workflow": ".github/workflows/guardian-phase12-independent-inspector.yml", "conclusion": "failure"},
        ),
        (
            {"verdict": "PASS", "independence": "ESTABLISHED", "target_commit": "2" * 40},
            {"repository": "nafeZ1361/ketabkhane-ai-xauusd", "workflow": ".github/workflows/guardian-phase12-independent-inspector.yml", "conclusion": "success", "run_id": 1, "attempt": 1, "replayed": True},
        ),
        ({"verdict": "PASS", "independence": "ESTABLISHED", "target_commit": "3" * 40}, {"signature": "forged", "subject_digest": "0" * 64}),
    ],
    ids=["unsigned", "wrong-identity", "failed-run", "replay", "forged-signature"],
)
def test_candidate_authored_attestation_lookalikes_never_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, report: dict, proof: dict
) -> None:
    evidence = tmp_path / "evidence" / "phase12"
    evidence.mkdir(parents=True)
    (evidence / "inspector-verdict.json").write_text(
        json.dumps(report), encoding="utf-8"
    )
    (evidence / "trusted-inspector-attestation.json").write_text(
        json.dumps(proof), encoding="utf-8"
    )
    monkeypatch.setenv("GUARDIAN_EXPECTED_TARGET_SHA", "a" * 40)

    assert gate.inspector_pass(tmp_path) is False


def test_missing_or_unreadable_attestation_remains_blocked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    evidence = tmp_path / "evidence" / "phase12"
    evidence.mkdir(parents=True)
    (evidence / "inspector-verdict.json").write_text(
        "{not-json", encoding="utf-8"
    )
    monkeypatch.setenv("GUARDIAN_EXPECTED_TARGET_SHA", "b" * 40)

    assert gate.inspector_pass(tmp_path) is False


def test_expected_sha_from_environment_is_not_itself_a_trust_proof(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GUARDIAN_EXPECTED_TARGET_SHA", "c" * 40)
    assert gate.inspector_pass(tmp_path) is False


def test_invalid_expected_sha_does_not_open_the_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GUARDIAN_EXPECTED_TARGET_SHA", "not-a-commit")
    assert gate.inspector_pass(tmp_path) is False
