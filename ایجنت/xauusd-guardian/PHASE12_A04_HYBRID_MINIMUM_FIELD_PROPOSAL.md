# Phase 12 — A-04 Read-Only Account Snapshot Authorization Proposal

Status: **OWNER SCOPE CONFIRMED IN CONVERSATION — FORMAL AUTHORIZATION RECORD NOT ISSUED**

Scope: Phase 12 controlled DEMO preparation only. This proposal documents the owner's requested read-only account snapshot. It does not create, sign, or grant an authorization record.

## 1. Owner-confirmed account separation and currency

- Account currency: **USD — owner-confirmed**.
- The owner described a DEMO account currently around **USD 3,000** and a separate REAL account around **USD 100**.
- Those amounts are user-reported examples/current amounts, not fixed balances, permanent reference capital, risk budgets, Guardian allocations or permissions. Balance and Equity can change through trading, deposits and withdrawals.
- DEMO and REAL must be represented as distinct account/environment identities with separate snapshots, histories, policies, permissions and risk calculations.
- Never use DEMO capital, positions, pending orders, history or policy to calculate REAL risk; never use REAL data for DEMO sizing.
- Guardian must identify the active account and environment before any authorized snapshot. Unknown or mismatched identity means DENY.
- Guardian allocation is a separate owner-supplied policy value; it is not inferred from Balance or Equity.

These clarifications do not authorize any account read. Formal authenticated A-04 is still absent.

## 2. Owner-approved read-only data scope

For each new analysis/decision, the Guardian may request one fresh, complete snapshot containing only:

- Account Balance and Equity.
- Current open positions, including symbol, side, volume, current floating P/L and known risk to protective stop.
- Pending orders, including symbol, side, volume and risk if filled.
- Closed-deal history for the explicitly approved history window, including gross outcome and commission, swap and fees.
- Deposits and withdrawals, separately identified and never classified as trading P/L.

## 3. Read frequency and handling

| Attribute | Required constraint |
|---|---|
| Read frequency | Exactly one fresh snapshot for each analysis/decision |
| Reuse | No reuse across decisions; no cached prior snapshot |
| Background polling | Forbidden |
| Retention | Raw financial values remain ephemeral in memory only |
| Logs / telemetry / artifacts | No raw Balance, Equity, P/L, deposit, withdrawal, account number or position-level financial values |
| Source | Dedicated read-only adapter; independently inspected before activation |
| Environment | DEMO only under this A-04 proposal |
| Currency | Exact USD account currency; no implicit FX conversion |
| Account separation | DEMO and REAL identities, snapshots, histories and risk policies must never be mixed |
| History window | UNSET until explicitly approved; missing value means DENY |
| Snapshot freshness | UNSET until explicitly approved; missing value means DENY |
| Provenance | Every snapshot must bind to the exact verified A-04 record and its scope |
| Failure behaviour | Missing, stale, partial, duplicated, mismatched, unauthenticated or unreconciled data means DENY new entries |

A snapshot is not a permission to trade. Its values are used only after the account-data authorization and all separate risk/execution gates have been independently verified.

## 4. Explicit exclusions

This scope does not authorize:

- Margin, free margin, margin level, credit, leverage settings or credentials.
- Account passwords, tokens, or unnecessary account identifiers.
- Repeated polling, background monitoring, cached values or cross-decision reuse.
- Any write access to the account.
- Order construction, submission, modification, cancellation or closure.
- LIVE, CONTEST or any non-DEMO environment.
- A risk percentage, fixed per-trade monetary ceiling, cumulative monetary ceiling, daily loss limit or Guardian capital allocation.
- Execution without separate authenticated risk and execution approvals, verified broker/symbol economics, reconciled exposure, frozen boundary checks and independent Inspector PASS.

## 5. Required accounting rules

- Balance and Equity remain distinct.
- Open-position risk and pending-order risk are both included in reserved exposure.
- Closed-deal net outcome includes commission, swap and fees.
- Deposits and withdrawals are separated from trading P/L.
- Daily P/L is cash-flow-adjusted from the approved day-start reference; carried positions must not be double-counted.
- Daily profits never enlarge the approved daily loss ceiling or cumulative exposure ceiling.
- After profits, preserve gains and do not increase hard limits.
- After losses, tighten entry and sizing criteria.
- At the daily loss stop, deny new entries.
- Unknown or incomplete reconciliation means DENY.

## 6. Formal authorization requirements

The owner's explicit conversation instruction confirms the intended scope above. The repository must still receive a genuine, authenticated A-04 record through the approved owner-authorization workflow.

The record must declare the exact field set, permitted DEMO account/server/symbol scope, approved history window, approved freshness limit, one-snapshot-per-decision rule, ephemeral handling, and expiry/revocation conditions. It must be cryptographically or otherwise verifiably bound to the actual owner approval source. A public SHA-256 hash chain alone is tamper evidence and is not proof of owner identity or consent.

No agent may create, simulate, sign or self-approve A-04, RISK_AUTHORIZATION or EXECUTION_AUTHORIZATION.

A-04 does not approve the numeric hybrid risk policy and does not authorize order execution. The 0.25% equity-relative figure remains a candidate only; fixed per-trade and cumulative monetary ceilings remain unset.

## 7. Current gate state

- Account currency: **USD — OWNER-CONFIRMED**.
- DEMO / REAL account separation: **REQUIRED**.
- Reported DEMO ~$3,000 and REAL ~$100: **DYNAMIC EXAMPLES; NOT RISK BUDGETS**.
- Owner read-only scope: **CONFIRMED IN CONVERSATION**.
- Formal authenticated A-04 record: **ABSENT / NOT ISSUED**.
- Live account reads: **NOT ENABLED**.
- Numeric hybrid risk policy: **NOT APPROVED**.
- Risk path: **BLOCKED**.
- DEMO order execution: **NOT AUTHORIZED**.
- LIVE / CONTEST: **FORBIDDEN**.

This proposal records the intended scope; it is not itself an authorization record or execution permission.
