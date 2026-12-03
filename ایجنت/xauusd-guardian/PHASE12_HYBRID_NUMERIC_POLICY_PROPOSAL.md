# Phase 12 — Hybrid Risk Policy: Numerical Candidate for Owner Review

Status: **CANDIDATE ONLY — NOT APPROVED — NOT ACTIVE**

Contract: `phase12.risk.hybrid_equity_fixed_cap.v1`  
Decision: `PHASE12_HYBRID_RISK_DECISION.md`

## 1. Owner-confirmed account facts and numerical candidates

| Parameter | Value / state | Status / basis |
|---|---:|---|
| Account currency | **USD** | Owner-confirmed. Every account snapshot and risk amount must use the exact USD account currency; no implicit FX conversion. |
| DEMO amount described by owner | **approximately $3,000** | User-reported example/current amount only. Dynamic, not a hard-coded balance, allocation, risk budget or authorization. |
| REAL amount described by owner | **approximately $100** | User-reported example/current amount only. Dynamic, separate from DEMO, not a hard-coded balance, allocation, risk budget or authorization. |
| Equity-relative risk fraction | **0.25% per trade** (`0.0025`) | Candidate for owner review only. The repository's historical `risk_percent = 0.25` unit/conversion is unresolved; this proposal does not reinterpret it or approve 0.25%. |
| Fixed maximum monetary loss per trade | **UNSET — owner approval required** | Absolute USD amount; no value may be guessed. |
| Maximum cumulative loss per window | **UNSET — owner approval required** | Absolute USD amount, separately approved. |
| Daily loss ceiling | **UNSET — owner approval required** | Must be separately specified; daily profit never increases it. |
| Guardian capital allocation | **UNSET — owner approval required** | Separate owner policy value, not inferred from Balance or Equity. |
| Maximum lots / stop distance / gap / slippage / commission-swap reserves | **UNSET — owner input or verified broker evidence required** | No production defaults. |
| Maximum concurrent positions / metadata age / spread ceiling | **UNSET or separately evidenced** | Must be explicitly frozen in the final policy. |

## 2. Dynamic account capital rule

The owner clarified that account capital must not be treated as a fixed reference number. Guardian must identify the active account and environment, then use a fresh, authorized snapshot of that exact account. A DEMO snapshot must never size a REAL decision, and vice versa.

The reported $3,000 DEMO and $100 REAL amounts are not values to hard-code or reuse. Balance and Equity can change through trading, deposits and withdrawals. The formal authenticated A-04 record is still absent, so account financial reads remain prohibited until that authorization is validly issued and independently verified.

Guardian allocation remains a separate owner-supplied policy value. It is not automatically equal to Balance or Equity.

## 3. Governing formula

```
equity_risk_budget = equity_snapshot * approved_risk_fraction
effective_trade_loss_cap =
    min(equity_risk_budget, approved_fixed_max_trade_loss)
```

```
planned_loss =
    lots * (stop_points + spread_points + gap_reserve_points
            + slippage_reserve_points) * value_per_point_per_lot
    + commission_and_swap_reserve
```

Return `REVIEW_ONLY` only when every required input is valid and planned loss is within both the per-trade ceiling and the separately approved cumulative window ceiling. Otherwise return `DENY`. This calculation never authorizes or submits an order.

## 4. Why fixed amounts cannot be filled in yet

The currency is now known to be USD, but the owner has not approved a fixed monetary loss tolerance, cumulative loss tolerance, daily loss ceiling or Guardian allocation. The reported account amounts are dynamic examples, not risk approvals. Assigning a loss amount from them would be inventing policy.

Historical examples such as 1% / $100 or 2% / $200 daily loss were illustrative only and are not approvals. The older 0.25% configuration is also not an approval.

Do not read account financial fields to fill this gap. The owner has confirmed the intended read-only A-04 field scope, but the formal authenticated A-04 record is still absent. No account-financial read is authorized.

## 5. Remaining owner inputs to finalize the numeric schedule

1. Fixed maximum monetary loss per trade (USD).
2. Maximum cumulative loss for the authorized window (USD).
3. Confirm, amend or reject the 0.25% candidate.
4. Daily loss ceiling (USD or explicitly defined percentage and basis).
5. Guardian capital allocation, if it is intended to be a subset of account capital.
6. Remaining operational limits: max lots, max stop distance, cost reserves, max concurrent positions, spread ceiling, metadata age and approved history window/freshness.

The active account's Balance and Equity are to be obtained dynamically only after valid A-04 authorization; they are not owner-supplied static reference capital.

## 6. Fail-closed enforcement

- Missing or invalid policy field => `DENY`.
- Missing, stale, future-dated or unauthorized equity snapshot => `DENY`.
- Account/environment identity mismatch => `DENY`.
- Currency mismatch => `DENY`; no FX conversion.
- DEMO data used for REAL sizing, or REAL data used for DEMO sizing => `DENY`.
- Planned loss above either per-trade ceiling => `DENY`.
- Cumulative or daily loss above its ceiling => `DENY`.
- Missing/unverified symbol economics, stop, spread, gap/slippage or transaction-cost reserve => `DENY`.
- No fallback to a fixed lot, cached equity, previous snapshot, default or guessed value.

## 7. Gate state and next evidence

- Account currency: **USD — OWNER-CONFIRMED**.
- DEMO approximately $3,000 / REAL approximately $100: **OWNER-REPORTED EXAMPLES; DYNAMIC; NOT RISK BUDGETS**.
- Account identity separation: **REQUIRED PRODUCT RULE**.
- Owner's read-only A-04 scope: **CONFIRMED IN CONVERSATION**.
- Formal authenticated A-04 record: **ABSENT / NOT ISSUED**.
- Numeric hybrid policy: **NOT APPROVED**.
- Equity read: **PROHIBITED UNTIL VALID A-04**.
- Risk path: **BLOCKED**.
- DEMO execution: **NOT AUTHORIZED**.

After owner decisions, implement the approved policy record through the authenticated owner-authorization workflow, independently verify all inputs and provenance, update the manifest/sidecar, and rerun CI plus the independent Inspector on the exact frozen candidate SHA. Keep PR #26 Draft/open/unmerged until separately instructed.
