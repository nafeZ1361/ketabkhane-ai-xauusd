# Phase 12 — Hybrid Risk Policy: Numerical Candidate for Owner Review

Status: **CANDIDATE ONLY — NOT APPROVED — NOT ACTIVE**

Contract: `phase12.risk.hybrid_equity_fixed_cap.v1`  
Decision: `PHASE12_HYBRID_RISK_DECISION.md`

## 1. Proposed numerical starting point

| Parameter | Candidate | Status / basis |
|---|---:|---|
| Equity-relative risk fraction | **0.25% per trade** (`0.0025`) | Candidate for owner review only. The repository has a historical `risk_percent = 0.25` setting, but its unit/conversion is unresolved; this proposal explicitly defines 0.25% as a fraction of equity and does not silently reinterpret the old setting. |
| Fixed maximum monetary loss per trade | **UNSET — owner input required** | Must be an absolute amount in the exact account currency. No account currency or approved capital/loss tolerance is recorded, so assigning a number would be fabricated. |
| Maximum cumulative loss per window | **UNSET — owner input required** | Must be separately approved in the same currency. |
| Maximum lots / stop distance / gap reserve / slippage reserve / commission-swap reserve | **UNSET — owner input required** | No production defaults. |
| Maximum concurrent positions / metadata age / spread ceiling | **UNSET or separately evidenced** | Must be explicitly frozen in the final policy; do not infer from sample tests. |

I'm not a financial advisor. The 0.25% figure is an engineering candidate, not personalized investment advice or an approved risk limit.

## 2. Governing formula

```
equity_risk_budget = equity_snapshot * 0.0025
effective_trade_loss_cap =
    min(equity_risk_budget, fixed_max_trade_loss)
```

```
planned_loss =
    lots * (stop_points + spread_points + gap_reserve_points
            + slippage_reserve_points) * value_per_point_per_lot
    + commission_and_swap_reserve
```

Return `REVIEW_ONLY` only when every required input is valid and planned loss is within both the per-trade ceiling and the separately approved cumulative window ceiling. Otherwise return `DENY`. This calculation never authorizes or submits an order.

## 3. Why the fixed amount cannot responsibly be filled in yet

A fixed monetary cap is meaningful only when its currency and magnitude are grounded in the owner's account size and loss tolerance. No account capital/equity amount, account currency, fixed per-trade loss tolerance or cumulative window-loss tolerance has been provided as an approved value in the project history.

Historical examples such as 1% / $100 or 2% / $200 daily loss were illustrative only and are not approvals. The older 0.25% configuration is also not an approval; this proposal uses 0.25% only as a clearly labelled candidate.

Do not read account financial fields to fill this gap. The owner has confirmed the intended read-only A-04 field scope (Balance, Equity, open positions, pending orders, closed-deal history, deposits and withdrawals), but the formal authenticated A-04 record is still absent. No account-financial read is authorized.

## 4. Mandatory owner inputs to finalize the numeric schedule

The owner must supply or explicitly choose:

1. Exact account currency (e.g. USD or EUR).
2. A reference capital amount for policy sizing, supplied by the owner without any agent reading the account.
3. Absolute fixed maximum monetary loss per trade.
4. Absolute cumulative maximum loss for the authorized window.
5. Confirmation, amendment or rejection of the 0.25% candidate.

All remaining policy limits must also be explicitly set or justified from independently verified symbol/broker evidence before the policy can be frozen.

## 5. Fail-closed enforcement

- Missing or invalid policy field => `DENY`.
- Missing, stale, future-dated or unauthorized equity snapshot => `DENY`.
- Currency mismatch => `DENY`; no FX conversion.
- Planned loss above either per-trade ceiling => `DENY`.
- Cumulative loss above its ceiling => `DENY`.
- Missing/unverified symbol economics, stop, spread, gap/slippage or transaction-cost reserve => `DENY`.
- No fallback to a fixed lot, cached equity, previous snapshot, default or guessed value.

## 6. Gate state and next evidence

This proposal does not change the manifest or approval chain:

- Owner's read-only A-04 scope: **CONFIRMED IN CONVERSATION**.
- Formal authenticated A-04 record: **ABSENT / NOT ISSUED**.
- Numeric hybrid policy: **NOT APPROVED**.
- Equity read: **PROHIBITED**.
- Risk path: **BLOCKED**.
- DEMO execution: **NOT AUTHORIZED**.

After owner decisions, implement the approved policy record through the append-only approval workflow, independently verify all inputs and provenance, update the manifest/sidecar, and rerun CI plus the independent Inspector on the exact frozen candidate SHA. Keep PR #26 Draft/open/unmerged until separately instructed.
