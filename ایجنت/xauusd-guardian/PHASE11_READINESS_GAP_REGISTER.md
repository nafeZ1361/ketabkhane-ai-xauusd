# Phase 11 — Initial DEMO Readiness Gap Register

Status: IN PROGRESS — READINESS ASSESSMENT ONLY; NOT DEMO-READY.
Assessment base: Phase 10 accepted head `83509a0a01e38f054b2942b6fa666b68a0505f38`.
Authority: D-029; controlling acceptance criteria remain unchanged in `PHASE11_PLAN.md`.

## Safety boundary for this work

- DEMO activation remains disabled.
- No MT5/broker connection, account financial-field read, order-request construction, order submission, position operation, or LIVE-mode action is performed.
- No approval record is edited. A-04 remains NOT GRANTED; A-05 remains NOT GRANTED.
- This document is a source-review inventory, not an Inspector verdict or acceptance record.

## Initial findings from the pinned source snapshot

| Area | Source evidence | Current finding | Phase 11 disposition |
|---|---|---|---|
| Authorization policy | `src/guardian/firewall/policy.py` | Policy is explicitly scoped to Phase 5 and permits only empty `POLICY_STATUS`; execution, order and account-financial operations are denied. | Safe for engineering readiness; does not establish a Phase 12 execution path. |
| Execution boundary | `src/guardian/firewall/worker.py` and `src/guardian/firewall/policy.py` | Restricted worker has no execution capability and returns an explicit denial for non-shutdown commands. | Must remain disabled during Phase 11. Phase 12 policy conflict is a separately registered prerequisite. |
| Kill switch | `src/guardian/firewall/kill_switch.py` | Persistent state parser fails closed to ACTIVE on invalid/missing state; recovery uses an expected generation. | Requires fixture-based positive, negative, corruption, stale-generation and persistence-failure verification in this phase. No live state transition is authorized. |
| Risk boundary | `src/guardian/firewall/risk.py` | Arithmetic revalidation requires explicit equity and stop inputs; its docstring states input provenance is not established by this module. | A-04 remains absent. Phase 11 must use synthetic fixtures only and must not source account financial fields. |
| Monitoring | `src/guardian/monitoring.py`, `MONITORING_OPERATIONS.md` | Monitoring is designed as read-only; it opens SQLite in read-only/query-only mode and treats missing/invalid telemetry as blocking/degraded. | Requires fixture proof for redaction, audit integrity, monitoring failure and read-only behaviour. |
| Phase 2 clock ticket | `reports/AUDIT-PHASE2-RECHECK.md`; D-025 | `PHASE2-CLOCK-RECHECK-1` remains OPEN; prior attempt was BLOCKED because the market was closed and fresh ticks were unavailable. | Explicitly carried as an open item; no PASS may be claimed from the prior attempt. |
| Phase 1 status | `PROJECT_STATE.md`; D-054 | Phase 1 remains PASS (provisional), pending human sign-off; Phase 9 advisory remains open. | Acceptance criterion 1 is not yet demonstrated as fully satisfied. No automated agent may manufacture human sign-off. |
| Phase 12 prerequisites | `PHASE12_DEMO_EXECUTION_PLAN.md`; D-030/A-09 | Phase 12 is blocked on Phase 11 independent PASS and separate account-data/risk gates; A-04 is not granted. | Phase 11 acceptance must not be interpreted as permission to execute Phase 12. |

## Open gates before a Phase 11 PASS can be considered

1. Resolve the Phase 1 provisional status through the legitimate owner/human sign-off path, or record a formally approved disposition that does not misrepresent it as accepted.
2. Keep `PHASE2-CLOCK-RECHECK-1` visible and explicitly dispositioned; do not infer clock verification from historical bars or a closed-market run.
3. Build and run synthetic fixture tests for kill-switch corruption/fail-closed behaviour, stale recovery generation, authorization denials, risk boundary limits, redaction, audit tampering and monitoring failures.
4. Prove rollback/recovery procedures using disposable fixtures only; no production database or broker state mutation.
5. Freeze a readiness manifest with exact revision, environment fingerprint, commands, exit codes and hashes.
6. Obtain an independent read-only Inspector PASS on the exact frozen Phase 11 snapshot.
7. Publish a completion report that distinguishes Phase 11 engineering readiness from the separately gated Phase 12 DEMO test.

## Existing targeted test inventory (source inspection only)

The pinned Phase 10 source snapshot already contains these targeted tests:

| Control area | Test file | Existing test functions |
|---|---|---:|
| Kill switch | `tests/unit/test_firewall_kill_switch.py` | 8 |
| Authorization policy | `tests/unit/test_firewall_policy.py` | 10 |
| Risk boundary arithmetic | `tests/unit/test_firewall_risk.py` | 13 |
| Audit integrity/redaction | `tests/unit/test_audit_trail.py` | 9 |
| Monitoring and read-only behaviour | `tests/unit/test_monitoring.py` | 38 |
| Logging redaction | `tests/unit/test_logging_redaction.py` | 11 |

This inventory was derived by enumerating test function names from the exact Phase 11 branch head `0707c926a247517dc3f852254e29dabba101d7bb`. It is not a test execution result. The Phase 11 work must still run the relevant focused and full suites, add any missing recovery/rollback fixture cases, and preserve the exact run evidence and hashes.

## Explicit non-findings / limitations

- This initial source review does not prove that the corresponding test cases pass; test coverage and execution evidence remain to be collected.
- No runtime/environment readiness is asserted. No broker profile, terminal, account, symbol or live market state was probed.
- The Phase 12 order-construction/submission boundary conflict identified in its plan remains unresolved and out of scope for enabling any Phase 11 execution.
- No changes were made to runtime code, tests, dependencies, schemas, migrations, approvals or trading capabilities in this assessment commit.

## Current verdict

`BLOCKED — READINESS ASSESSMENT ONLY`.

Phase 11 work may continue only as offline, synthetic, read-only readiness engineering. DEMO remains disabled; no order may be constructed or sent. This register does not waive any frozen criterion or authorize Phase 12.
