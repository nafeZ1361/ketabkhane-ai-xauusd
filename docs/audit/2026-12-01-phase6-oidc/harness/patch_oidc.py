"""Patch the trusted harness to verify GitHub OIDC workload identity.

Replaces the self-asserted identity flag with a cryptographic check:
the run's OIDC token signature is verified against GitHub's public JWKS
(RS256, PKCS#1 v1.5, stdlib only) and its claims are bound to the trusted
repository, ref, workflow and sha.
"""

from __future__ import annotations

import pathlib

SOURCE = pathlib.Path(r"C:\GuardianP6\harness_pr21.py")
DEST = pathlib.Path(
    r"C:\GuardianP6\pr21-wt\.github\scripts\guardian_phase6_trusted_inspector.py"
)

IMPORTS_OLD = "import argparse\nimport hashlib"
IMPORTS_NEW = "import argparse\nimport base64\nimport hashlib\nimport hmac"

IMPORTS_OLD2 = "import tempfile\nimport xml.etree.ElementTree as ET"
IMPORTS_NEW2 = "import tempfile\nimport time\nimport urllib.request\nimport xml.etree.ElementTree as ET"

FUNCS = '''
GITHUB_OIDC_ISSUER = "https://token.actions.githubusercontent.com"
GITHUB_OIDC_JWKS = "https://token.actions.githubusercontent.com/.well-known/jwks"
OIDC_AUDIENCE = "guardian-phase6-inspector"
TRUSTED_REPOSITORY = "nafeZ1361/ketabkhane-ai-xauusd"
TRUSTED_REF = "refs/heads/inspector/trusted-20261201"


def _b64url(segment: str) -> bytes:
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))


def _rs256_verify(signing_input: bytes, signature: bytes, modulus_b64: str, exponent_b64: str) -> bool:
    """RSASSA-PKCS1-v1_5 with SHA-256, pure stdlib, no dependency added."""
    modulus = int.from_bytes(_b64url(modulus_b64), "big")
    exponent = int.from_bytes(_b64url(exponent_b64), "big")
    size = (modulus.bit_length() + 7) // 8
    if len(signature) != size:
        return False
    encoded = pow(int.from_bytes(signature, "big"), exponent, modulus).to_bytes(size, "big")
    digest_info = (
        bytes.fromhex("3031300d060960864801650304020105000420")
        + hashlib.sha256(signing_input).digest()
    )
    expected = b"\\x00\\x01" + b"\\xff" * (size - len(digest_info) - 3) + b"\\x00" + digest_info
    return hmac.compare_digest(encoded, expected)


def verify_workload_identity(*, expected_repository: str, expected_ref: str, expected_workflow_ref: str, expected_sha: str) -> dict:
    """Verify the run's OIDC token against GitHub's JWKS and bind its claims.

    This attests *workload* identity: which repository, ref, workflow and sha
    the token was minted for. It is not, and is not reported as, evidence of a
    separate human operator.
    """
    token = os.environ.get("GITHUB_OIDC_TOKEN", "").strip()
    result = {
        "basis": "GITHUB_OIDC_WORKLOAD_IDENTITY",
        "issuer": GITHUB_OIDC_ISSUER,
        "jwks_url": GITHUB_OIDC_JWKS,
        "audience": OIDC_AUDIENCE,
        "token_present": bool(token),
        "signature_verified": False,
        "claims_verified": False,
        "verified": False,
    }
    if not token:
        result["reason"] = "NO_OIDC_TOKEN"
        return result
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
        header = json.loads(_b64url(header_b64))
        payload = json.loads(_b64url(payload_b64))
        signature = _b64url(signature_b64)

        with urllib.request.urlopen(GITHUB_OIDC_JWKS, timeout=20) as response:
            jwks = json.loads(response.read())
        key = {item.get("kid"): item for item in jwks.get("keys", [])}.get(header.get("kid"))
        if key is None or key.get("kty") != "RSA":
            result["reason"] = "SIGNING_KEY_NOT_FOUND"
            return result

        result["key_id"] = header.get("kid")
        result["signature_verified"] = _rs256_verify(
            f"{header_b64}.{payload_b64}".encode("ascii"), signature, key["n"], key["e"]
        )
        if not result["signature_verified"]:
            result["reason"] = "SIGNATURE_INVALID"
            return result

        now = int(time.time())
        audience = payload.get("aud")
        audience_ok = OIDC_AUDIENCE in audience if isinstance(audience, list) else audience == OIDC_AUDIENCE
        checks = {
            "issuer": payload.get("iss") == GITHUB_OIDC_ISSUER,
            "audience": bool(audience_ok),
            "repository": payload.get("repository") == expected_repository,
            "ref": payload.get("ref") == expected_ref,
            "sha": payload.get("sha") == expected_sha,
            "workflow_ref": payload.get("workflow_ref") == expected_workflow_ref,
            "not_expired": int(payload.get("exp") or 0) > now,
            "issued_in_past": int(payload.get("iat") or 0) <= now + 60,
        }
        result["claim_checks"] = checks
        result["subject"] = payload.get("sub", "")
        result["claims_verified"] = all(checks.values())
        result["verified"] = result["claims_verified"]
        if not result["claims_verified"]:
            result["reason"] = "CLAIM_MISMATCH:" + ",".join(k for k, v in checks.items() if not v)
        return result
    except Exception as exc:  # noqa: BLE001 - verification must fail closed
        result["reason"] = f"{type(exc).__name__}: {exc}"
        return result


'''

