# Phase 12 append-only event ledger and closed-history reconciliation

Status: **IMPLEMENTED AS A PURE OFFLINE EVIDENCE CONTRACT — NOT AN EXECUTION GATE**

Implementation: `scripts/phase12_event_ledger.py`  
Tests: `tests/unit/test_phase12_event_ledger.py`

The contract provides two independent controls:

1. **Append-only event chain:** every event carries the digest of the immediately preceding event and its own canonical SHA-256 digest. The chain is checked against an externally persisted expected head digest; event order and OPENED/PARTIALLY_FILLED/MODIFIED/CLOSED ticket lifecycle are validated. PARTIALLY_FILLED events add incremental volume to an already-open ticket; the cumulative total must match the reconciled broker history. Missing, duplicate, reordered, or malformed events fail closed.
2. **Closed-history reconciliation:** closed `CLOSED` events are compared with a broker closed-history snapshot supplied by a caller (capture provenance is not authenticated by this module). Missing tickets, unexpected tickets, changed side/lots/timestamps, stale snapshots, wrong source, or digest tampering deny reconciliation.

This module does not connect to MT5 and does not read balance, equity, margin, profit, credentials, or account identifiers. It never creates or submits orders.

### Restart boundary

The event chain is restart-safe only when the persisted event sequence and its last digest are restored and verified before accepting a new event. A future execution implementation must refuse continuation if the last persisted digest, event order, or broker snapshot cannot be verified.

### Explicit limitations

This contract does not prove:
- broker-side event completeness between snapshots;
- broker-side partial-fill completeness beyond the event fields supplied;
- economic correctness of closed-trade profit/cost fields;
- account identity;
- live broker connectivity.

Those remain evidence requirements before any DEMO execution.

### Provenance boundary

The `source` label and SHA-256 digest are caller-supplied. The digest is tamper evidence only; it does not authenticate the broker, prove independent capture, or prove completeness. A separate trusted evidence verifier must establish provenance before any future execution-boundary integration. The result `STRUCTURALLY_RECONCILED` means only that the supplied data structures match.

### Ledger limitations

The current lifecycle contract supports OPENED → zero or more incremental PARTIALLY_FILLED events → optional MODIFIED → exact-volume CLOSED transitions. Partial closes, split broker tickets, netting/hedging conversion, and broker-side event completeness are not proven. The persisted expected head digest must be obtained from a trusted append-only checkpoint; a self-consistent chain without that external anchor is insufficient.
