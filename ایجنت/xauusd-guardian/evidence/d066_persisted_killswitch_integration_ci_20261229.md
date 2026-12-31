# D-066/D-067 Persisted kill-switch integration boundary — CI evidence

- Date: 2026-12-29
- Candidate branch: `delivery/guardian-audit-20261229`
- Exact tested commit: `fb2f11d1b4460685a58c90eaef4d3163279d7695`
- Workflow: `guardian-ci`
- Workflow run: `52582537594`
- Job: `162702915382`
- Runtime: Windows `windows-latest`, CPython `3.11.8` x64
- Test command: `python -m pytest -q -x --durations=20`
- Test result: **1265 passed, 0 failed, 0 skipped**. The retained workflow log contains 1,265 pytest progress dots through 100%; no failure/skip markers were present.
- Compile command: `python -m compileall -q src scripts tests`
- Compile result: **SUCCESS**, exit code 0.
- Overall workflow result: **SUCCESS**.

## Scope verified

- `IntegrationRequest` now carries a `KillSwitchStore`, not a caller-supplied `KillSwitchState`.
- `INTEGRATION_SCHEMA_VERSION` is 2 to reflect the request-contract change.
- `run_integration` reads the persisted store state on entry and requires the expected generation.
- After the backtest computation, the integration re-reads the store and returns `BLOCKED` if the state changed or became active.
- Regression tests reject a caller-constructed CLEAR state, detect an activation after request construction, and detect activation during backtest computation.
- ACTIVE is the dominant deny reason; a CLEAR state with a stale expected generation remains blocked as `KILL_SWITCH_GENERATION_MISMATCH`.

## Qualification

This is Windows/Python 3.11.8 CI evidence for the integration-boundary candidate. It is **not** Phase 8 re-acceptance, independent F5/Phase 12 Inspector acceptance, a distributed execution lock, proof of global fail-closed behavior under total storage failure, market-data validation, profitability evidence, or execution authorization. `EXECUTION_AUTHORITY = NONE`; no MT5, account, DEMO, or LIVE activity was performed. No merge to `main` occurred.
