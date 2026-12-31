# Range-filter prefix-invariance test evidence

- Repository: nafeZ1361/ketabkhane-ai-xauusd
- Branch: work/guardian-indicator-port-phase11-accepted-20261210
- Base commit: 0ed30fd9d6115092c08dd48e1ebae8badff5c8bc
- Test: test_range_filter_prefix_is_independent_of_future_bars
- Coverage: Type 1/Type 2 × smooth/raw × average-filter off/on, across every strict non-empty prefix of the six-bar fixture.
- Local tests: NOT RUN.
- Exact-head CI: SUCCESS. Run 49016225949, job 150766881718, tested commit a9dede95ae5d7bc5a08eae7fadedd52366a0768c. Tests and Compile passed; pytest progress reached 100%, no numeric summary claimed.
- Runtime: Windows windows-latest, CPython 3.11.9 x64, not local Python 3.11.8.
- Scope: helper-level causality regression only; not a global no-lookahead or production integration proof.
