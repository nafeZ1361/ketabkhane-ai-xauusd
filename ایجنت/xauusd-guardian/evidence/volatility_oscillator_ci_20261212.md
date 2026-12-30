# Volatility Oscillator helper — exact-head Guardian CI evidence

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Branch: `work/guardian-indicator-port-phase11-accepted-20261210`
- Exact tested commit: `dd12b0dc472286ca485384f80af891bdac052b3d`
- Workflow: [guardian-ci run 49021144186](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49021144186)
- Job ID: `150782805485`
- Runner: Windows `windows-latest`
- Python: CPython `3.11.9` x64
- Dependency installation: SUCCESS
- Tests: SUCCESS
- Numeric pytest summary: not exposed in retained PowerShell log; no exact test count claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`)
- Overall job: SUCCESS

## Limits

- Not the required owner-local Python 3.11.8 run.
- No TradingView/Pine runtime differential validation.
- No independent Inspector acceptance.
- No production SignalService/backtest integration.
- No MT5, account, DEMO, LIVE, or order access.
