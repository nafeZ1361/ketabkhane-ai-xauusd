# D-059 regression coverage hardening — CI evidence

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Branch: `work/guardian-indicator-port-phase11-accepted-20261210`
- Exact tested commit: `28de7dc5befcb80cbb8768c4cc7a9241d22314a0`
- Workflow: [guardian-ci run 49015476429](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49015476429)
- Job: `150764461322`
- Runner: Windows `windows-latest`
- Python: 3.11.9 x64 (workflow setup requests 3.11)
- Dependency installation: SUCCESS
- Tests: SUCCESS; pytest progress reached 100%. The job log does not contain a numeric pytest summary, so no exact test count is asserted.
- Compile: SUCCESS; `python -m compileall -q src scripts tests`
- Overall job: SUCCESS

## Limits

- This CI run validates the exact test-hardening commit above, not the owner-required local Python 3.11.8 environment.
- No independent Inspector PASS is claimed.
- No production SignalService/backtest integration, account read, MT5 operation, order, DEMO or LIVE capability was introduced.
- The test suite pins expected Python helper outputs. It is not a TradingView/Pine runtime differential test.
