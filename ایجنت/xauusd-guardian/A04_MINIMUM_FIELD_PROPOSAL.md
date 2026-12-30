# A-04 — Minimum-Field Authorization Proposal for the Phase 12 Hybrid Risk Design

Status: **PROPOSED — NOT APPROVED — NOT GRANTED**  
Author: automation / engineering proposal; not the owner  
Date: 2026-12-03  
Applies to: Phase 12 only  
Selected design: `phase12.risk.hybrid_equity_fixed_cap.v1`  
Decision authority: `PHASE12_HYBRID_RISK_DECISION.md`

> This proposal requests a narrowly scoped authorization decision. It does not create an approval record, authorize a read, activate a broker connection, authorize an order, or grant DEMO/LIVE execution. Only the owner may grant A-04 through the append-only approval process.

## 1. Why A-04 is still required

The selected hybrid risk design uses an equity-relative budget and a separately approved fixed monetary ceiling:

```
equity_risk_budget = equity_snapshot * approved_risk_fraction
effective_trade_loss_cap =
    min(equity_risk_budget, approved_fixed_max_trade_loss)
```

The engineering validator is currently an offline `REVIEW_ONLY / DENY` calculation. It does not read account data or authorize execution. A future implementation of the hybrid calculation requires one explicitly authorized equity snapshot. The current Phase 12 decision record states that A-04 remains a prerequisite and that no read is authorized yet.

## 2. Minimum requested field

| Field | Requested scope | Conditions |
|---|---|---|
| `equity` | One account-equity snapshot, in the account's exact currency, per sizing decision | Finite positive Decimal; authorized source; timestamp within an owner-approved freshness window; DEMO scope only |

No other account financial field is requested.

**Explicit exclusions:** balance, margin, free margin, margin level, profit, floating P&L, credit, account credentials, passwords, and any account identifier in persisted evidence.

Account currency and broker/symbol economics must be validated as provenance/metadata; this proposal does not authorize reading additional financial fields or silently converting currencies.

## 3. Mandatory controls if the owner grants A-04

1. **Single read:** at most one equity snapshot for each sizing decision; no polling or background sampling.
2. **No raw persistence:** the raw equity value is memory-only and must not enter logs, reports, JSON evidence, event ledgers, or order records.
3. **Provenance:** record only a non-sensitive source marker, capture timestamp, currency match result, and freshness result. The exact authorized source marker must be frozen and independently inspected before implementation.
4. **Fail closed:** missing, non-finite, non-positive, stale, future-dated, wrong-currency, wrong-source, or otherwise unverifiable equity means `DENY`; no cached, estimated, defaulted, or previously observed value may substitute.
5. **Redaction:** verify the logging redaction rules before any read path is merged.
6. **Independent inspection:** any new read path must be separately reviewed and independently inspected on its exact frozen source revision before use.

## 4. What A-04 does not authorize

A-04 alone does not:
- approve the hybrid risk fraction or fixed monetary ceilings;
- approve maximum lots, stop distance, reserves, spread, concurrency, or metadata-age limits;
- authorize balance/margin/profit reads;
- authorize order construction, order checks, order submission, position modification/closure, or history access;
- authorize DEMO or LIVE execution;
- replace the required valid execution authorization or any independent Inspector, boundary, manifest, reconciliation, or Kill Switch gate.

A-04 is only permission for the narrowly described equity read, if the owner grants it. All other gates remain independent.

## 5. Owner decision required

The owner must explicitly choose one:

- **GRANT** the single-field equity-only scope above for Phase 12, subject to all listed conditions;
- **AMEND** the scope or conditions; or
- **REFUSE** the request, in which case the hybrid risk path remains blocked.

No response, silence, historical A-09 record, engineering decision, test fixture, or agent statement may be treated as a grant.

If granted, the owner must create a new append-only approval record using `scripts/record_approval.py`. Do not hand-edit approval JSON or overwrite an existing approval ID. The record must identify the owner as approver and state the one-field scope, Phase 12 limitation, expiry/revocation conditions, and that A-04 grants no execution authority. Hash-chain integrity is tamper evidence, not a cryptographic signature.

## 6. Current gate state

- A-04: **NOT GRANTED / NOT REQUESTED**.
- Equity read: **PROHIBITED**.
- Hybrid numeric risk policy: **NOT APPROVED**.
- Fixed per-trade monetary ceiling: **UNSET — owner input required**.
- Cumulative window-loss ceiling: **UNSET — owner input required**.
- Currency and owner-supplied reference capital: **NOT FROZEN**.
- Phase 12 risk path: **BLOCKED**.
- DEMO execution: **NOT AUTHORIZED**.
- LIVE and CONTEST: **FORBIDDEN**.

**Disposition:** owner decision required. This document is a proposal only and does not change any gate.
