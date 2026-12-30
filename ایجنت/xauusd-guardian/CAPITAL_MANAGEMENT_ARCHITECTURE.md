# Guardian Capital Management Architecture

Status: **ENGINEERING DESIGN PROPOSAL — NOT OWNER-APPROVED — NOT AN EXECUTION AUTHORIZATION**
Scope: Guardian capital allocation and capital-protection architecture. This document adds no numeric limits, account access, broker access, or trading permission.

## 1. Purpose and governing rule

Capital management is a first-class subsystem, separate from (but coordinated with) risk management.

- Capital management decides how the owner-authorized trading budget is divided, reserved, used, and reported.
- Risk management decides the maximum loss that may be exposed on one trade and across all open trades and time windows.
- Position sizing converts the strictest applicable loss budget into a volume, rounded down to the broker's verified volume step.
- A trade is rejected if any required subsystem is missing, stale, inconsistent, or denies it.

**Capital allocated to Guardian is a budget, not permission to lose that entire amount.** Available capital must never be treated as available loss allowance.

## 2. Capital sources and trust

The system must distinguish these values and never silently substitute one for another:

| Value | Meaning | Trust / authorization |
|---|---|---|
| Account balance | Broker-reported account balance | Account financial field; read only under explicit valid authorization |
| Account equity | Current account value including floating P/L | Account financial field; A-04 remains absent and reads prohibited |
| Owner reference capital | Amount explicitly supplied and approved by the owner for offline policy design | May be used in synthetic/offline calculations; not proof of broker funds |
| Guardian allocation | Maximum capital budget assigned by the owner to Guardian | Requires explicit owner approval and versioned policy |
| Reserved capital | Budget committed or reserved for open positions and pending exposure | Derived from a trusted, reconciled exposure ledger |
| Available allocation | Uncommitted part of the Guardian allocation | Derived; not a loss limit and not account free margin |

No module may infer the account currency, capital, allocation, or loss tolerance. Currency must match exactly; no implicit FX conversion is permitted.

For a future authorized account snapshot, the usable capital reference is bounded by both the owner allocation and the freshest authorized account-value measure. A missing or unauthorized account value must not be replaced with a guessed, cached, stale, or historical value. Until A-04 and all other required grants exist, only owner-supplied synthetic fixtures may be used for offline tests.

## 3. Capital budget model

The model maintains distinct ledgers:

1. **Owner allocation ledger:** approved allocation amount, currency, scope, effective time, expiry, version, and append-only change history.
2. **Exposure reservation ledger:** capital/risk reserved for each open or pending position, including partial fills and pending requests.
3. **Realized P/L ledger:** closed-trade results, commissions, swaps, and other costs, reconciled against an independent history source before it affects trusted capital state.
4. **Unrealized P/L view:** floating results from a separately authorized, fresh source; never confused with realized P/L.
5. **Deposit/withdrawal adjustments:** separately identified external cash flows, not misclassified as trading profit or loss.

Conceptual budget calculation (not an approved production formula):

```
usable_capital = min(owner_approved_guardian_allocation,
                     authorized_fresh_account_value)

available_allocation = max(0, usable_capital - reserved_allocation)
```

The exact account-value field, treatment of open P/L, cash flows, and reservations must be fixed in the approved policy. The calculation above does not authorize reading any account field.

### Offline account snapshot and daily-performance contract

The current implementation is `scripts/phase12_account_snapshot_contract.py`, with synthetic-only fixtures in `tests/unit/test_phase12_account_snapshot_contract.py`. It is deliberately disconnected from MT5 and broker account fields.

The contract requires:
- explicit account ID, server, DEMO environment, symbol, currency, capture time, and complete history window;
- distinct Balance and Equity values, with Equity reconciled to Balance plus open floating P/L and an explicit non-trading adjustment;
- open positions and pending orders with known nonnegative risk amounts; both are included in aggregate reserved risk;
- closed-deal net outcomes with commission, swap, and fees retained;
- deposits and withdrawals recorded separately from trading P/L;
- day-start Equity and cash-flow-adjusted day peak to support daily P/L and intraday peak-to-current drawdown.

Daily P/L is calculated on a cash-flow-neutral basis:

```
adjusted_current_equity =
    current_equity
    - deposits_since_day_start
    + withdrawals_since_day_start
    - change_in_non_trading_equity_adjustments

net_daily_pnl = adjusted_current_equity - day_start_equity
intraday_drawdown = day_peak_adjusted_equity - adjusted_current_equity
```

The net daily P/L is not calculated by simply adding closed-deal outcomes to current floating P/L; that can misattribute or double-count positions carried across the day boundary. Closed-deal outcomes and current floating P/L remain separate diagnostic values.

Valid synthetic snapshots return only `REVIEW_ONLY`; any stale, incomplete, wrong-scope, malformed, or unreconciled snapshot returns `DENY`. This contract does not authorize or implement real account reads. A-04 remains NOT GRANTED.

## 4. Modular components

### CapitalProfile
Validates owner-approved allocation, currency, account scope, environment, policy version, effective window, and expiry.

### CapitalAllocationManager
Tracks total allocation, reserved allocation, available allocation, and allocation changes. Prevents the same budget from being allocated twice.

### ExposureLedger
Records reservations, fills, partial fills, modifications, closures, and release of reservations. Must be append-only, restart-safe, idempotent, and independently reconciled against broker positions and closed history before any execution integration.

