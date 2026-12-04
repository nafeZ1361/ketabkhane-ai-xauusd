
> **Current-status notice — 2026-12-04:** This plan's dated status and sequence are historical snapshots, not the live source of truth. Use `PROJECT_STATE.md` and `DECISIONS_LOG.md` for current phase acceptance and authorization. The current research branch adds dataset-independent validation infrastructure but does not grant A-04, approve numerical risk policy, authorize DEMO, or permit LIVE/CONTEST activity. The corrected UTC dataset rebuild remains a separate local task; previous timezone-shifted backtest results are superseded/invalid.

# PROJECT COMPLETION PLAN — XAUUSD GUARDIAN

Status: OWNER-DIRECTED EXECUTION PLAN (updated 2026-12-03)
Authority: D-029 + phase-specific plans.

## Objective

Complete all engineering, safety, testing, audit, and readiness work without requiring LIVE trading. Phase 11 readiness is accepted. Phase 12 engineering is now technically complete and independently verified; any DEMO execution remains a separate, explicitly authorized operation and is currently blocked because A-04 and the required numeric risk policy are not approved.

## Current state

- Phases 0–11: completed/accepted as recorded in `PROJECT_STATE.md`.
- Phase 12 engineering baseline: **TECHNICAL PASS** on inspected target `93dc01e0072c2725a2b445cb2da9a6d3b7746f08` (run `47120225688`; 266/266 tests; 5/5 mutation probes; independence established).
- Fresh documentation revision: capital-management architecture added in commit `67fdb2363b135abada4ab2995b9b9392bdaec6a8`; fresh CI and independent Inspector verification on the new exact head are required before claiming that revision is accepted.
- Baseline CI: Guardian CI and Python 3.10/3.12 evidence gates PASS on the inspected baseline.
- A-04: **NOT GRANTED**.
- Numeric hybrid risk policy: **NOT APPROVED**.
- DEMO execution: **NOT AUTHORIZED**.
- LIVE execution: **FORBIDDEN**.
- Phase 13: **NOT STARTED**.

## Sequence

1. Close Phase 5 entry gates, especially D-008.
2. Execute Phase 5 Firewall F1–F8 under PHASE5_PLAN.md.
3. Independently inspect and accept Phase 5.
4. Pre-register and execute Phase 6 Backtest.
5. Independently inspect and accept Phase 6.
6. Pre-register and execute Phase 7 Monitoring.
7. Independently inspect and accept Phase 7.
8. Pre-register and execute Phase 8 Integration.
9. Independently inspect and accept Phase 8.
10. Pre-register and execute Phase 9 Independent Audit.
11. Apply only approved Phase 10 Remediation; re-inspect affected gates.
12. Pre-register and execute Phase 11 DEMO-readiness preparation without enabling DEMO or sending orders.
13. Independently inspect and accept Phase 11.
14. Execute Phase 12 engineering validation and independent inspection. **This engineering step is complete.**
15. Obtain the required owner decisions for A-04 and the numeric hybrid risk policy.
16. Only after those decisions, implement the approved authorization records and rerun the independent gates on the exact frozen revision.
17. Only after explicit execution authorization and all required gates pass may a separately bounded DEMO validation be considered.
18. Do not start Phase 13 until Phase 12 is formally accepted.

## Completion rule

A phase is complete only when its approved criteria are satisfied, required evidence is recorded, and an independent read-only Inspector returns PASS on a frozen snapshot. Developer self-approval never counts.

## Phase 12 current boundary

The selected engineering design is `phase12.risk.hybrid_equity_fixed_cap.v1`:

```
effective_trade_loss_cap =
    min(equity_snapshot * approved_risk_fraction,
        approved_fixed_max_trade_loss)
```

The current implementation is an offline, fail-closed prototype. It returns only `REVIEW_ONLY` or `DENY` and is not connected to MT5, account equity, order construction, order submission, or trading execution.

Required owner inputs remain unset until explicitly approved:
- exact account currency and policy scope;
- equity-relative risk fraction;
- fixed maximum monetary loss per trade;
- cumulative maximum loss for the authorized window;
- maximum lots and stop distance;
- spread, gap, slippage and transaction-cost reserves;
- maximum concurrent positions;
- metadata/equity freshness limits.

No numeric value from historical configuration or synthetic tests may be treated as an approved production value.

## Capital management architecture addition

The modular design proposal is recorded in `CAPITAL_MANAGEMENT_ARCHITECTURE.md`. It separates:
- owner-authorized capital allocation and allocation ledger;
- reserved/available allocation and restart-safe exposure ledger;
- per-trade, aggregate, daily/weekly/window loss and drawdown controls;
- position sizing bounded by all limits and rounded down;
- market-condition risk reduction / denial;
- capital protection, reconciliation and redacted reporting.

This is an engineering proposal only. It adds no numeric values, no account-field reads, no MT5 connection, no order construction/submission, and no execution authority. Guardian allocation is a budget, never a loss allowance. Missing or unauthorized capital data fails closed. Owner approval is still required for allocation, currency, capital reference, and all monetary/drawdown limits.

## Safety boundary

- No LIVE mode.
- DEMO remains disabled until a separate valid execution authorization exists.
- No account financial-field access without A-04.
- No order construction/submission during engineering work.
- No account equity read to fill missing policy values.
- No destructive data operations, history rewrite, force-push, or unrelated-project changes.
- No merge of the Phase 12 PR unless separately instructed.

## Post-completion DEMO validation

A future DEMO validation is a separate stage, not part of the current technical PASS. It requires a valid owner authorization record, approved numeric risk policy, independently verified symbol/economic inputs, fresh Inspector PASS on the exact candidate revision, and explicit execution authorization. The historical A-09 record is not usable as current execution authorization because it predates the required approval-record schema.

The future validation must remain DEMO-only, bounded, auditable, and fail-closed. LIVE execution is never permitted by this plan.

## Post-completion Live Verification

This is a separate validation stage and is not a prerequisite for engineering completion. Any later owner-authorized real-environment verification must return:
- exact environment/revision;
- timestamps and market/session window;
- commands and exit codes;
- raw outputs/evidence with SHA-256;
- any observed deviations or failures.

The project then receives a separate PASS/FAIL/BLOCKED/REMEDIATION verdict for that validation.