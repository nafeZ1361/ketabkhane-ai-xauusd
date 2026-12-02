# Phase 12 — A-04 Minimum-Field Proposal for the Hybrid Risk Model

Status: **PROPOSED FOR OWNER REVIEW — NOT APPROVED — NOT GRANTED**

Decision dependency: `PHASE12_HYBRID_RISK_DECISION.md`  
Selected calculation: `phase12.risk.hybrid_equity_fixed_cap.v1`  
Scope: Phase 12 controlled DEMO preparation only.

## 1. Exact authorization requested

Authorize exactly one account financial field: **account equity**, in the account's own currency, as a single-use input to one risk calculation.

No other financial field is requested.

| Attribute | Proposed constraint |
|---|---|
| Field | `equity` only |
| Type | finite positive Decimal |
| Read count | one read per individual sizing decision; no polling or background sampling |
| Source | a separately implemented, read-only and independently inspected A-04 adapter |
| Provenance label | exact marker `A04_AUTHORIZED_SINGLE_READ` |
| Freshness | capture timestamp required; age must not exceed the owner-approved policy value |
| Currency | must exactly equal the approved account/policy currency; no FX conversion |
| Retention | memory only; raw value must not enter logs, artifacts, manifests, telemetry or ledger |
| Environment | DEMO only |
| Expiry | single use within the separately authorized Phase 12 window; immediately void on expiry, revocation, or safety-gate / sizing-path change |

This proposal grants no permission by itself. Only the owner may grant A-04 through the repository's append-only approval process.

## 2. Why equity is the minimum field

The selected hybrid formula requires an equity-relative budget:

```
equity_budget = equity_snapshot * approved_risk_fraction
effective_trade_loss_cap =
    min(equity_budget, approved_fixed_max_trade_loss)
```

Without the single equity input, the equity-relative component cannot be calculated. Balance, margin, free margin, margin level, profit, floating P&L and credit are not required by this calculation and are expressly excluded.

The fixed monetary ceiling does not replace A-04: both limits are required by the selected hybrid design.

## 3. Exact exclusions

This A-04 request does NOT authorize:

- balance, margin, free margin, margin level, profit, floating P&L or credit reads;
- account identifiers, credentials, passwords or history access;
- repeated sampling, caching, persistence or reuse of an old equity value;
- any MT5 read implementation before this grant and independent inspection;
- order construction, submission, modification, cancellation or closure;
- LIVE, CONTEST or any non-DEMO environment;
- execution without separate risk-policy and execution authorization, boundary checks, reconciliation evidence and independent Inspector PASS.

Existing read-only identity metadata is not expanded by this request.

## 4. Fail-closed requirements

Deny the calculation if the grant is absent, invalid, expired, revoked, out of scope, or not bound to the exact approved Phase 12 revision/window.

Deny if equity is missing, non-Decimal, non-finite, zero/negative, stale, future-dated, from an unapproved source, or denominated in a currency other than the exact policy currency.

Never substitute balance, cached equity, a previous snapshot, a guessed value, or a default.

The raw equity value must be ephemeral. If a durable audit record is needed, retain only the decision outcome and approved non-reversible audit fields; do not retain raw equity or a reusable digest that could expose it through low-entropy guessing.

## 5. Owner decision required

The owner must explicitly grant, narrow or refuse this one-field request. The owner must also approve the numeric policy separately; A-04 alone does not approve any risk percentage or monetary ceiling.

If granted, create the approval only through the repository's approved append-only process, using the actual owner identity and generated timestamps/digests. No agent may create, simulate, sign or self-approve it.

Suggested action text for owner review:

```
read account equity once per sizing decision, in memory only, for Phase 12 DEMO hybrid risk calculation
```

Suggested scope text for owner review:

```
One account financial field only: account equity in the exact approved account currency. One fresh read per sizing decision from the separately inspected read-only A-04 source, ephemeral in memory only, no persistence, no cache, no polling, no balance/margin/profit/credit or other financial fields. DEMO only, Phase 12 only, bound to the approved revision and single authorized window. No order action and no LIVE/CONTEST authority. No execution without separately approved numeric risk policy, valid execution authorization, frozen boundary, reconciliation evidence and independent Inspector PASS.
```

The exact approval schema and current approval-chain state must be revalidated before any owner-granted record is written.

## 6. Current gate state

- A-04: **ABSENT / NOT GRANTED**.
- Equity reads: **PROHIBITED**.
- Hybrid risk policy: **NOT APPROVED**.
- Risk path: **BLOCKED**.
- DEMO execution: **NOT AUTHORIZED**.

This document is an owner-review proposal, not an approval record or execution permission.
