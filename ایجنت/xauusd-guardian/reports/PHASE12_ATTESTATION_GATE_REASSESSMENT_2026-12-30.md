# Phase 12 attestation gate reassessment

- Date: 2026-12-30
- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Base snapshot: `delivery/guardian-audit-20261229` at `973901e653ed38ff7ea4f11f47eddd97b25d6ddd`
- PR #41: OPEN / DRAFT, head `df4e1f29211d1adb57fa129ee9912319f62c3f4c`
- Disposition: **BLOCKED / NOT AN INDEPENDENT INSPECTOR PASS**

## Verified state

1. PR #41 contains two root-level files and is based on `main`; it has not been merged.
2. The revised workflow attempts a separate non-admin Windows identity and ACL restrictions. No exact-SHA Windows run was available in the evidence inspected, so the ACL and process-isolation claims remain NOT_VERIFIED.
3. The pinned PowerShell helper at commit `973901e653ed38ff7ea4f11f47eddd97b25d6ddd` matches its declared SHA-256 pin.
4. The F5 parent validates scratch state files and worker output after the restricted process exits, but those files were writable by the candidate identity. An adversarial forged-output test is still required before claiming that candidate-controlled output cannot influence the verdict.
5. The restricted identity is not network-isolated. The current workflow explicitly is not a VM or network sandbox.
6. The `verify-bundle` command validates ZIP membership, manifest digests, report fields, target SHA/tree, and run metadata. It does not invoke `gh attestation verify` and does not inspect the signed certificate. The attestation job signs the bundle after bundle validation; it does not subsequently verify the produced signature.
7. The report/manifest workflow fields are artifact contents. They cannot substitute for certificate-backed repository identity, signer workflow/ref, source digest, and run invocation URI.
8. `ایجنت/xauusd-guardian/scripts/phase12_gate.py::inspector_pass()` still returns `False`. This remains the correct fail-closed behavior until a real verifier and durable anti-replay mechanism exist.

## Required closure work

- Add a trusted verifier that runs `gh attestation verify` against the exact evidence-bundle bytes, pinning repository and signer workflow identity.
- Independently validate the signed certificate claims, subject digest, source ref/digest, and run invocation identity against the report's run ID/attempt.
- Validate the complete ZIP manifest/report after signature verification; reject duplicate, missing, unsafe, ambiguous, stale, or unrecognized evidence.
- Implement a durable runner-owned anti-replay control. If no trustworthy replay store is available, retain `INSPECTOR_PASS_MISSING`.
- Add adversarial tests for forged worker output/state, source mutation, path traversal, detached processes, and the declared network boundary.
- Run the revised workflow on Windows against the exact immutable candidate SHA and retain actual artifact and attestation-verification output.

## Decision and safety

PR #41 and Phase 12 remain BLOCKED. Do not enable `inspector_pass()` because an artifact was uploaded or an attestation was created. Owner authorization to continue engineering work does not grant A-04, risk approval, account-data access, DEMO/LIVE permission, or execution authority.

`OWNER_AUTHENTICITY_VERIFIER_CONFIGURED` remains false. `EXECUTION_AUTHORITY = NONE`. No `main` merge, MT5 connection, account read, order operation, or DEMO/LIVE execution occurred.
