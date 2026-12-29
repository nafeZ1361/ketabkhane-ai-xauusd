# Mission 23 — Next Execution Checklist

This checklist is ordered to produce a runnable integrated workspace without replacing later research fixes with older branch content.

1. Create a fresh integration work branch from 7c4e7b8c4010072a2d60d58ad66630ba859fcde2.
2. Add the complete Guardian nested application from PR #43 @ d338d4bf3f71836d804a2c263ce7aea1dd687c06, preserving its directory layout and all runtime/test/config/lock dependencies. Do not copy historical or generated evidence unless required by a documented runtime contract.
3. Add ML-012 runner and its focused tests from PR #45 @ 5d8060b974eb0d74e31f9fe7c3a9dc8fe59bd3df after reviewing imports and compatibility with the current root research modules.
4. Resolve any overlap by reviewing the exact diff, not by accepting an entire branch replacement.
5. Verify the root and nested project dependency specifications independently. Do not install or change dependencies without the separately required approval.
6. Run root research tests, integrity checks, quality checks and compile checks.
7. Run Guardian tests, security tests and compile checks using its committed lock in Windows/Python 3.11 CI.
8. Run integration boundary tests on the exact combined SHA.
9. Record all command lines, exit codes, test counts, skipped tests, environment details and SHA-256 evidence.
10. Keep unresolved hash-pin, timezone, reference-backtest and statistical acceptance issues BLOCKED. Do not manufacture PASS or deployment readiness.

Do not merge to main. Do not enable broker connectivity or order execution. EXECUTION_AUTHORIZATION = NONE.
