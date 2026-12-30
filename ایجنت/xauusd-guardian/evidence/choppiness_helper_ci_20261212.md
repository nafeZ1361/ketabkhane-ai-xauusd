# Choppiness Index helper — exact-head Guardian CI evidence

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Branch: `work/guardian-indicator-port-phase11-accepted-20261210`
- Exact tested commit: `b347603a043da515e8d7ef8ca75f7ed2e30654fb`
- Workflow: [guardian-ci run 49020851267](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49020851267)
- Job ID: `150781875204`
- Runner: Windows `windows-latest`
- Python: CPython `3.11.9` x64
- Dependency installation: SUCCESS
- Tests: SUCCESS
- Numeric pytest summary: not exposed in retained PowerShell log; no exact test count claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`)
- Overall job: SUCCESS

## Test-oracle correction

- Initial run: [49020787514](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49020787514) failed because the fixture incorrectly assumed the rolling true-range sum equaled the candle high-low range.
- Corrected expected value: approximately `11.3928402445` for the rising fixture.
- Production implementation was unchanged.

## Limits

- Not the required owner-local Python 3.11.8 run.
- No TradingView/Pine runtime differential validation.
- No independent Inspector acceptance.
- No production SignalService/backtest integration.
- No MT5, account, DEMO, LIVE, or order access.
