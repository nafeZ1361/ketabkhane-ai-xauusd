# INSPECTOR_TRUST_ARCHITECTURE — Stage 4 (read-only)

## As-built (candidate `409a5fcf…`)
- Harness files present in candidate tree: `.github/guardian-inspector/{f1,f2,f3,f4,phase7,phase12}_inspector.py`, `run_as_inspector.ps1`, `requirements-hashed.lock`; workflows `guardian-f*-independent-inspector.yml`, `guardian-phase12-independent-inspector.yml`, etc.
- Gate: `scripts/phase12_gate.py::inspector_pass()` (line 218-227) returns `False` unconditionally with docstring: candidate-controlled report cannot prove provenance; only separately verified GitHub artifact attestation via trusted runner may satisfy. `evaluate_phase12_gate` appends `INSPECTOR_PASS_MISSING` (line 272) → `BLOCKED` exit 2.
- Contract: `PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md` present in tree.

## Gap vs mission §8
1. Trusted verifier consuming signed GitHub attestation: NOT_IMPLEMENTED in candidate (by its own docstring).
2. Negative-test matrix (wrong repo/workflow/event/harness-SHA/candidate-SHA/tree-SHA, tampered report/package, replay, attempt mismatch, trust-root absence, candidate-write-to-harness, kill-during-finalize): test file `test_phase12_attestation_fail_closed.py` present in tree but NOT_EXECUTED here; full matrix NOT_VERIFIED.
3. Workflow identity from signed origin (not report fields): NOT_VERIFIED.
4. Before/after snapshots + detached-process closure: harness scripts present; execution NOT_RUN (Windows/ACL model = `GuardianInspector` token historically, unavailable on Linux sandbox).

## Gate 4
`BLOCKED` — fail-closed posture is CORRECT and must be preserved. `inspector_pass()` stays `False`; `INSPECTOR_PASS_MISSING` stays. Inspector PASS (when achieved) = `ELIGIBLE_FOR_OWNER_REVIEW` only.
