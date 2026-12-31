# Phase 11 — Initial DEMO Readiness Gap Register

Status: **ACCEPTED — D-056 (2026-12-02)**; independent Inspector PASS and CI/evidence PASS on final PR snapshot. DEMO execution remains disabled.
Assessment base: Phase 10 accepted head `83509a0a01e38f054b2942b6fa666b68a0505f38`.
Runtime/test source snapshot inspected and tested: `c3e0835ef814e941fc75acae622bdc1bc94315bd`.
Documentation evidence update commit: `5fe89a6fd7b591dc41fe537949d1b1d77a4b1363` (documentation-only; the CI runs below predate this documentation commit).
Authority: D-029; controlling acceptance criteria remain unchanged in `PHASE11_PLAN.md`.

## Safety boundary for this work

- DEMO activation remains disabled.
- No MT5/broker connection, account financial-field read, order-request construction, order submission, position operation, or LIVE-mode action is performed.
- No approval record is edited. A-04 remains NOT GRANTED; A-05 remains NOT GRANTED.
- Final disposition: Phase 11 engineering readiness is accepted under D-056. This does not authorize DEMO execution, A-04/A-05, LIVE operation, or Phase 12; those remain separately gated.

## Initial findings from the pinned source snapshot

| Area | Source evidence | Current finding | Phase 11 disposition |
|---|---|---|---|
| Authorization policy | `src/guardian/firewall/policy.py` | Policy is explicitly scoped to Phase 5 and permits only empty `POLICY_STATUS`; execution, order and account-financial operations are denied. | Safe for engineering readiness; does not establish a Phase 12 execution path. |
| Execution boundary | `src/guardian/firewall/worker.py` and `src/guardian/firewall/policy.py` | Restricted worker has no execution capability and returns an explicit denial for non-shutdown commands. | Must remain disabled during Phase 11. Phase 12 policy conflict is a separately registered prerequisite. |
| Kill switch | `src/guardian/firewall/kill_switch.py` | Persistent state parser fails closed to ACTIVE on invalid/missing state; recovery uses an expected generation. | Existing unit tests cover positive, negative, corruption, stale-generation and persistence-failure cases. Phase 11 still requires an explicit recovery/rollback procedure and evidence bundle. No live state transition is authorized. |
| Risk boundary | `src/guardian/firewall/risk.py` | Arithmetic revalidation requires explicit equity and stop inputs; its docstring states input provenance is not established by this module. | A-04 remains absent. Phase 11 must use synthetic fixtures only and must not source account financial fields. |
| Monitoring | `src/guardian/monitoring.py`, `MONITORING_OPERATIONS.md` | Monitoring is designed as read-only; it opens SQLite in read-only/query-only mode and treats missing/invalid telemetry as blocking/degraded. | Existing tests cover redaction, audit integrity, monitoring failure and read-only behaviour; Phase 11 must retain exact run evidence and prove recovery/rollback separately. |
| Phase 2 clock ticket | `reports/AUDIT-PHASE2-RECHECK.md`; D-025 | `PHASE2-CLOCK-RECHECK-1`: prior failure in `reports/AUDIT-PHASE2-RECHECK.md` is superseded by the later 2026-11-20 read-only recheck. Evidence `evidence/phase2-clock-recheck-20261120T133632Z.txt` records exit 0, model offset 7200 s, measured offset 7200 s, MAD 0 over 10 samples, and fresh ticks. The prior blocked result must remain historical; the clock ticket is evidenced PASS for that run. Revalidate only if a later phase requires a fresh market-time observation. | Closed for the 2026-11-20 recheck only; the earlier failed audit remains historical. Recheck if a later phase requires fresh market-time evidence. |
| Phase 1 status | `PROJECT_STATE.md`; D-055 | Phase 1 ACCEPTED by explicit owner decision on 2026-12-02, based on the independent F7/F8 report (7/7 checks, 93 tests, no MUST-FIX). W1-W3 remain accepted, disclosed residual risks. | Owner-signoff gate resolved; residuals are not claimed fixed. |
| Phase 12 prerequisites | `PHASE12_DEMO_EXECUTION_PLAN.md`; D-030/A-09 | Phase 12 is blocked on Phase 11 independent PASS and separate account-data/risk gates; A-04 is not granted. | Phase 11 acceptance must not be interpreted as permission to execute Phase 12. |

## Open gates before a Phase 11 PASS can be considered

