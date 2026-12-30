# TEST_RESULTS (executed 2026-12-30, Linux sandbox — NOT target-environment acceptance)

Environment: Linux 6.1.158+ x86_64, Python 3.11.2, pytest 9.2.0 in isolated /tmp venv (repo lockfile untouched). Candidate snapshot: codeload tarball of `409a5fcf27b1a8a85daa4afb06948aca9e4937a8`, sha256 `ddc23e10482822239f270479c41ab681a031fc8f30bc455eedbb8d96abbde2e8`, extracted to /tmp only.

| Suite | Command | Exit | Result |
|---|---|---|---|
| Candidate targeted unit tests (9 files: firewall kill_switch/contracts/policy/risk/ipc/execution_disabled, phase12 attestation_fail_closed, phase12_gate, risk_sizing) | `python -m pytest -q <9 files> -p no:cacheprovider` (cwd=candidate guardian root; pyproject pythonpath=src) | 0 | all collected tests passed (dot count in TEST_SUMMARY.json; raw log CANDIDATE_TEST_LOG.txt) |
| Candidate worker tests | same, incl. `test_firewall_worker.py` | 2 | collection ERROR: `ImportError: cannot import name 'PROCESS_INFORMATION'` — defined at worker_security.py:70 under guard [(26, 'if os.name != "nt":')]; launcher.py imports unconditionally. Windows-only symbol; Linux-incompatible import path (defect recorded, NOT fixed — candidate is not this branch) |
| Candidate compileall | `python -m compileall -q src scripts tests` | 0 | clean |
| Mainline (active HEAD) full suite in clean copy | `PYTHONPATH=src python -m unittest discover -s tests -t .` | 1 | Ran 120 tests, FAILED (errors=2) — pre-existing `data/sample_300k.tsv` absence; repo copy used so tracked evidence was not mutated |

Safety pre-check: targeted tests reference MetaTrader5/order_* only in assertions of absence; no MT5/account/order execution occurred. Candidate preflight/collect scripts were NOT run.
