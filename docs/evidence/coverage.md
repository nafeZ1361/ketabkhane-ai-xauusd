# Coverage report (line coverage, stdlib tracer)

## Verified CI snapshot

- PR: #44, branch `arena/32cb9841-ketabkhane-ai-xauusd`
- PR head SHA: `678370e670a9fd6c8d8879ccf9ae7e0c0c780445`
- GitHub Actions run: `52136485703` (test matrix); drift sentinel is rerun after this documentation refresh.
- Linux Python 3.10: 198 passed, 0 skipped; coverage 95.58%.
- Linux Python 3.11: 198 passed, 0 skipped; coverage 95.58%.
- Linux Python 3.12: 198 passed, 0 skipped; coverage 95.61%.
- Windows Python 3.11: 197 passed, 1 intentional platform-specific skip; coverage 95.58%.
- Every matrix entry collected 198 tests, had 0 failures and 0 errors, and passed the project's 80% coverage threshold.
- The only remaining skip is intentional: `tests/test_regressions_tooling.py:24`, "guard only applies off Windows". The historical Git-blob test runs in all environments because CI fetches its pinned ancestor commit.

## Linux Python 3.12 module coverage

| module | covered | statements | missing lines |
|---|---:|---:|---|
| __init__.py | 2 | 2 | |
| backtest.py | 74 | 74 | |
| cli.py | 84 | 88 | 45, 95, 96, 97 |
| costs.py | 88 | 90 | 58, 68 |
| fracdiff.py | 16 | 16 | |
| indicators/__init__.py | 4 | 4 | |
| indicators/catalog.py | 373 | 373 | |
| indicators/tv_indicators.py | 325 | 362 | 79, 85, 86, 98, 108, 132, 183, 184, 188, 189, 190, 192 |
| meta_labeling.py | 41 | 41 | |
| ml_engine/__init__.py | 4 | 4 | |
| ml_engine/feedback_loop.py | 116 | 123 | 65, 132, 133, 134, 135, 136, 137 |
| ml_engine/regime_tree.py | 101 | 117 | 82, 106, 129, 130, 131, 132, 133, 134, 135, 138, 139, 140 |
| regime.py | 18 | 19 | 11 |
| report.py | 55 | 55 | |
| schema.py | 107 | 107 | |
| strategies.py | 42 | 42 | |
| strategy_generator.py | 45 | 47 | 33, 57 |
| stream.py | 72 | 72 | |
| timezones.py | 48 | 49 | 58 |
| ui/__init__.py | 1 | 1 | |
| ui/__main__.py | 0 | 19 | 1, 3, 5, 7, 10, 11, 12, 13, 14, 15, 16, 17 |
| ui/server.py | 272 | 272 | |
| validation.py | 71 | 72 | 72 |
| **total** | **1959** | **2049** | |

- Linux Python 3.12 total coverage: 95.61%.
- Linux Python 3.10 and 3.11 total coverage: 95.58%.
- Windows Python 3.11 total coverage: 95.58%; `ui/server.py` is 272/272 executable lines (100%).
- UI regression coverage includes resolved-path escape, trend-window lower/upper bounds, and finished-run retention pruning.
- Threshold: 80%.
- Test suite: 198 collected; Linux 198 passed per runtime; Windows 197 passed and 1 intentional platform-specific skip; 0 failures and 0 errors.
- Additional platform validation: batch/stream parity PASS; hash pins PASS (2 VERIFIED, 0 BLOCKED, 0 mismatches); error ledger PASS (19 issues, 16 fixed/resolved, 3 open; 4 append-only resolutions); encoding guard PASS; repo hygiene PASS; legacy transfer check PASS.
