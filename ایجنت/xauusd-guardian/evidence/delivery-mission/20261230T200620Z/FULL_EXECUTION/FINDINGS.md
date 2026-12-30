# FINDINGS — full-stage disposition (Stages 0–14)

| Stage | Disposition | Basis |
|---|---|---|
| 0 Reconnaissance | COMPLETED (evidence runs 194045Z/195739Z) | live matrices, manifests verified again this turn |
| 1 Canonical | BLOCKED | technical line known (409a5fcf27b1a8a85daa4afb06948aca9e4937a8); freeze/import needs the 3 owner decisions; branch fixed by session |
| 2 Architecture | COMPLETED (static + module matrix) | ARCHITECTURE_AS_BUILT + MODULE_COMPLETENESS_MATRIX (783 blobs, 21 categories) |
| 3 Security F1–F8/F5 | EXECUTED (exploratory, Linux) / acceptance BLOCKED | candidate kill-switch etc.: targeted tests exit 0; worker collection ERROR on Linux (Windows-guarded symbol); trusted exact-target proof still absent |
| 4 Trusted Inspector | BLOCKED | `inspector_pass()=False` by design; no signed attestation verifier; negative matrix NOT_RUN on trusted runner |
| 5 PR reconciliation | COMPLETED (decisions) | OVERLAP_MATRIX + INTEGRATION_DECISION + PR40_DELTA; no merge executed (authority) |
| 6 Ledger/persistence | BLOCKED | two ledger models unintegrated (structural compare); invariants not executed at exact target env |
| 7 Data/timezone/broker | BLOCKED | only synthetic fixture dataset; broker_spec dated 2026-12-04 but instantaneous +2h only, sessions MQL5-only |
| 8 Backtest | BLOCKED | no valid data; DSR 0.0071 preserved; no fabricated run |
| 9 ML-012 | NOT_VERIFIED | exactly 3 ML-related candidate paths; no run fabricated |
| 10 Product gaps | NOT_VERIFIED | 10-area table; all foundation/partial/design |
| 11 Offline ops | NOT_VERIFIED | target-env scenarios NOT_RUN (exploratory Linux unit tests ≠ operational scenarios) |
| 12 Clean checkout/CI | EXECUTED (Linux, both lines) / target BLOCKED | counts in TEST_RESULTS.md; Windows/Python 3.11.8 exact-head still NOT_RUN |
| 13 Docs/evidence | BLOCKED | mirrors 52/52 VERIFIED on candidate; mission evidence untracked (BLOCKED_FOR_PUBLICATION) |
| 14 D1 verdict | BLOCKED | FINAL below |

New defect found by execution: DEF-EXEC-01 — `firewall/launcher.py` unconditionally imports `PROCESS_INFORMATION`, defined only under the Windows guard in `worker_security.py`; `test_firewall_worker.py` collection fails on Linux (exit 2). On the Windows target it may import fine; either way it is now recorded with exact file:line evidence and must be dispositioned in Stage 3 fix planning on the frozen candidate (not fixed here: candidate is not this session branch, and mission forbids guessing fixes without freeze).
