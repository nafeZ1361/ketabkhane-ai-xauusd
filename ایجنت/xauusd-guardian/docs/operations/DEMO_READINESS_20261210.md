# XAUUSD Guardian — DEMO Readiness Checklist

**Status: BLOCKED FOR DEMO EXECUTION.** This document is an engineering checklist, not an execution authorization.

## Scope and exact revision

- Repository: \`nafeZ1361/ketabkhane-ai-xauusd\`
- Subtree: \`ایجنت/xauusd-guardian/\`
- Branch: \`work/guardian-indicator-port-phase11-accepted-20261210\`
- Base revision audited: \`ab1eb58204500bd103d63e062fd1671d495469a5\`
- The base revision includes a draft indicator-function port. The port plan explicitly says it is not fully ported, not integrated into the production signal/backtest path, and still requires exact-head CI and independent Inspector review.

## Existing governance facts

- Phase 11 engineering/readiness acceptance is recorded as D-056 in \`PROJECT_STATE.md\`.
- \`PHASE11_PLAN.md\` explicitly says **NOT DEMO-READY for execution**. Phase 11 acceptance is limited to engineering/readiness scope.
- Phase 12 engineering technical PASS is recorded for a different candidate snapshot (\`266e4e45...\` in \`PROJECT_STATE.md\`), not this branch's \`ab1eb58\` revision.
- A-04 account financial-field access: **NOT GRANTED**.
- Numeric hybrid risk policy: **NOT APPROVED**.
- Historical A-09 record: **UNUSABLE as current execution authorization**.
- DEMO execution: **NOT AUTHORIZED**. LIVE: **FORBIDDEN**.

## Checklist

| Control | Status | Evidence / missing input |
|---|---|---|
| Phase 11 engineering acceptance exists | PASS, historical | D-056 in \`PROJECT_STATE.md\`; does not authorize execution |
| Exact current candidate CI | BLOCKED | Fresh CI on the exact final branch commit required |
| Exact current candidate independent Inspector | BLOCKED | Fresh read-only Inspector on frozen final commit required |
| Current indicator port completeness and Pine parity | BLOCKED | Only first slice is implemented; many families remain unported; no-lookahead and confirmed-bar tests remain required |
| Production signal/backtest integration | BLOCKED | Explicitly not enabled by \`IMPLEMENTATION_MAP.md\` |
| A-04 | BLOCKED | No approval record; do not read balance/equity/margin/profit |
| Approved numeric risk policy | BLOCKED | Required numeric limits and reserves are not approved |
| Valid current DEMO execution authorization | BLOCKED | Historical A-09 is unusable; no current authorization |
| Broker/economic inputs for this exact environment | BLOCKED / NOT VERIFIED | Do not assume spread, commission, slippage, gaps or symbol metadata |
| Order path disabled during engineering | REQUIRED / PRESERVED | No order construction or submission in this recovery |
| LIVE path | PROHIBITED | Must remain unsupported and unavailable |

## Required before any separately authorized DEMO validation

1. Fresh CI and independent Inspector PASS on the exact frozen candidate revision.
2. Complete and accepted indicator-port scope if indicators are intended to affect production signals; source parity, no-lookahead, closed-bar and timeframe alignment evidence required.
3. Owner-approved A-04 scope and a valid current approval record before any account financial-field access.
4. Explicit approval of the numeric risk policy and all required monetary/position/cost limits. Historical or synthetic values are not approval.
5. Verified broker/symbol/economic inputs for the exact account/server and validity period.
6. A valid, separately scoped, time-bounded DEMO execution authorization and independent gate results.
7. A final safety review proving no LIVE mode, no cross-account data mixing, and fail-closed behaviour.

## Prohibited in this readiness work

- No MT5 terminal attach or broker probe.
- No account balance/equity/margin/profit reads.
- No order request construction, \`order_check\`, \`order_send\`, position modification or close.
- No DEMO activation and no LIVE operation.
- No use of an unapproved risk percentage, fixed capital value, or assumed zero transaction cost.

**Current decision: BLOCKED.** The engineering artifacts may be completed and tested offline, but this checklist does not authorize any broker or trading operation.
