# 02 — Core Engine Verification

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- Verdict: `PASS_WITH_BLOCKERS` for synthetic research engineering; `REFERENCE_BACKTEST=BLOCKED` for real data.

## Verified components

- CSV/TSV loading: required/duplicate headers, exact row widths, numeric and finite values, blank-line handling, timezone errors, and chronological/OHLC validation.
- Batch and streaming long-only next-bar execution: identical trade ledgers, equity curves, and metrics on the committed fixture and fractional-price regression data.
- Accounting: trade PnL is rounded once and that same value is used for equity; strict JSON converts non-finite metrics to `null`.
- Outputs: trades CSV, summary JSON, manifest JSON, input/output SHA-256, cost labels, and provisional/verified profile distinction.
- UI: existing research endpoints retained; Host, JSON content type, HTML escaping, trend type, and run limits are validated. No order endpoint exists.

## Executed evidence

- `python scripts/quality.py`: 155 tests, 0 failures/errors/skips, 86.55% recursive coverage, PASS; empty/skipped runs are rejected by the gate.
- `PYTHONPATH=src python -m unittest discover -s tests -t .`: 155 tests, PASS.
- `scripts/check_parity.py` passed for `ma_5_20`, `ma_10_50`, `ma_20_100`, `ma_50_200`, and `ma_100_400` on `tests/fixtures/synthetic_500.csv`.
- Cost-aware memory/stream end-to-end comparison: byte-identical `trades.csv` and `summary.json`; 17 synthetic trades. Metrics are negative (`net_pnl=-5.678586`, `profit_factor=0.7459707095713262`) and are not a profitability claim.
- See `verification/end_to_end.json`, `verification/performance.json`, and command logs.

## Explicit limitations

SQLite ingestion, a forming-bar API, the full Phase 6 risk/execution simulator, and independent real-data backtesting are not implemented in this snapshot. They are not represented as complete. No MT5 connection, order submission, demo activation, or live execution was performed.
