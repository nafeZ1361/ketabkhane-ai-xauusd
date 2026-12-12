# CCI helper — exact-head Guardian CI evidence

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Branch: `work/guardian-indicator-port-phase11-accepted-20261210`
- Exact tested commit: `95f35990813971c313b1ea8ee1928cee637fa1d4`
- Workflow: [guardian-ci run 49018830178](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49018830178)
- Job ID: `150775295951`
- Runner: Windows `windows-latest`
- Python setup: workflow requested CPython `3.11`; exact patch version is not available in retained logs.
- Dependency installation: SUCCESS
- Tests: SUCCESS
- Numeric pytest summary: not exposed in retained PowerShell log; no test count claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`)
- Overall job: SUCCESS

## Limits

- Not the required owner-local Python 3.11.8 run.
- No TradingView/Pine runtime differential validation.
- No independent Inspector acceptance.
- No production SignalService/backtest integration.
- No MT5, account, DEMO, LIVE, or order access.