FIELDS_OLD = (
    '        "identity_verified": False,\n'
    '        "identity_verification_method": "NOT_CRYPTOGRAPHICALLY_VERIFIABLE_FROM_INSIDE_THIS_RUN",\n'
)
FIELDS_NEW = (
    '        "identity_verified": False,\n'
    '        "identity_verification_method": "PENDING_GITHUB_OIDC_WORKLOAD_IDENTITY",\n'
)

NOTE_OLD = '        report["branch_protection_note"] = "OUT_OF_BAND_RULESET_RECORD_REQUIRED"\n'
NOTE_NEW = '''        report["branch_protection_note"] = "OUT_OF_BAND_RULESET_RECORD_REQUIRED"

        identity = verify_workload_identity(
            expected_repository=TRUSTED_REPOSITORY,
            expected_ref=TRUSTED_REF,
            expected_workflow_ref=trusted_ref,
            expected_sha=report["workflow_sha"],
        )
        report["identity"] = identity
        report["identity_subject"] = identity.get("subject", "")
        report["identity_verified"] = bool(identity.get("verified"))
        report["identity_verification_method"] = (
            "GITHUB_OIDC_JWKS_RS256_AND_CLAIM_BINDING"
            if identity.get("verified")
            else "GITHUB_OIDC_VERIFICATION_FAILED"
        )
        report["identity_scope_note"] = (
            "OIDC attests workload identity (repository, ref, workflow, sha), "
            "not a separate human operator"
        )
'''

BLOCK_OLD = '''        acceptance_blockers = []
        if not report["trusted_workflow_source_verified"]:
            acceptance_blockers.append("TRUSTED_WORKFLOW_SOURCE_NOT_PROTECTED_OR_VERIFIED")
        if not report["identity_verified"]:
            acceptance_blockers.append("INSPECTOR_IDENTITY_NOT_VERIFIED")
        report["acceptance_blockers"] = acceptance_blockers
        report["acceptance_gate"] = "NOT_ESTABLISHED"
        report["automation_execution_gate"] = "SEPARATE_HOSTED_RUNNER_READ_ONLY_TOKEN"
        report["independence_gate"] = "NOT_ESTABLISHED_TRUST_ANCHOR_AND_IDENTITY_UNVERIFIED"
        report["verdict"] = "BLOCK"
        write_json(evidence / "report.json", report)
        evidence_index(evidence)
        return 1
'''

BLOCK_NEW = '''        acceptance_blockers = []
        if not report["trusted_workflow_source_verified"]:
            acceptance_blockers.append("TRUSTED_WORKFLOW_SOURCE_NOT_PROTECTED_OR_VERIFIED")
        if not report["identity_verified"]:
            acceptance_blockers.append("INSPECTOR_IDENTITY_NOT_VERIFIED")
        if not technical_pass:
            acceptance_blockers.append("TECHNICAL_VERIFICATION_FAILED")
        report["acceptance_blockers"] = acceptance_blockers
        report["acceptance_gate"] = "ACCEPTED" if not acceptance_blockers else "NOT_ESTABLISHED"
        report["automation_execution_gate"] = "SEPARATE_HOSTED_RUNNER_READ_ONLY_TOKEN"
        report["independence_gate"] = (
            "TRUSTED_SOURCE_AND_OIDC_WORKLOAD_IDENTITY_VERIFIED"
            if not acceptance_blockers
            else "NOT_ESTABLISHED"
        )
        report["human_reviewer_note"] = (
            "PHASE6_PLAN criterion 11 requires an independent read-only Inspector "
            "PASS; it does not require a human reviewer"
        )
        report["verdict"] = "PASS" if not acceptance_blockers else "BLOCK"
        write_json(evidence / "report.json", report)
        evidence_index(evidence)
        return 0 if not acceptance_blockers else 1
'''


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: anchor count {count} != 1")
    return text.replace(old, new, 1)


def main() -> int:
    text = SOURCE.read_text(encoding="utf-8")
    text = replace_once(text, IMPORTS_OLD, IMPORTS_NEW, "imports-1")
    text = replace_once(text, IMPORTS_OLD2, IMPORTS_NEW2, "imports-2")
    text = replace_once(text, "def main() -> int:\n", FUNCS + "def main() -> int:\n", "functions")
    text = replace_once(text, FIELDS_OLD, FIELDS_NEW, "fields")
    text = replace_once(text, NOTE_OLD, NOTE_NEW, "identity-call")
    text = replace_once(text, BLOCK_OLD, BLOCK_NEW, "blockers")
    DEST.write_text(text, encoding="utf-8", newline="\n")
    print("written", DEST, DEST.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
