from __future__ import annotations

from copy import deepcopy

import pytest

from scripts.phase12_attestation_contract import validate_verified_attestation


def valid_payload():
    return {
        "cryptographically_verified": True,
        "trusted_root": "github",
        "identity": {
            "repository": "nafeZ1361/ketabkhane-ai-xauusd",
            "workflow": ".github/workflows/guardian-phase12-independent-inspector.yml",
            "predicate_type": "https://slsa.dev/provenance/v1",
        },
        "subject": {
            "sha256": "a" * 64,
            "commit": "b" * 40,
            "guardian_tree": "c" * 40,
        },
        "run": {
            "id": 123,
            "attempt": 1,
            "event": "workflow_dispatch",
            "conclusion": "success",
            "head_repository": "nafeZ1361/ketabkhane-ai-xauusd",
        },
        "inspector": {
            "verdict": "PASS",
            "independence": "ESTABLISHED",
            "acceptance_gate": "ELIGIBLE_FOR_OWNER_REVIEW",
        },
    }


def check(payload):
    return validate_verified_attestation(
        payload,
        expected_commit="b" * 40,
        expected_tree="c" * 40,
        expected_run_id=123,
        expected_run_attempt=1,
    )


def test_valid_verified_attestation_is_eligible_for_owner_review():
    assert check(valid_payload()) == (True, "VALID")


@pytest.mark.parametrize(
    ("mutate", "reason"),
    [
        (lambda p: p.update(cryptographically_verified=False), "SIGNATURE_NOT_VERIFIED"),
        (lambda p: p.update(trusted_root="self-signed"), "UNTRUSTED_ROOT"),
        (lambda p: p["identity"].update(workflow="candidate-controlled.yml"), "IDENTITY_MISMATCH:workflow"),
        (lambda p: p["identity"].update(repository="attacker/repo"), "IDENTITY_MISMATCH:repository"),
        (lambda p: p["subject"].update(commit="d" * 40), "COMMIT_MISMATCH"),
        (lambda p: p["subject"].update(guardian_tree="d" * 40), "TREE_MISMATCH"),
        (lambda p: p["subject"].update(sha256="not-a-digest"), "SUBJECT_DIGEST_INVALID"),
        (lambda p: p["run"].update(id=124), "RUN_ID_MISMATCH"),
        (lambda p: p["run"].update(attempt=2), "RUN_ATTEMPT_MISMATCH"),
        (lambda p: p["run"].update(event="push"), "UNTRUSTED_EVENT"),
        (lambda p: p["run"].update(conclusion="failure"), "RUN_NOT_SUCCESSFUL"),
        (lambda p: p["inspector"].update(verdict="FAIL"), "INSPECTOR_NOT_ACCEPTABLE"),
        (lambda p: p["inspector"].update(independence="INDEPENDENCE_NOT_ESTABLISHED"), "INSPECTOR_NOT_ACCEPTABLE"),
        (lambda p: p["inspector"].update(acceptance_gate="ACCEPTED"), "OWNER_REVIEW_NOT_ELIGIBLE"),
    ],
)
def test_mutated_or_untrusted_claims_are_denied(mutate, reason):
    payload = deepcopy(valid_payload())
    mutate(payload)
    assert check(payload) == (False, reason)


@pytest.mark.parametrize("payload", [None, [], "PASS", {}, {"cryptographically_verified": True}])
def test_malformed_verifier_output_is_denied(payload):
    assert check(payload)[0] is False


def test_boolean_run_ids_are_not_accepted_as_integers():
    payload = valid_payload()
    payload["run"]["id"] = True
    assert check(payload) == (False, "RUN_ID_MISMATCH")
