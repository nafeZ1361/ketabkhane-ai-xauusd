# Phase 12 monetary risk validator — engineering design

Status: **IMPLEMENTED AS A PURE CALCULATION PROTOTYPE — NOT AN ACCEPTED RISK CONTRACT — NOT AN EXECUTION GATE**

Implementation: `scripts/phase12_risk_contract.py`  
Tests: `tests/unit/test_phase12_risk_contract.py`  
Contract identifier: `phase12.risk.hybrid_equity_fixed_cap.v1`

## Purpose

Replace the unsafe assumption that a fixed lot size alone bounds loss with an explicit, fail-closed monetary-risk calculation. The module is deliberately offline and returns only `REVIEW_ONLY` or `DENY`. It never returns `PASS` or `ALLOW`, constructs an order, calls MT5, reads account financial fields, or connects to a broker.

## Required owner policy (no defaults)

A future accepted policy must supply, at minimum:

- exact symbol, server, and account currency;
- maximum lots and maximum stop distance;
- maximum equity-relative risk fraction, a fixed monetary per-trade ceiling, and maximum cumulative window loss;
- maximum gap and slippage reserves;
- maximum spread and transaction-cost reserve;
- maximum concurrent positions;
- maximum age of the captured symbol metadata.

The module has no production numeric defaults. Invalid, missing, non-finite, zero/negative where prohibited, or unaccepted policy values deny.

## Calculation

The module derives the monetary value of one point per lot from a captured symbol specification:

`value_per_point_per_lot = tick_value_per_lot × point_size ÷ tick_size`

The approved per-trade ceiling is the lower of the equity-relative budget and the fixed monetary ceiling:\n\n`effective_trade_loss_cap = min(equity_snapshot × approved_risk_fraction, approved_fixed_max_trade_loss)`\n\nThe equity snapshot is an explicit input supplied by a future separately authorized single-use A-04 read; this offline prototype does not obtain it. The caller must label its provenance `A04_AUTHORIZED_SINGLE_READ`, provide a capture timestamp, and satisfy the same configured freshness window as the symbol evidence. Cached, future-dated, stale, or differently sourced equity is denied. It then calculates a conservative planned loss:

`planned_loss = lots × (stop_points + spread_points + gap_reserve_points + slippage_reserve_points) × value_per_point_per_lot + commission_and_swap_reserve`

The calculation is denied if planned loss exceeds the effective per-trade cap or the cumulative window-loss cap. Equity and all monetary inputs must use the exact policy account currency; no FX conversion is attempted. The raw equity value is an ephemeral calculation input and must not be persisted by any future integration. Spread, volume minimum/maximum/step, symbol/server/currency identity, metadata age, and concurrency are checked before returning a review-only result.

## Evidence and trust limitations

- The symbol evidence object is a data envelope, not cryptographic proof that a broker supplied it. Its referenced artifact and digest must be independently retrieved, hashed and checked by the Inspector before any future use.
- Tick value must be in the policy's account currency. The module does not perform currency conversion; a mismatch denies.
- A valid record digest is tamper evidence, not proof of human identity. The module checks the risk-authorization record's integrity, phase, type, decision, scope, policy id and exact policy digest. The repository gate must still verify the complete approval chain and independent Inspector report.
- The current implementation does not reconcile the internal exposure/closed-trade ledger with broker positions, partial fills, closed history, manual intervention, restarts or missing events. Therefore it cannot authorize execution.
- A stop-loss price is not a guaranteed fill price. Gap and slippage reserves are explicit policy inputs, not guarantees against unlimited market gaps. The owner must decide the reserve model and accept the residual risk.

## Required next engineering gates

1. Define and approve the risk fraction, fixed per-trade monetary ceiling, and cumulative window-loss limit; until then the production policy is absent and all real requests remain denied.
2. Build an independently auditable, restart-safe exposure ledger and a read-only reconciliation evidence format. No broker connection is part of this implementation.
3. Prove metadata provenance and exact XAUUSD. economics from an authorized evidence source. No values are inferred from contract size alone.
4. Add boundary integration only after the risk policy and reconciliation model are accepted; preserve the boundary's v2 approval-record model.
5. Add mutation tests for every denial and run the complete suite plus a fresh independent Inspector on the exact candidate SHA.

## Non-authorization statement

This engineering prototype does not accept Path B, grant A-04/A-05, make A-09 usable, create a Phase 12 risk or execution authorization, clear the repository gate, or permit DEMO/LIVE/CONTEST activity. Phase 12 remains BLOCKED.

## Test coverage added

Synthetic unit fixtures exercise both branches of the hybrid cap (equity-relative cap binding and fixed monetary ceiling binding); these fixture values are test data only and are not production recommendations or owner-approved limits. The unit suite also covers policy-record digest tampering, wrong decision, expiry and window scope, single-use semantics, symbol/server/currency mismatch, unverified/stale/future metadata, invalid tick economics, broker volume step/range, stop/spread/gap/slippage/cost caps, per-trade and cumulative window-loss caps, concurrency, malformed numeric types, and NaN. These tests are part of the independent Inspector's focused test command. They are **not yet claimed as passing** until a fresh CI and Inspector run completes on the exact final candidate SHA.

The request explicitly tags both commission/swap reserve and cumulative window loss with a currency code. Either must exactly match the policy account currency; the validator performs no FX conversion and denies mismatches.
