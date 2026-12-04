# Phase 12 exposure reconciliation — engineering design

Status: **IMPLEMENTED AS A PURE OFFLINE RECONCILIATION CONTRACT — NOT AN EXECUTION GATE**

Implementation: `scripts/phase12_exposure_reconciliation.py`
Tests: `tests/unit/test_phase12_exposure_reconciliation.py`

## Purpose

The Phase 12 plan requires a restart-safe exposure model that can be reconciled with broker state. An internal Guardian ledger alone cannot prove broker exposure after restart, partial fills, manual intervention, missed events, or event loss.

This module therefore defines the minimum fail-closed comparison contract without opening an MT5 connection.

## Contract

A future execution path supplies:

- Guardian's expected open-position set, keyed by broker ticket;
- a broker-position snapshot supplied by a caller (capture provenance is not authenticated by this module);
- snapshot capture time and source marker;
- a SHA-256 digest over the canonical snapshot payload;
- the exact expected symbol.

The reconciler returns only:

- `STRUCTURALLY_RECONCILED`: exact ticket/symbol/side/lot equality within the requested server/mode/currency scope;
- `DENY`: stale, malformed, unverifiable, missing, unexpected, or divergent state.

It never creates, modifies, closes, or submits an order.

## Fail-closed rules

- stale snapshot → `SNAPSHOT_STALE`;
- future/invalid timestamp → `SNAPSHOT_TIME_INVALID`;
- non-broker source marker → `SNAPSHOT_SOURCE_UNVERIFIED`;
- digest mismatch → `SNAPSHOT_DIGEST_MISMATCH`;
- duplicate or malformed ticket → denial;
- missing broker ticket → `EXPOSURE_DIVERGENCE`;
- unexpected broker ticket → `EXPOSURE_DIVERGENCE`;
- changed side or lot size → `EXPOSURE_DIVERGENCE`;
- wrong symbol → `SYMBOL_MISMATCH`.

A reconciled result is **not** an execution authorization. It is one prerequisite for a future boundary decision.

## Explicit limitation

This contract validates the current open-position snapshot only. It does not yet prove closed-trade history reconciliation, partial-fill event sequencing, or restart continuity of the append-only event ledger. Those remain separate engineering gates.

## Provenance boundary

The `source` label and SHA-256 digest are caller-supplied data. The digest detects accidental or post-capture payload changes, but it does not prove that the payload came from Aron Markets, that the capture process was independent, or that the snapshot is complete. A separate trusted evidence-verification step must establish provenance before this result can ever be considered by an execution boundary. This module itself performs no broker connection or capture.

The snapshot is bound to the exact expected server, `DEMO` mode, account currency, and symbol. Invalid object shapes, duplicate tickets, unhashable/malformed position fields, invalid time values, and invalid age limits fail closed without propagating exceptions.

The result name `STRUCTURALLY_RECONCILED` is intentional: it describes a data comparison only, not broker authenticity, restart safety, or permission to trade.
