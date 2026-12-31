# D-072 — Opening-gap event ordering in Backtest

Status: IMPLEMENTATION CANDIDATE / LOCAL FOCUSED TESTS PASS / EXACT-HEAD CI PENDING

## Frozen input

- Repository: \`nafeZ1361/ketabkhane-ai-xauusd\`
- Project: \`ایجنت/xauusd-guardian/\`
- PR: #48
- D-072 base HEAD: \`cb5b1bf577243f6d2732d1cd40fa913edfce90b5\`
- D-072 patch SHA-256: \`fe9761a4ac6ed4a56c530bf5b519433ecd0fd66fbc81d148f5c1cc9a0282bbc6\`

## Finding

The OHLC stop/target resolver checked the candle's entire stop-side range before checking whether the opening price had already gapped through take-profit. This incorrectly allowed a later low/high excursion to override an opening event whose order was already known.

## Remediation

- Long: opening gap through stop first; opening gap through target second; then inspect low for stop and high for target.
- Short: opening gap through stop first; opening gap through target second; then inspect high for stop and low for target.
- Preserve conservative stop-first selection when both levels are touched after an opening price between the levels.

## Regression tests

- Long opening gap through target, followed by later stop-side low.
- Short opening gap through target, followed by later stop-side high.

Both assert TAKE_PROFIT and an exit fill at the opening price adjusted for adverse slippage.

## Local verification

Environment: Linux x86_64, CPython 3.13.5, pytest 9.0.2.

\`\`\`text
PYTHONPATH=src python -m pytest -q tests/unit/test_backtest.py
31 passed, exit code 0

PYTHONPATH=src python -m compileall -q src scripts tests
exit code: 0
\`\`\`

## Remaining verification

- Full Guardian suite on exact post-D-072 HEAD: PENDING.
- Windows / CPython 3.11.8 CI on exact post-D-072 HEAD: PENDING.
- Independent review: PENDING.
- Market-data provenance, timezone validation, profitability, DEMO/LIVE readiness: NOT ESTABLISHED.

No MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change. \`EXECUTION_AUTHORITY = NONE\`.
