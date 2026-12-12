# ROC helper — exact-head Guardian CI evidence

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Branch: `work/guardian-indicator-port-phase11-accepted-20261210`
- Exact tested commit: `32cd5c7564f1c00093afae9cc4bad0aa81fd2953`
- Workflow: https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49017385155
- Job ID: `150770614824`
- Runner: Windows `windows-latest`
- Python: CPython `3.11.9` x64
- Dependency installation: SUCCESS
- Full pytest step: SUCCESS; progress reached 100%.
- Numeric pytest summary: not present in retained log; no exact test count claimed.
- Compile step: SUCCESS (`python -m compileall -q src scripts tests`)
- Overall job: SUCCESS

## Scope and limitations

- Not the required owner-local Python 3.11.8 run.
- Not TradingView/Pine runtime differential validation.
- Not independent Inspector acceptance.
- Not production SignalService or backtest integration.
- No MT5, account, DEMO, LIVE, or order access.
