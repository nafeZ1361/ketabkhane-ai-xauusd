# Exact-head commands extracted from candidate `.github/workflows/guardian-ci.yml`

Workflow sets up Python `3.11.8`, then:
1. `python -m pip install -r requirements.lock`
2. PowerShell `Start-Process python -m pytest -q -x --durations=20` (180s cap with diagnostics dump) — Windows runner semantics
3. `python -m compileall -q src scripts tests`

Status in this sandbox: NOT_RUN for candidate — sandbox is Linux/Python 3.11.2, no Windows runner, candidate source not on active branch. These are the exact commands to run on the frozen candidate in Stage 12 (plus preflight/gate commands from candidate README/CI at execution time). Linux results must not be substituted.