1. **RESOLVED by D-055:** the owner explicitly accepted Phase 1 based on the independent F7/F8 report, retaining W1-W3 as non-blocking residual risks. The decision records the actual authorization source and does not claim a GitHub review or cryptographic signature.
2. Phase 2 clock recheck is dispositioned PASS for the 2026-11-20 run using fresh ticks; preserve the earlier failed audit as historical evidence and do not conflate the two runs.
3. Existing synthetic kill-switch fixtures cover missing/corrupt state fail-closed, activation persistence, explicit recovery across restart, stale-generation rejection, no auto-clear, persistence failure, and non-canonical record rejection (`tests/unit/test_firewall_kill_switch.py`). The implementation uses temporary-file + atomic replace + read-back verification. A fixture-only operator procedure is now documented in `PHASE11_RECOVERY_RUNBOOK.md`; no production state is touched. Additional controls still need their own evidence. Configuration and schema/version fail-closed paths are covered by 21 existing tests in `tests/unit/test_config.py` and are now included in the Phase 11 focused fixture workflow and Inspector.
4. Prove rollback/recovery procedures using disposable fixtures only; no production database or broker state mutation.
5. Freeze a readiness manifest with exact revision, environment fingerprint, commands, exit codes and hashes. CI runs `46912641767` / `46912641598` passed on candidate `9d4938095f62038f9516f05e0b22bdd9e9959119`. Later CI runs `46913175050` / `46913174074` passed on candidate branch head `dab3b92e230df6183e62ea72e41c8dba8174d5a0`: Python 3.10 and 3.12 each 120/120 with 95.77% coverage; Windows Python 3.11 test step and compileall succeeded. The later documentation-only commits advanced the PR head beyond the tested candidate; CI evidence applies only to the exact candidate SHA stated above. A fresh ordinary CI and focused fixture run has now completed on PR head `8ce2235ba80a897435735cf3adb905393ac100d5` and its synthetic merge candidate `8f319ce9d916d3c7159e4884b7d294fc77a892c6` (details below). These are CI results, not an independent Inspector verdict.
6. Obtain an independent read-only Inspector PASS on the exact frozen Phase 11 snapshot.
7. Publish a completion report that distinguishes Phase 11 engineering readiness from the separately gated Phase 12 DEMO test.

## Existing targeted test inventory

The Phase 10 accepted source already contains 110 targeted test functions across these areas:

| Control area | Test file | Existing test functions |
|---|---|---:|
| Kill switch | `tests/unit/test_firewall_kill_switch.py` | 8 |
| Authorization policy | `tests/unit/test_firewall_policy.py` | 10 |
| Risk boundary arithmetic | `tests/unit/test_firewall_risk.py` | 13 |
| Audit integrity/redaction | `tests/unit/test_audit_trail.py` | 9 |
| Monitoring and read-only behaviour | `tests/unit/test_monitoring.py` | 38 |
| Logging redaction | `tests/unit/test_logging_redaction.py` | 11 |
| Configuration/schema/version | `tests/unit/test_config.py` | 21 |

These counts are source inventory, not 110 newly added Phase 11 tests. The functions were enumerated from the runtime/test source snapshot `c3e0835ef814e941fc75acae622bdc1bc94315bd`. The following CI runs provide execution evidence for that exact runtime/test source snapshot; they do not include or validate the later documentation-only commit `5fe89a6fd7b591dc41fe537949d1b1d77a4b1363`:

| Workflow | Run | Result | Evidence |
|---|---:|---|---|
| CI — Test & Evidence Gate, Python 3.10 | 46911133615 | PASS; 120 passed; 0 failed; 95.77% reported coverage | [Run](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46911133615) |
| CI — Test & Evidence Gate, Python 3.12 | 46911133615 | PASS; 120 passed; 0 failed; 95.77% reported coverage | [Run](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46911133615) |
| Guardian CI, Python 3.11 | 46911133587 | PASS; full suite completed (647 test progress markers); compileall completed successfully | [Run](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46911133587) |

The two CI workflows passed on the stated runtime/test source snapshot. No new CI run has yet been observed for the later documentation-only commit. These runs are ordinary CI evidence, not the independent Phase 11 Inspector verdict. The Guardian CI environment installed the locked `MetaTrader5==5.0.6231` package; no evidence here indicates that a broker/terminal connection or account operation was performed. Do not describe the dependency as absent.

## Explicit non-findings / limitations

