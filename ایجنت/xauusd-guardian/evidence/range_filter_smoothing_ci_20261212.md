# D-059 CI evidence — range-filter smoothing

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Branch: `work/guardian-indicator-port-phase11-accepted-20261210`
- Exact tested commit: `a9de1e9045cf1b84620e676aa9ba9ad40779399e`
- Workflow: [guardian-ci run 49013730653](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49013730653)
- Job: `150758831565` (Windows `windows-latest`)
- Workflow requested Python `3.11`; runner log identifies Python `3.11.9` x64.
- Dependency installation: SUCCESS.
- Tests: SUCCESS; command `python -m pytest -q -x --durations=20`; progress reached 100%. The job log did not expose pytest's final numeric summary, so an exact test count is intentionally not claimed.
- Compile: SUCCESS; command `python -m compileall -q src scripts tests`.
- Overall job conclusion: SUCCESS.

## Limits

- This verifies the exact candidate with the repository's Windows Python 3.11 CI job, not the owner's exact Python 3.11.8 environment.
- No independent Inspector was run.
- No production signal/backtest integration or trading capability was added.
- This evidence does not accept the indicator port or close the remaining Pine/lookahead divergences.
