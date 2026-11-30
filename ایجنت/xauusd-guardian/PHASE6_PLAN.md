# PHASE 6 — BACKTEST

Status: ACTIVE / IMPLEMENTATION IN PROGRESS (2026-11-30)
Authority: D-029. Phase 5 independently accepted at 100/100 under D-045 before this implementation branch was opened.

## Mission
Build a deterministic, research-only backtest layer using accepted market-data, signal, and risk contracts. It must never place orders, construct broker requests, access account financial fields, or enable LIVE/DEMO execution.

## Scope
- Historical closed-bar input only; quarantined/invalid data excluded fail-closed.
- Reuse accepted Phase 3 signal contracts and Phase 4 risk sizing; do not duplicate their rules.
- Deterministic simulated entries/exits with explicit execution timing.
- Explicit spread/slippage/fee assumptions; no hidden costs.
- Position sizing from the approved risk contract; no account/broker reads.
- Trade ledger, equity curve, drawdown, return, win/loss, exposure and risk metrics.
- Reproducible JSON/Markdown report containing inputs, assumptions, seed if applicable, data digest, software revision and artifact hashes.
- Boundary and adversarial tests for look-ahead, forming bars, missing/duplicate data, invalid costs, invalid risk inputs, and nondeterminism.

## Acceptance criteria — frozen before implementation
1. No look-ahead: a decision at bar t can consume only information available by the declared decision timestamp.
2. Forming bars are rejected; closed-bar identity is explicit.
3. Determinism: identical inputs/spec/revision produce identical ledger and report digest.
4. Data integrity: missing, duplicate, reversed or quarantined input fails closed rather than being silently repaired.
5. Execution assumptions are explicit and reproducible; cost stress can be varied without hidden state.
6. Risk sizing delegates to the accepted Phase 4 contract and refuses invalid/non-finite/incorrect numeric types.
7. No trading surface: no MetaTrader5, account, order_send, order_check, broker request construction or LIVE/DEMO activation.
8. Metrics are mathematically consistent with the trade/equity ledger and include enough intermediate data to audit results.
9. Regression/adversarial/mutation tests prove critical guards fail when intentionally broken.
10. Full suite + compileall pass with exact commands, exit codes, timestamped evidence and SHA-256 sidecars.
11. Independent read-only Inspector PASS on a frozen snapshot is required.

## Safety
- No broker connectivity required for Phase 6.
- No new dependency without written justification and owner approval.
- No parameter optimization, ML training, or strategy discovery in this phase.
- No changes to accepted migrations 0001–0003.
- No destructive data operations or evidence rewriting.
- Phase 5 remains accepted and unchanged; this branch must not weaken its firewall, kill-switch, redaction, audit or disabled-execution boundaries.
- No MT5 initialization, account reads, order construction/submission, DEMO activation or LIVE path.

## Frozen execution model — D-046 (2026-11-30)

The following model narrows the pre-registered Phase 6 scope before implementation. It is a research simulation only and is not an execution adapter.

### Strategy and input
- First release evaluates only the accepted `ema_cross_v1` strategy on M5 bars. No optimization or parameter search.
- The input is one symbol/timeframe series of `MarketBar` values in UTC, strictly increasing and unique. Do not sort, deduplicate, interpolate, forward-fill or repair data. The SQLite adapter must preserve persisted row order (table scan in `rowid` order) rather than sorting by timestamp; the domain validator rejects reversed/duplicate timestamps.
- Every bar must be closed at the explicit `as_of_utc`; a forming bar blocks the entire run.
- Exclude any row whose `run_id` belongs to a `QUARANTINED` feed run. Do not hide duplicate timestamps, invalid OHLC, missing expected session bars or reversed data.
- Reuse the accepted `MarketBar`, `SessionCalendar`, `ema_cross.evaluate`, `RiskSpec` and `position_size` contracts. Do not copy their calculations.

### Deterministic trade lifecycle
- A signal is known only at its source bar close. Entry is at the next available bar open; never at the signal bar close.
- At most one position may be open. No pyramiding and no same-bar reversal.
- Position size is calculated from explicit synthetic initial equity/current realized simulation equity and the accepted `position_size` function. No broker or account equity is read.
- Each run requires explicit positive `point_size`, `stop_points`, and `reward_multiple`; no implicit defaults.
- Protective stop and take-profit levels are fixed from the entry fill. A gap through the stop fills at the bar open (adverse gap); an intrabar stop fills at the stop level. A gap through the target fills at the target level with no favorable gap improvement. If stop and target are both touched in one bar, stop wins (conservative ordering).
- If neither protective level is hit, an opposite signal from the preceding closed bar exits at the current bar open. Any remaining open position is closed at the final available bar close with reason `END_OF_DATA`.
- No signal may use bars later than its own timestamp. The strategy's existing look-ahead contract remains authoritative.

### Costs and accounting
- Each run explicitly supplies non-negative `spread_stress_points`, `slippage_points`, and `fee_per_lot_per_side`. No hidden cost assumptions.
- The observed bar spread is used plus the configured stress increment. Entry/exit fills apply half-spread plus slippage adversely on each side; fees are charged per lot per side.
- All accounting is performed with `Decimal`; convert existing float OHLC values only through `Decimal(str(value))`. Reject non-finite, non-positive, boolean or malformed OHLC inputs on every bar, even when no trade references that bar. Require a full 40- or 64-character hexadecimal source commit identifier.
- Equity changes only when a trade closes; the equity curve is realized-equity-by-bar. Drawdown is explicitly labeled realized-equity drawdown. Exposure is measured in held bars. Report gross PnL, spread/slippage cost, fees, net PnL, risk-at-entry and realized loss separately.
- The report includes all assumptions, strategy/version, symbol/timeframe, as-of timestamp, source revision, exact input data digest, trade ledger, equity curve, metrics and a canonical SHA-256 report digest. No wall-clock timestamp or random seed is included in deterministic report content.

### Failure behavior
- Quarantined feed-run rows are excluded by the read-only data adapter. If that exclusion leaves no usable bars or creates missing expected session bars, the complete run blocks. Any invalid input, duplicate/reversed bar, forming bar, non-OK quality result, invalid risk input, invalid cost, unsupported strategy/timeframe, or arithmetic failure also blocks the complete run. No partial report is published.
- The CLI must create output and SHA-256 sidecars without overwriting existing files.
- No new dependency, database migration, MT5 access, account access or order API is permitted.

## Deliverables
- Backtest domain/service implementation.
- CLI/reporting entry point.
- Focused unit/security/regression tests.
- Reproducible evidence package.
- Updated PROJECT_STATE.md and DECISIONS_LOG.md.
- Independent inspection package and PASS record.

## Out of scope
Live verification, DEMO execution, broker order submission, optimization, ML, monitoring, integration deployment, and later-phase remediation.