- CI success proves the configured test and compile steps passed; it does not prove runtime/environment readiness or DEMO readiness.
- No broker profile, terminal, account, symbol or live market state was probed.
- The Phase 12 order-construction/submission boundary conflict identified in its plan remains unresolved and out of scope for enabling any Phase 11 execution.
- A Phase 11-specific independent Inspector run on a frozen exact snapshot has not yet been performed. Existing CI success cannot substitute for that gate.
- No changes were made to runtime code, tests, dependencies, schemas, migrations, approvals or trading capabilities in this assessment commit.

## Current verdict

`TECHNICAL_READINESS_PASS_WITH_OPEN_OWNER_GATE — PHASE 11 ACCEPTANCE BLOCKED`. The independent Inspector reports technical PASS on the exact PR merge candidate, with one finding: `PHASE1-PROVISIONAL`. Phase 1 human/owner sign-off is still outstanding; no automated actor may close it. DEMO remains disabled.

Phase 11 work may continue only as offline, synthetic, read-only readiness engineering. DEMO remains disabled; no order may be constructed or sent. This register does not waive any frozen criterion or authorize Phase 12.


## Dedicated Phase 11 fixture-evidence workflow

A dedicated GitHub Actions workflow was added at `.github/workflows/guardian-phase11-readiness-evidence.yml`. It runs only on the Phase 11 branch/PR path and performs:
- Python 3.11.8 environment identification.
- Hash-locked dependency installation and `pip check`.
- Execution of the six existing control test files (kill switch, authorization, risk, audit, monitoring, redaction).
- Guardian source compileall.
- Before/after SHA-256 manifest comparison over `src/`, `scripts/`, and `tests/`, excluding generated Python caches.
- Machine-readable JSON and SHA-256 sidecar artifact upload.

This workflow is an evidence-producing test runner, not an independent Inspector and not a DEMO readiness verdict. Its first execution(s) are in progress/cancelled as the workflow was corrected; only a completed successful run on the final frozen SHA may be cited as accepted fixture evidence.


## Independent Phase 11 Inspector harness and workflow

A separate pinned harness was prepared on branch `trusted/phase11-inspector-harness-20261202`:
- Harness commit: `f65ccd65faf9e976e5e878bcd94bb82d474713ff`.
- It reuses the already pinned Phase 10 read-only primitives for source manifests, read-only ACL probes, static safety checks, focused/full tests and mutation probes, then adds Phase 11-specific document/safety gates.
- The Phase 11 workflow checks out that exact harness SHA separately, freezes the PR target SHA/tree, limits the changed-path set to Phase 11 docs/workflows, creates a distinct non-admin Inspector identity, assigns read-only ACLs to the frozen source, and preserves the Phase 1 human-signoff blocker.
- The expected technical result is a technical readiness verdict distinct from acceptance. If technical checks pass, the Phase 1 owner gate must still remain BLOCKED; the workflow is not permitted to turn it into acceptance.

Workflow file: `.github/workflows/guardian-phase11-independent-inspector.yml`. The first pinned run on candidate `a205c213d1dc98577ffe5304c9d05ed6bc5b1538` correctly enforced read-only identity and completed 286 focused tests, 647 full tests, 157 Phase 11 control tests, compileall and 4/4 mutations. It reported BLOCKED because its status parser falsely matched the phrase 'Phase 10 accepted' on the Phase 11 status line. The regex was corrected in pinned harness `f65ccd65faf9e976e5e878bcd94bb82d474713ff`. The corrected Inspector has now passed technical readiness on the exact PR synthetic merge candidate; only the Phase 1 owner gate remains.


## Latest PR candidate evidence (pre-final documentation refresh)

- PR head SHA: `8ce2235ba80a897435735cf3adb905393ac100d5`.
- Synthetic merge candidate inspected by Actions: `8f319ce9d916d3c7159e4884b7d294fc77a892c6`.
- CI — Test & Evidence Gate run `46916645897`: Python 3.10 and 3.12 each 120 passed, 0 failed, 0 errors; coverage 95.77%.
- Guardian CI run `46916645596`: Windows Python 3.11 tests and compileall succeeded.
- Dedicated Phase 11 fixture run `46916645771`: 157 passed; focused exit 0; hash-locked dependency install and pip check exit 0; compileall exit 0; source_unchanged=true. Evidence artifact `15624449052`, ZIP SHA-256 `64d9df8f0cff9e8d16bbeee4c11b780fc10d3b4e7db5136110f449fbf83d9c3e`; JSON SHA-256 `95d2f0835638fc1ad30dd6769230d0942392d63884b62289e8f6f0f23f77bd81`; source manifest SHA-256 `81e81657c034c0a6054dd5a9d992f0950f1145f29c7558fb6735a21e606de4ec`.
- These runs are on the exact candidate above, not on subsequent documentation-only commits. A final run is required after the last docs/pin update.


