# TEST_RESULTS — owner-confirmed execution (Linux scratch; NOT target-environment acceptance)

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | candidate 9-file targeted pytest (previous turn, pristine candidate) | 0 | 241 passed |
| 2 | PR40-applied 10-file pytest (scratch) | 2 | collection ERROR test_firewall_worker.py (DEF-EXEC-01) |
| 3 | PR40 + DEF-EXEC-01 prototype 10-file pytest (scratch) | 0 | 244 passed, 1 skipped, 0 failed |
| 4 | candidate compileall (previous turn) | 0 | clean |
| 5 | mainline unittest in clean copy (previous turn) | 1 | 120 ran, errors=2 (pre-existing missing fixture) |

Environment: Linux 6.1.158+ x86_64, Python 3.11.2, pytest 9.2.0 in /tmp venv. Exact-head Windows/Python 3.11.8 run: still NOT_RUN (runner unavailable) — Linux results are exploratory evidence, not D1 acceptance.
