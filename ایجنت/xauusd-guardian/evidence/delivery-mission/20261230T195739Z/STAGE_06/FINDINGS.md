# STAGE_06 — Ledger / Persistence

- Verdict: `BLOCKED`
- Candidate: `409a5fcf27b1a8a85daa4afb06948aca9e4937a8` (tree `ff075936de58aeab848bf7f05fae55305b0effc2`)
- File/behavior comparison (structural, exact candidate):
  - Root line `validation/ledger.py`: JSONL append to `docs/evidence/a4_ledger.jsonl`; `append()` chains `prev_hash`→`record_hash=sha256(canonical_json)`; optional `path` injection; `count()`. Research-evidence ledger, no event identity/reconciliation semantics.
  - Guardian candidate `scripts/phase12_event_ledger.py` (344 lines): `TradeEvent`/`HistoryTrade`/`BrokerHistorySnapshot`/`LedgerResult`; `canonical_event_payload`, `event_sha256`, `verify_event_chain`, `history_snapshot_sha256`, `reconcile_closed_history`. Trade-event verification/reconciliation model.
  - Conclusion: two different ledger implementations/models, not integrated; no shared writer/reader contract proven.
- `PROJECT_STATE.md` @candidate: total durable-write-failure limitation remains explicit (DECISIONS_LOG tail D-070: "The total durable-write-failure limitation remains explicit"); historical WAL/migration evidence bound to older SHAs.
- PR #43 (`d338d4bf…`) remains the ledger-integrity delta, unmerged. Gate 6: BLOCKED (invariants not executed at exact HEAD).
- Fixes: none — read-only turn; no code/gate/threshold/migration/evidence edited.
- Independent review: NOT_VERIFIED (no Trusted Inspector; author ≠ reviewer).
- Next: owner answers the 3 CANONICAL_DECISION.md decisions; then execution on frozen exact-HEAD.
