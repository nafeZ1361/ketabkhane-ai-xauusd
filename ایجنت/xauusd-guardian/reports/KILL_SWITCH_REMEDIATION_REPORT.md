# Kill Switch Remediation Report

**Branch:** `delivery/guardian-audit-20261229`  
**Baseline HEAD before this remediation:** `69b5b2ae2ed574f667182928f95b167de6496fb4`  
**Scope:** F5 persistent Kill Switch activation protocol and Phase 8 integration denial test.

## Finding reproduced

Starting from a valid persisted `CLEAR` state, the previous implementation attempted to atomically replace an existing `CLEAR` marker with `ACTIVE`. When `os.replace()` failed and the canonical ACTIVE fallback also failed, both persisted files remained a matching `CLEAR` pair. A newly constructed `KillSwitchStore` therefore returned `CLEAR`, despite `activate()` raising an error.

The reproduction was run against the baseline source in an isolated Python package. Observed result: `activation` raised `KillSwitchError`, canonical record remained `CLEAR`, marker remained `CLEAR`, and a fresh store returned `CLEAR`.

## Remediation

Before atomically replacing an existing marker during activation, the implementation now truncates and fsyncs that marker, then fsyncs its parent directory. A reader observing the empty/malformed marker fails closed as ACTIVE. The subsequent atomic replacement writes the canonical ACTIVE marker. If replacement fails, the old valid CLEAR marker can no longer remain trusted.

The fallback remains a secondary path. If invalidating the marker itself fails before any durable mutation and the canonical fallback also cannot be written, the storage medium has refused every available durable transition. No software-only protocol can guarantee a persistent state change under total write failure; the current process remains latched active and the operation must stop. This is explicitly treated as an operational stop, not as a successful durable activation.

## Verification

- Baseline Kill Switch tests before patch: **24 passed**.
- Kill Switch tests after patch, including the combined marker-replacement + fallback failure regression: **25 passed** in an isolated package using the exact branch source and test module.
- Independent reproduction after patch: activation still raises on the injected dual failure, but the marker is empty/invalid and a fresh store reads **ACTIVE**.
- Added Phase 8 regression test requiring ACTIVE Kill Switch state to block before `run_backtest` is called. Full integration test execution remains pending full-project CI.

## Status

- Kill Switch local regression suite: **PASS (25/25, isolated package)**.
- Full Guardian suite / Python 3.11.8 Windows run: **NOT_VERIFIED**.
- Integration regression test: **ADDED, CI PENDING**.
- Reference backtest, timezone/data validation, profitability, DEMO/LIVE authorization: **BLOCKED / NOT AUTHORIZED**.

`EXECUTION_AUTHORITY = NONE`. No MT5 connection, account read, order function, DEMO/LIVE execution, merge to `main`, or data/threshold modification was performed.


## Exact-head Guardian CI follow-up

- Tested commit: `957bfca734d3bcd3573c9a02695972d4ea9667fe`.
- Workflow: [guardian-ci run 52603263785](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/52603263785), job `162774360675`.
- Runner: Windows Server 2025; CPython 3.11.8 x64.
- Tests step: **SUCCESS**. Compile step: **SUCCESS** (`python -m compileall -q src scripts tests`).
- The job log does not preserve the numeric pytest summary and the run emitted no artifacts. Exact full-suite test count is **NOT_VERIFIED**; no count is inferred from progress output.
- This is ordinary CI, not an independent F5 Inspector PASS. Phase 5/8 re-acceptance remains pending.
