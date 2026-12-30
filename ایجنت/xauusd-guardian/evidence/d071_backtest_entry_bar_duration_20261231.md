# D-071 — Backtest entry-candle and holding-duration remediation

Status: IMPLEMENTATION CANDIDATE / LOCAL FOCUSED TESTS PASS / EXACT-HEAD CI PENDING

## Frozen input

- Repository: \`nafeZ1361/ketabkhane-ai-xauusd\`
- Project: \`ایجنت/xauusd-guardian/\`
- PR: #48
- Pre-remediation HEAD: \`b9272dd3d8f6496ccd1a8dfae189fce67d52464f\`
- Source blob before change: \`32634425aec945595c2cbb249ed8b5bf3aa58ebf\`
- Test blob before change: \`537fb51412dc1489cfe9d089a0f206bef7435bcf\`

## Defects

1. The sequential backtest filled entries at the next candle open but skipped stop/target processing for that entire entry candle. A gap through the stop at the open, or a stop touch later in that candle, could be ignored.
2. \`close_position\` supplied the position's entry index to \`record_exit\` for opposite-signal and end-of-data exits. Consequently, \`bars_held\` could be zero for trades held across multiple candles.

## Remediation

- Include the entry candle in stop/target handling (\`index >= entry_index\`).
- Pass the actual exit candle index into \`record_exit\`.
- Opposite-signal close uses the next candle index (\`index + 1\`).
- End-of-data close uses the last candle index (\`len(bars) - 1\`).
- Preserve conservative stop-first resolution when an OHLC candle touches both levels.

## Regression tests

Five tests added:
- Long entry candle opens through the stop.
- Long entry candle touches the stop after its open.
- Short entry candle opens through the stop.
- Opposite-signal exit records the elapsed candle-index difference.
- End-of-data exit records the elapsed candle-index difference.

## Reproducible local verification

Environment: Linux x86_64 container, CPython 3.13.5, pytest 9.0.2.

The patch was applied to a fresh scratch tree assembled from the exact pre-remediation source and test blobs above.

Commands and results:

\`\`\`text
PYTHONPATH=src python -m pytest -q tests/unit/test_backtest.py
29 passed in 0.57s
exit code: 0

PYTHONPATH=src python -m compileall -q src scripts tests
exit code: 0
\`\`\`

Patch SHA-256: \`b50ef87ad562bd518f3a6cd683f7f9b5c17b8d022a8056b514df657d607215f1\`.

## Remaining verification

- Full Guardian suite on exact post-change HEAD: NOT_RUN.
- Windows / CPython 3.11.8 CI on exact post-change HEAD: PENDING.
- Independent Inspector review: NOT_VERIFIED.
- Market-data provenance, timezone validation, profitability, DEMO/LIVE readiness: NOT_ESTABLISHED.

No MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change occurred. \`EXECUTION_AUTHORITY = NONE\`.
