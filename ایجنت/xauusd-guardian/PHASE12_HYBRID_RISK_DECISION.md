# Phase 12 — Final Risk Design Decision

Status: **DESIGN SELECTED — OWNER POLICY NOT APPROVED — EXECUTION BLOCKED**

Decision date: 2026-12-03  
Decision authority: engineering design decision recorded by automation; this is not an owner authorization.  
Applies to: Phase 12 only.  
Selected contract design: `phase12.risk.hybrid_equity_fixed_cap.v1`

## 1. Final decision

Use a hybrid monetary-risk model. For each proposed trade, the effective per-trade monetary loss ceiling is:

```
effective_trade_loss_cap =
    min(equity_snapshot * approved_risk_fraction,
        approved_fixed_max_trade_loss)
```

The planned loss must include the stop distance, spread, gap reserve, slippage reserve, and commission/swap reserve:

```
planned_loss =
    lots * (stop_points + spread_points + gap_reserve_points
            + slippage_reserve_points) * value_per_point_per_lot
    + commission_and_swap_reserve
```

A proposal is denied if planned loss exceeds the effective per-trade ceiling or the separately approved cumulative window-loss ceiling. The cumulative amount is derived from the sum of each losing closed deal's net loss (gross result plus commission, swap and fees), without allowing winning deals to erase earlier losses, plus independently reconciled reserved risk for every open position and pending order, plus the proposed trade's planned loss. All monetary values must use the exact account currency. No implicit FX conversion is permitted.

## 2. Why this design is selected

A fixed lot size alone does not establish a finite monetary-loss ceiling: monetary loss changes with stop distance and instrument economics. The hybrid model places two independent limits on each trade: an equity-relative budget and a fixed monetary maximum. The lower limit always governs.

The fixed-volume proposal is therefore not the selected risk authority. Its historical document remains in the repository for audit context and must not be interpreted as accepted.

## 3. Required policy inputs — no defaults

Before this design can become an accepted policy, the owner must explicitly approve all required values and scope, including:

- exact symbol, server and account currency;
- maximum lots and maximum stop distance;
- maximum equity-relative risk fraction;
- fixed maximum monetary loss per trade;
- maximum cumulative loss for the authorized window;
- gap and slippage reserves;
- spread and transaction-cost reserves;
- maximum concurrent positions;
- maximum age of symbol metadata and equity snapshot.

No numeric value in synthetic tests, existing configuration, or historical proposals is an approved production value. Missing, invalid, stale, future-dated, mismatched-currency, or unproven inputs must fail closed.

## 4. A-04 remains a separate prerequisite

The selected calculation uses a reconciled account snapshot. The owner has confirmed the intended read-only A-04 scope in conversation: Balance, Equity, open positions, pending orders, closed-deal history, deposits and withdrawals. Each snapshot must be fresh, complete, tied to the exact A-04 record and used for one analysis/decision only. Raw financial values remain ephemeral and must never enter logs or artifacts. Guardian allocation is a separate owner-supplied policy value, not a broker field.

The risk validator must consume the snapshot's verified aggregate reserved risk (open-position risk plus pending-order risk), cash-flow-adjusted daily P/L, open-position count and pending-order count. The equity value used for the equity-relative leg must match the same verified snapshot and exact currency. A caller-supplied source label alone cannot establish A-04.

The formal authenticated A-04 record is still absent. This design decision does **not** create, sign or grant it, does not authorize an account-financial read, and does not authorize any order action. No agent may create or self-approve the record.

## 5. Engineering boundary

The current validator is a pure offline calculation prototype. It returns only `REVIEW_ONLY` or `DENY`. It must not be connected to MT5, read account data, construct or submit orders, or authorize execution as part of this decision.

The current implementation does not prove broker-ledger reconciliation or guarantee stop fills during gaps. These remain separate blockers. The calculation's test coverage and Inspector PASS establish only the tested prototype behavior on the inspected commit; they do not establish owner acceptance or execution readiness.

## 6. Gate state — unchanged

Until all required owner decisions and independent gates are complete:

- The owner's requested read-only A-04 scope is **CONFIRMED IN CONVERSATION**; the formal authenticated A-04 record remains **ABSENT / NOT ISSUED**.
- The hybrid risk policy remains **NOT APPROVED**.
- The fixed-volume contract remains **NOT ACCEPTED**.
- The Phase 12 risk path remains **BLOCKED**.
- No DEMO execution is authorized by this document.
- LIVE and CONTEST remain forbidden.
- No merge, Phase 13 work, or trading action is authorized.

The manifest and gate must continue to report the blocked state. This decision record must never be treated as an approval, signature, risk limit, or permission to execute.

## 7. Required next acceptance evidence

1. Owner-reviewed A-04 scope and a separately recorded, valid owner grant before any equity read.
2. Owner-approved numeric hybrid policy with exact units, currency, scope and expiry.
3. Independently verified symbol-economics provenance and metadata freshness.
4. Independently auditable, restart-safe exposure ledger reconciled against broker positions and history before any execution integration.
5. Boundary integration and denial-path mutation tests on a frozen revision.
6. Fresh independent Inspector PASS on that exact revision.
7. Explicit owner authorization for any subsequent DEMO execution, with all other gates satisfied.

**Final engineering decision:** hybrid equity-relative plus fixed monetary cap.  
**Final operational verdict:** BLOCKED — no account-financial read and no trade execution.
