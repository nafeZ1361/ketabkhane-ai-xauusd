# Post-CI and canonical-source reconciliation

Date: 2026-12-31
Repository: `nafeZ1361/ketabkhane-ai-xauusd`
Project: `ایجنت/xauusd-guardian/`
Branch: `arena/0facbec5-ketabkhane-ai-xauusd`
Exact tested HEAD: `d1b3264e6b30b4e93d9c560689adb54458a916f4`

## Exact-head verification

| Run | Event | Job | Result |
|---|---|---:|---|
| [52999359341](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/52999359341) | push | 164101379041 | SUCCESS |
| [52999370055](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/52999370055) | pull_request | 164101416068 | SUCCESS |

Both runs target the exact HEAD above. Runtime observed in the push job: Microsoft Windows Server 2025, CPython 3.11.8 x64.

The Guardian test step emitted:
`PYTEST_XML_SUMMARY tests=1277 failures=0 errors=0 skipped=0`

Compile step:
`python -m compileall -q src scripts tests` — SUCCESS.

The first JUnit summary implementation read attributes from the outer `testsuites` element and incorrectly printed zero. The defect was detected in run `52999007852`; commit `d1b3264e` now aggregates child `testsuite` elements. A synthetic parser check with two suites correctly aggregated 20 tests, 1 failure, 1 error and 2 skipped.

## Canonical source reconciliation

Reference candidate:
- Commit: `409a5fcf27b1a8a85daa4afb06948aca9e4937a8`
- Root tree: `ff075936de58aeab848bf7f05fae55305b0effc2`
- Guardian subtree: `c992f946cb8255648e62760f02809a6115741f8e`
- Parent: `973901e653ed38ff7ea4f11f47eddd97b25d6ddd`

PR #48 exact tested HEAD:
- Commit: `d1b3264e6b30b4e93d9c560689adb54458a916f4`
- Root tree: `8cc39a13fe23c8c991a50dc6b0ee72b3220bacae`
- Guardian subtree: `45bb32751eba3e4145a42f873c877b9ee8980965`

GitHub recursive tree responses for both Guardian subtrees reported `truncated=false`. Blob comparison:
- Canonical candidate blobs: 472
- PR #48 Guardian blobs: 683
- Candidate blobs missing from PR #48: 0
- Additional PR #48 evidence blobs: 211
- Changed candidate blobs: 7

All seven changed paths and their recorded reasons:
1. `DECISIONS_LOG.md` — append-only D-071 through D-075 records.
2. `PROJECT_STATE.md` — corresponding current-state updates.
3. `src/guardian/domain/backtest.py` — D-071 entry-bar/exit-index correction and D-072 opening-gap priority correction.
4. `tests/unit/test_backtest.py` — D-071/D-072 regression coverage.
5. `src/guardian/domain/market/broker_clock.py` — D-075 ambiguous/nonexistent DST wall-time rejection.
6. `tests/unit/test_broker_clock.py` — D-075 transition regressions.
7. `src/guardian/firewall/worker_security.py` — DEF-EXEC-01 POSIX importability stubs, recorded in materialization commit `9cf650f35c3de1811b7f75710986b33d8040d9c8`.

This verifies that no canonical candidate blob was lost during materialization and that the seven modifications are identifiable. It does **not** claim that the PR branch preserves the candidate as a Git ancestor; the source was materialized onto the session branch. The candidate commit and its parent remain explicitly recorded above.

## Review state

The two outdated PR #48 Backtest review threads were resolved after confirming the D-071/D-072 fixes and exact-head Windows CI:
- P1: `PRRT_kwDOVK59lc7KndjN`
- P2: `PRRT_kwDOVK59lc7KndjT`

## D1 disposition

- D1-07 exact-head full suite: PASS.
- D1-08 compileall: PASS; remaining static/preflight evidence: NOT_VERIFIED.
- D1-09 clean-checkout reproducibility: PASS for the exact GitHub Actions checkout.
- D1-13 GitHub publication/retrievability: PASS for the candidate/evidence paths on PR #48.
- D1-01 source materialization: blob provenance verified; direct ancestry remains qualified.
- D1-03, D1-05, D1-06 and other remaining criteria are not promoted to PASS by these CI results.

Final D1 verdict remains **BLOCKED / NOT ACCEPTED**. The Trusted Inspector trust boundary and signed-attestation verifier remain unresolved. No merge to `main`, MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change occurred. `EXECUTION_AUTHORITY = NONE`.
