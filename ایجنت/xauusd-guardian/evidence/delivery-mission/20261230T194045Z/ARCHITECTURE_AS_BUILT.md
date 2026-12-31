# ARCHITECTURE_AS_BUILT — Stage 2 (read-only inspection of candidate `409a5fcf…`)

Source basis: live tree of candidate (472 Guardian files) + direct read of `kill_switch.py` (357 lines) and `scripts/phase12_gate.py` (296 lines) at that SHA. No local execution.

| Module | Status | Entry / caller | Failure behaviour | Tests (candidate tree) | Evidence |
|---|---|---|---|---|---|
| Firewall contracts | IMPLEMENTED (static) | `src/guardian/contracts/firewall.py` (12,139 B) | fail-closed by design | `test_firewall_contracts.py` | blob list in FILE_PROVENANCE.json |
| Kill Switch (F5) | IMPLEMENTED (static) | `src/guardian/firewall/kill_switch.py` | ACTIVE on ambiguity (see F5 matrix) | `test_firewall_kill_switch.py` (12,353 B) | code read this stage |
| Policy | IMPLEMENTED (static) | `firewall/policy.py` | deny unknown | `test_firewall_policy.py` | blob list |
| Risk sizing (F3) | IMPLEMENTED (static) | `domain/risk/sizing.py` | conservative rounding (per plan) | `test_risk_sizing.py` | blob list |
| Worker/IPC (F4) | IMPLEMENTED (static) | `firewall/ipc.py`, `worker*.py`, `launcher.py`, `supervisor.py` | replay/auth checks per plan | `test_firewall_ipc.py`, `test_firewall_worker.py` | blob list |
| Execution boundary (F6) | DISABLED by design | `tests/unit/test_firewall_execution_disabled.py` | no execution path | present | `phase12_gate.py` never imports MT5 |
| Audit/redaction (F7) | IMPLEMENTED (per plan) | `PHASE5_F7_AUDIT_REDACTION_PLAN.md` | redaction-failure handling NOT_EXECUTED here | plan-referenced | NOT_VERIFIED |
| Persistence/migrations | IMPLEMENTED (static) | `migrations/0001..0005` + rollbacks | WAL/FULL per PROJECT_STATE (historical) | `test_migration_reversal.py` (39,352 B), `test_signal_migration.py` | historical runs only |
| Event ledger | IMPLEMENTED (static) | `scripts/phase12_event_ledger.py` (13,745 B) | hash-chain (per design doc) | `test_phase12_event_ledger.py` | NOT_VERIFIED at exact HEAD |
| Monitoring | PARTIAL (static) | `MONITORING_OPERATIONS.md` | read-only per Phase 7 | Phase 7 test files in tree | NOT_VERIFIED |
| Backtest/research | SEPARATE LINE | root `src/xauusd_research/` on main-line; candidate `validation/` | — | root suite: 120 tests, 2 errors (known) | prior audit evidence |
| Inspector/attestation | FAIL-CLOSED STUB | `scripts/phase12_gate.py::inspector_pass()` returns `False` (line 227) | `INSPECTOR_PASS_MISSING` blocker | `test_phase12_attestation_fail_closed.py` | code read this stage |
| ML / ML-012 | NOT_VERIFIED | `GUARDIAN_INTELLIGENCE_TARGET.md` | model cannot override Risk/Firewall (policy) | ML-012 runner files in tree | exact-HEAD run NOT_RUN |
| Packaging/CI | PRESENT | `.github/workflows/guardian-ci.yml`, 20+ guardian workflows in candidate tree | — | run `52825009021` success on candidate | PR_MATRIX |

## Engineering checks (static only)
- Type/validation: dataclasses + strict enums in firewall/phase12_gate (observed).
- Atomic write: `tempfile.mkstemp` + `os.fsync` + `os.replace` + `_fsync_parent` + post-write verify read in `_persist` (observed, not executed).
- Concurrency: `_transition_lock` present; `_latched_active` in-process latch on failure (observed).
- Numeric: NOT_EXECUTED (no source locally). Decimal policy per `PHASE12_HYBRID_NUMERIC_POLICY_PROPOSAL.md` — unapproved per PROJECT_STATE.
- Gaps → ARCHITECTURE_GAPS.md. Gate 2: `BLOCKED` (no module certified on exact HEAD by execution).
