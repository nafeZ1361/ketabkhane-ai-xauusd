# Phase 12 append-only event ledger and closed-history reconciliation

Status: **IMPLEMENTED AS A PURE OFFLINE EVIDENCE CONTRACT — NOT AN EXECUTION GATE**

Implementation: `scripts/phase12_event_ledger.py`  
Tests: `tests/unit/test_phase12_event_ledger.py`

The contract provides two independent controls:

1. **Append-only event chain:** every event carries the digest of the immediately preceding event and its own canonical SHA-256 digest. Missing, duplicate, modified, reordered, or malformed events fail closed.
2. **Closed-history reconciliation:** closed `CLOSED` events are compared with an independently captured broker closed-history snapshot. Missing tickets, unexpected tickets, changed side/lots/timestamps, stale snapshots, wrong source, or digest tampering deny reconciliation.

This module does not connect to MT5 and does not read balance, equity, margin, profit, credentials, or account identifiers. It never creates or submits orders.

### Restart boundary

The event chain is restart-safe only when the persisted event sequence and its last digest are restored and verified before accepting a new event. A future execution implementation must refuse continuation if the last persisted digest, event order, or broker snapshot cannot be verified.

### Explicit limitations

This contract does not prove:
- broker-side event completeness between snapshots;
- partial-fill sequencing beyond the event fields supplied;
- economic correctness of closed-trade profit/cost fields;
- account identity;
- live broker connectivity.

Those remain evidence requirements before any DEMO execution.