### RiskManager
Applies independent hard limits: per-trade monetary loss, aggregate open risk, daily/weekly/window loss, concurrent positions, and drawdown. Every numeric limit is owner-approved; absent limits deny.

### PositionSizer
Computes the maximum volume consistent with available allocation, stop distance, verified symbol economics, costs/reserves, and all risk ceilings. Rounds down only. If minimum broker volume exceeds the safe size, reject; never round up.

### MarketConditionGuard
Can reduce the risk budget or deny entries for volatility, spread, gaps, slippage, news/event windows, stale data, or abnormal market conditions. It cannot raise any hard limit.

### CapitalProtectionManager
Monitors drawdown, stale/missing data, ledger drift, reconciliation failures, connectivity loss, kill-switch state, and unexpected broker responses. Safety faults stop new entries and trigger the separately tested safe shutdown policy.

### CapitalReport
Reports owner allocation, reserved and available allocation, realized/unrealized P&L (only when authorized), drawdown, remaining loss budgets, rejected decisions, and data provenance. Secrets and raw account financial values must not leak into logs or artifacts.

## 5. Risk and capital decision order

Each proposed trade follows this order:

1. Validate owner authorization, account/environment scope, policy version, currency, and freshness.
2. Validate the Guardian capital allocation and ledger integrity.
3. Reconcile open positions, pending exposure, and closed history using the approved evidence path.
4. Calculate remaining allocation and remaining aggregate/window loss capacity.
5. Evaluate market conditions; reduce or deny, never increase hard limits.
6. Calculate conservative planned loss including stop distance, spread, gap, slippage, commission, and swap reserves.
7. Compute a safe volume bounded by every applicable limit and round down to the verified lot step.
8. Reject if the result is below broker minimum, exceeds any cap, or any required input is uncertain.
9. Record a redacted, append-only decision event with policy version and evidence references.

The most restrictive limit always wins. A positive signal or high confidence score can never override a capital, risk, market, authorization, or protection denial.

## 6. Dynamic / intelligent behavior

Dynamic behavior may adjust risk downward based on signal quality, volatility/regime, recent loss streak, drawdown, correlation/concentration, and data quality. It must be deterministic, explainable, bounded, and reproducible from recorded inputs.

- No martingale, grid, averaging down, revenge sizing, or loss-recovery escalation.
- No increase of owner-approved hard limits by a model.
- Any future risk increase requires an explicit owner-approved schedule and independent tests; market confidence alone is insufficient.
- Unknown regime, conflicting signals, stale data, or missing model output means reduce to the approved defensive state or deny.
- Model outputs are advisory inputs; deterministic hard guards retain final authority.

## 7. Mandatory invariants

- Guardian allocation is never greater than the owner-approved allocation.
- Reserved exposure is counted once and cannot be reused as free allocation.
- Aggregate open risk includes all Guardian-controlled open/pending positions, not just the latest signal.
- Per-trade, aggregate, daily, weekly, and authorized-window loss limits are independent constraints.
- Drawdown is measured against a versioned, explicitly defined high-water/reference basis; deposits and withdrawals are handled separately.
- A missing, stale, future-dated, wrong-currency, unverified, or contradictory input causes denial.
- A restart must recover the same ledger head and reservations; otherwise stop.
- A stop loss is not a guaranteed fill price; gap/slippage reserves do not guarantee protection against unlimited market gaps.
- No single component can grant execution permission.

## 8. Required tests and independent acceptance

Offline tests must cover at least:

- allocation below / equal to / above account-value reference;
- allocation changes, expiry, revocation, currency and scope mismatch;
- reserved capital double-counting, partial fills, pending orders, duplicate events, missing events, restart recovery;
- deposits/withdrawals distinguished from P/L;
- realized and unrealized P/L kept distinct;
- per-trade and aggregate risk caps binding independently;
- daily/weekly/window loss and drawdown guards;
- market-condition risk reduction and hard-denial paths;
- lot-step rounding down and minimum-lot rejection;
- stale/future/missing/unverified data and corrupted ledger;
- kill-switch, disconnect, reconciliation mismatch, and unexpected broker response;
- mutation tests proving each critical guard actually blocks.

Acceptance requires full CI, frozen evidence, and an independent read-only Inspector PASS on the exact candidate revision. Developer self-approval does not count.

## 9. Current authorization boundary

- A-04: **NOT GRANTED**.
- Account balance/equity reads: **PROHIBITED unless separately authorized**.
- Numeric risk limits and monetary capital allocation: **NOT APPROVED**.
- DEMO execution: **NOT AUTHORIZED**.
- LIVE and CONTEST: **FORBIDDEN**.
- No MT5 connection, order construction, order submission, or account-field access is introduced by this design.
- This proposal does not change Phase 12 acceptance, create an approval record, or authorize Phase 13.

## 10. Owner decisions required later

Before any production activation, the owner must explicitly approve:
- account/policy currency and environment/symbol/server scope;
- Guardian capital allocation and whether it is fixed or may change under a controlled schedule;
- reference capital/account-value source and its permitted read scope;
- per-trade, aggregate, daily, weekly, and authorized-window loss ceilings;
- drawdown basis and threshold;
- maximum lots, stop distance, concurrent positions, and concentration limits;
- market-condition thresholds and defensive behavior;
- policy effective window, expiry, and change/revocation process.

No value from historical config, old conversations, synthetic tests, or candidate proposals is an approval.
