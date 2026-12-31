# COMMANDS_AND_RESULTS

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | live `gh api` branches/pulls/runs re-query | 0 | reference heads unchanged; PR matrix refreshed |
| 2 | previous-run manifest re-verification | 0 | 18 OK, 0 BAD |
| 3 | candidate tree recursive fetch (`ff075936…`, 783 blobs, not truncated) | 0 | dataset/ML/mirror inventories below |
| 4 | candidate doc reads via contents API (AGENTS, README, HANDOFF/00, PHASE12 contract, REPOSITORY_AUDIT_2026-12-29, PROJECT_STATE, DECISIONS_LOG tail, GAP_AUDIT inventory) | 0 | headings/excerpts recorded |
| 5 | local reads (`validation/ledger.py`, dataset find, `python --version`, `uname`) | 0 | root ledger JSONL/hash-chain; only `tests/fixtures/synthetic_500.csv` found |
| 6 | candidate exact-HEAD test execution | NOT_RUN | candidate source absent on active branch; target Windows/Python 3.11.8 unavailable |
