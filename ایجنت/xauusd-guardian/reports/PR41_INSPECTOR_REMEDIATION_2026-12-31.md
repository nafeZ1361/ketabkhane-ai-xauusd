# PR #41 Trusted Inspector remediation follow-up

- Date: 2026-12-31
- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Inspector PR: #41 (`infra/guardian-f5-trusted-inspector-20261217`)
- Latest Inspector PR head: `d0ff352690f933df07fa78b85c5b81427cc7c9ca`
- Guardian candidate inspected locally: `461750fc02676a17cf24ae36f31adf20746d2621`
- Source SHA-256: `f7d070bebe9a5ea081e7521b9e887af603d762875e05a89e9da17218b16cc586`
- Disposition: **PARTIAL REMEDIATION / F5 FAIL REPRODUCED / INSPECTOR RUN NOT YET AVAILABLE**

## Changes made on PR #41 after explicit owner approval

1. Added `existing_clear_marker_invalidation_failure_fresh_store`. It persists a matching canonical CLEAR record and marker, injects failure before `Path.open("wb")` can truncate the existing marker, and also fails the canonical ACTIVE fallback. It asserts both current and newly constructed stores remain ACTIVE.
2. Added independent disk-state checking for this new case.
3. Bound the evidence manifest to candidate source and test SHA-256 values; the fresh publisher job compares them with the exact candidate checkout.
4. Made the publisher reject a human-readable PASS report unless it exactly matches the verified machine verdict.
5. Gated artifact upload on successful restricted-identity cleanup and refusal to publish while Inspector-identity processes remain.

Commits:
- `107e32005738885c86e518ae41e09b63cbe1882c` — add pre-truncate CLEAR-marker failure probe.
- `d0ff352690f933df07fa78b85c5b81427cc7c9ca` — bind evidence to exact candidate digests and gate publication on cleanup.

## Verification performed

### Local deterministic probe against exact Guardian candidate source

The ten-case probe worker was run against the exact `kill_switch.py` bytes retrieved from candidate `461750fc...`:

- PASS: missing state
- PASS: activate then restart
- PASS: recover then restart
- PASS: corrupt marker
- PASS: stale recovery generation
- PASS: marker creation fallback
- PASS: recovery persistence failure
- PASS: combined activation failure with marker missing
- PASS: concurrent process activation
- **FAIL (expected defect reproduction): `existing_clear_marker_invalidation_failure_fresh_store`**

The failing assertion was:

`fresh store trusted unchanged persisted CLEAR after failed activation`

This confirms the original F5 defect still exists in the Guardian candidate. The test is intentionally not weakened or converted to PASS.

### Inspector harness checks

- Python syntax compilation: PASS.
- Workflow YAML parse: PASS; jobs `inspect` and `attest` recognized.
- Evidence-bundle positive fixture: PASS.
- Evidence-bundle tampered candidate-source fixture: correctly rejected with `candidate source digest mismatch`.
- PR #41 root CI run `53006805746`: Python 3.10 and 3.12 jobs SUCCESS. Numeric pytest summaries were not retrieved, so no exact count is claimed.
- Copilot review request: submitted; no review result is claimed yet.

## Remaining limitations and blockers

1. The Inspector workflow is `workflow_dispatch` from protected `main`. PR #41 is still Draft/open/unmerged, and `main` was not changed. Therefore no run of this new workflow or signed attestation was performed.
2. A passing PR CI matrix does not test the custom Inspector workflow and is not an Inspector PASS.
3. The new regression correctly fails against Guardian `461750fc...`; F5 remains a D1 blocker. A genuine independent startup/authorization boundary or separate durable failure domain is still required. A second file in the same failed storage domain is not a fix.
4. This harness remains a restricted-user runner process design, not a disposable VM/network sandbox. No claim is made that all malicious candidate behavior is contained against the hosted runner. Network isolation and enforceable CPU/memory/process limits still require verification or implementation.
5. `scripts/phase12_gate.py::inspector_pass()` remains fail-closed. No signed evidence is currently consumed by the Guardian local gate.

## Guardian consumer-boundary inspection

The exact PR #48 candidate source was also inspected at the consumer boundary:

- `guardian.integration.run_integration` reads the supplied `KillSwitchStore` before the backtest and re-reads it after the backtest. This is useful defense against ordinary concurrent state changes, but it relies on the same store files and does not provide an independent failure domain.
- `scripts/worker_supervisor.py` supervises the restricted F4 no-execution worker and publishes authenticated heartbeat state. It does not gate entry to `run_integration` and is not an execution-authorization supervisor.
- `scripts/phase12_gate.py::inspector_pass` still returns `False` unconditionally. No trusted external attestation is consumed by the local Phase 12 gate.

**Architecture conclusion:** no existing independently enforced startup/consumer supervisor was identified in these inspected entry points. The F5 fix therefore cannot be represented as a same-directory marker or an in-process latch. A future design must make every protected consumer require a live, authenticated permit from an independently managed fail-stop supervisor, default to DENY after supervisor restart, and prove that direct invocation/bypass is impossible. This requires a separate design review and adversarial tests before implementation.

## Safety and authority

- `EXECUTION_AUTHORITY = NONE` remains unchanged.
- No MT5 connection, broker login, account financial read, order construction/submission, DEMO or LIVE operation occurred.
- No merge, close, or change to `main` was performed.
- This follow-up grants no A-04, numeric risk-policy approval, DEMO permission, or LIVE capability.

## Decision

**D1 remains BLOCKED.** PR #41 has meaningful Inspector hardening and regression coverage, but its exact workflow has not run from `main`, its signed evidence is not consumed by the local gate, and the current Guardian source fails the new pre-truncate persistence scenario. Do not mark F5, Phase 12, or project delivery complete.
