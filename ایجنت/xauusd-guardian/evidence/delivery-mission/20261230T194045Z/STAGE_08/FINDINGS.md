# STAGE_08 — Backtest and research integrity

- Verdict: `BLOCKED`
- Candidate identity: branch `docs/guardian-master-delivery-mission-20261230`, commit `409a5fcf27b1a8a85daa4afb06948aca9e4937a8`, tree `ff075936de58aeab848bf7f05fae55305b0effc2`, parent `973901e653ed38ff7ea4f11f47eddd97b25d6ddd`
- Scope: root research line evidence (`docs/evidence/a3_stats.json`: n_trials=23, DSR=0.007103<0.95, PBO=0.728571 — no in-repo code recomputes these) and candidate Phase 6 (historical ACCEPTED at target `1f9db03c…`, workflow `46286994967`). Findings: B-01 reference backtest without provenance-valid data cannot be accepted (Gate 7 dependency). B-02 synthetic-fixture software tests are permitted but were NOT_RUN on candidate; synthetic output is never market evidence. B-03 no threshold/prereg/window altered; negative results preserved.
- Changes: None. Read-only stage; no code, gate, threshold, pin or migration changed.
- Tests: NOT_RUN — see COMMANDS_AND_RESULTS rows 6; no candidate execution possible under current authority/runtime.
- Independent review: `NOT_VERIFIED` — no Trusted Inspector exists for this package; author is not the reviewer.
- Residual risk: historical acceptances remain bound to their original SHAs and are NOT generalized to this candidate.
- Gate decision: `BLOCKED` — dependent stages remain blocked; independent documentation work may continue.
- Next task: Owner decisions in CANONICAL_DECISION.md (SHA confirm + branch-import authorization + typo-path disposition), then re-execute on frozen candidate.
