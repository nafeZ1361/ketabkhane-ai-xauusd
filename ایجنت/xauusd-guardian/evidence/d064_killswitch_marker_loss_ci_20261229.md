# D-064 Kill-switch marker-loss hardening — CI evidence

- Date: 2026-12-29
- Candidate branch: `delivery/guardian-audit-20261229`
- Exact tested commit: `0e8cc753cde8b79cb4af76d968d346a270e5f7b8`
- Workflow: `guardian-ci`
- Workflow run: `52581419418`
- Job: `162699039347`
- Runtime: Windows `windows-latest`, CPython `3.11.8` x64
- Test command: `python -m pytest -q -x --durations=20`
- Test result: **1262 passed, 0 failed, 0 skipped**. The retained workflow log contains 1,262 pytest progress dots through 100%; no failure/skip markers were present.
- Compile command: `python -m compileall -q src scripts tests`
- Compile result: **SUCCESS**, exit code 0.
- Overall workflow result: **SUCCESS**.

## Scope verified

- A missing kill-switch marker no longer allows a standalone canonical `CLEAR` record to be trusted.
- A standalone canonical `ACTIVE` record remains denying.
- Added regression: after a valid ACTIVE→CLEAR recovery, delete only the marker and read through a fresh `KillSwitchStore`; both `read().active` and `is_active()` must return true.
- The patch is the narrowly selected F5 behavior from PR #40; no unrelated PR #40 branch changes were merged or cherry-picked.

## Qualification

This is Windows/Python 3.11.8 CI evidence for the exact implementation candidate. It is **not** independent trusted F5 Inspector acceptance, proof of global fail-closed behavior under total storage failure, phase acceptance, market-data validation, profitability evidence, or execution authorization. `EXECUTION_AUTHORITY = NONE`; no MT5, account, DEMO, or LIVE activity was performed. No merge to `main` occurred.
