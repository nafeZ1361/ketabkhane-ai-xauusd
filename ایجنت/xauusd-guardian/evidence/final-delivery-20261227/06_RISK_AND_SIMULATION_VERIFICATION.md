# 06 — Risk and Simulation Verification

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- Verdict: `PARTIAL`; research-side controls only.

## Verified controls

- Broker profiles reject missing, non-mapping, boolean, NaN/Infinity, negative, non-positive where required, and off-grid lot inputs.
- Derived cost/swap/PnL values are checked for finite results.
- Batch/stream next-bar execution and rounded PnL accounting agree on fractional-price tests.
- Triple-barrier stop-first behavior avoids optimistic same-bar labels.
- UI research runs are isolated from broker/order functionality; no MT5 connection or order was made.

## Not implemented / blocked

`config/risk.yaml` values are not wired into a complete position-sizing, maximum-exposure, daily-loss, drawdown, spread-restriction, margin, or signal-staleness engine. The Phase 6 plan is still waiting for Phase 5 acceptance. Consequently boundary testing for the complete risk simulator is `NOT_RUN`, and no execution simulator is represented as complete.

All cost-aware results remain `PROVISIONAL_COST_SCENARIO` unless a separately documented profile says otherwise. Synthetic negative results are not evidence of profitability or live readiness.
