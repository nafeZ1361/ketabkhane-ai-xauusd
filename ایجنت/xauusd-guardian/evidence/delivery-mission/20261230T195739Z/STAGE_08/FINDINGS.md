# STAGE_08 — Backtest

- Verdict: `BLOCKED`
- Candidate: `409a5fcf27b1a8a85daa4afb06948aca9e4937a8` (tree `ff075936de58aeab848bf7f05fae55305b0effc2`)
- Without provenance-valid data (Stage 7), reference backtest acceptance is prohibited → BLOCKED.
- Root evidence preserved unchanged: `a3_stats.json` n_trials=23, DSR=0.007103 < 0.95 (FAIL), PBO=0.728571; no in-repo code recomputes these numbers.
- No synthetic/backtest run produced; no threshold/prereg/window changed.
- Fixes: none — read-only turn; no code/gate/threshold/migration/evidence edited.
- Independent review: NOT_VERIFIED (no Trusted Inspector; author ≠ reviewer).
- Next: owner answers the 3 CANONICAL_DECISION.md decisions; then execution on frozen exact-HEAD.
