"""Fail-closed contract for trusted Phase 12 inspector attestations.

This module validates the *claims* extracted by a separately trusted verifier.
It does not verify signatures itself and must never be treated as a cryptographic
verifier. The caller must supply verifier output from an authenticated,
pinned GitHub attestation verification step.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

_SHA = re.compile(r"^[0-9a-f]{40}$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_POSITIVE_INT = lambda value: isinstance(value, int) and not isinstance(value, bool) and value > 0

REQUIRED_IDENTITY = {
    "repository": "nafeZ1361/ketabkhane-ai-xauusd",
    "workflow": ".github/workflows/guardian-phase12-independent-inspector.yml",
    "predicate_type": "https://slsa.dev/provenance/v1",
}


def validate_verified_attestation(
    payload: object,
    *,
    expected_commit: str,
    expected_tree: str,
    expected_run_id: int,
    expected_run_attempt: int,
) -> tuple[bool, str]:
    """Validate verifier-normalized claims. Any missing/extra ambiguity denies.

    Cryptographic verification MUST happen before this function is called.
    """
    if not isinstance(payload, Mapping):
        return False, "MALFORMED_VERIFIER_OUTPUT"
    if payload.get("cryptographically_verified") is not True:
        return False, "SIGNATURE_NOT_VERIFIED"
    if payload.get("trusted_root") != "github":
        return False, "UNTRUSTED_ROOT"

    identity = payload.get("identity")
    if not isinstance(identity, Mapping):
        return False, "IDENTITY_MISSING"
    for key, expected in REQUIRED_IDENTITY.items():
        if identity.get(key) != expected:
            return False, f"IDENTITY_MISMATCH:{key}"

    subject = payload.get("subject")
    if not isinstance(subject, Mapping):
        return False, "SUBJECT_MISSING"
    digest = subject.get("sha256")
    if not isinstance(digest, str) or not _HEX64.fullmatch(digest):
        return False, "SUBJECT_DIGEST_INVALID"
    if subject.get("commit") != expected_commit or not _SHA.fullmatch(expected_commit):
        return False, "COMMIT_MISMATCH"
    if subject.get("guardian_tree") != expected_tree or not _SHA.fullmatch(expected_tree):
        return False, "TREE_MISMATCH"

    run = payload.get("run")
    if not isinstance(run, Mapping):
        return False, "RUN_MISSING"
    if run.get("id") != expected_run_id or not _POSITIVE_INT(expected_run_id):
        return False, "RUN_ID_MISMATCH"
    if run.get("attempt") != expected_run_attempt or not _POSITIVE_INT(expected_run_attempt):
        return False, "RUN_ATTEMPT_MISMATCH"
    if run.get("event") not in {"workflow_dispatch", "pull_request"}:
        return False, "UNTRUSTED_EVENT"
    if run.get("conclusion") != "success":
        return False, "RUN_NOT_SUCCESSFUL"
    if run.get("head_repository") != REQUIRED_IDENTITY["repository"]:
        return False, "HEAD_REPOSITORY_MISMATCH"

    verdict = payload.get("inspector")
    if not isinstance(verdict, Mapping):
        return False, "INSPECTOR_RESULT_MISSING"
    if verdict.get("verdict") != "PASS" or verdict.get("independence") != "ESTABLISHED":
        return False, "INSPECTOR_NOT_ACCEPTABLE"
    if verdict.get("acceptance_gate") != "ELIGIBLE_FOR_OWNER_REVIEW":
        return False, "OWNER_REVIEW_NOT_ELIGIBLE"
    return True, "VALID"