## Final Phase 11 technical inspection evidence

**Exact PR snapshot**
- PR #25 head: `02f568521f46038d3a23b8d8a08587ac1d9b4cc5`.
- Base: `83509a0a01e38f054b2942b6fa666b68a0505f38`.
- Frozen synthetic merge candidate: `903b955b432a0eb34d9f0276d3287134352ac968`.
- Pinned Inspector harness: `f65ccd65faf9e976e5e878bcd94bb82d474713ff`.
- Independent PR Inspector run: [46917410073](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46917410073), completed successfully.
- Verdict: `TECHNICAL_READINESS_PASS_WITH_OPEN_OWNER_GATE`; `technical_readiness=PASS`; `acceptance_gate=BLOCKED`.
- Sole finding: `PHASE1-PROVISIONAL` — legitimate human/owner sign-off is still outstanding.

**Inspector results**
- Focused tests: 286/286.
- Full Guardian suite: 647/647.
- Phase 11 control fixtures: 157/157.
- Mutation probes: 4/4 detected.
- Read-only probe: 30/30 directories and 295/295 files denied writes.
- Source manifest: 276 files; SHA-256 `60f2ec9ce1414c1df4d180c0ee38bca6cffbbe48c2512d04afb2d61ec4c332b5`; unchanged before/after.
- Compileall exit 0.
- Inspector identity distinct from runner; source remained read-only.

**Machine evidence**
- Artifact ID: `15627010175`.
- Artifact ZIP SHA-256: `4304348b2af2c73c3c67dcc91d1af4d34c7cf1ed111b011f6f216ed0004d3c38`.
- Inspector JSON SHA-256: `eb93708b8fee9210ac684396ddbe3eadbae365c7f22809c48eb63ca1e93c63d3`.
- Inspector report SHA-256: `670942c40f60f370e26c908900b3b26b6602d9e2652ec254a5630c4c3532b3ef`.

**Supporting CI and focused evidence on the same PR head**
- CI — Test & Evidence Gate run `46917410013`: Python 3.10 and 3.12 each 120/120; 95.77% coverage.
- Guardian CI run `46917410136`: passed; Windows Python 3.11 and compileall.
- Dedicated Phase 11 focused fixture run `46917390430`: 157 passed; Python 3.11.8; hash-locked install/pip check and compileall exit 0; source unchanged. Artifact `15626336076`, ZIP SHA-256 `364be306adc07f2e6a66b6f4aa96637d98e2d2fbdd9562badcff5b69763b51fd`.

No broker, terminal, account, financial fields, order construction, order submission, position operations, DEMO activation or LIVE operation were performed. Technical readiness PASS is not Phase 11 acceptance or Phase 12 authorization.


## Owner decision update — D-055 (2026-12-02)

Phase 1 is now **ACCEPTED** by explicit owner confirmation, based on `reports/AUDIT-PHASE1-F7F8.md`. The report records 7/7 checks PASS, 93 tests passed, and no MUST-FIX findings. Its three WORTH CONSIDERING items remain retained as accepted residual risks:
- W1: no direct automated test of `scripts/preflight.py` entry-point wiring.
- W2: `expected_company` remains optional in the service constructor signature, although the current config path rejects blanks.
- W3: the wiring tests cover config-to-service construction, not the preflight entry point.

The separate schema-version observation in the audit remains disclosed and unchanged. D-055 resolves the sole Phase 1 owner-signoff gate; it does not itself constitute Phase 11 acceptance. The Phase 11 technical evidence previously passed on its frozen candidate, but fresh CI and independent read-only Inspector verification must run against the exact post-D-055 PR snapshot before the Phase 11 acceptance verdict is updated.

Safety boundary unchanged: DEMO remains disabled; no MT5/broker, account financial-field, order, position, or LIVE operation is authorized or performed by this decision.

## Explicit technical status and evidence qualification

The prior exact-snapshot **TECHNICAL READINESS PASS** and **independent read-only Inspector PASS** are historical evidence for the frozen Phase 11 candidate identified in the evidence section above. D-055 records the owner decision for Phase 1; D-056 records Phase 11 engineering acceptance. The later Phase 11 recheck against the Phase 12 PR merge candidate is separately reported as `READINESS_BLOCKED` because required document statements were absent at that snapshot. This clarification does not erase the historical PASS, does not claim the later recheck passed, and does not authorize DEMO execution.
