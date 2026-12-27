# 07 — Full Test Matrix

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- Environment: Linux `6.1.158+-x86_64`, Python `3.11.2`, stdlib `unittest` runner.
- Verdict: local engineering tests `PASS`; final-delivery-SHA CI and Windows verification remain `BLOCKED`.

| Layer | Command | Collected | Passed | Failed | Errors | Skipped | Result |
|---|---|---:|---:|---:|---:|---:|---|
| Unit/integration/regression/adversarial | `PYTHONPATH=src python -m unittest discover -s tests -t .` | 155 | 155 | 0 | 0 | 0 | PASS |
| Project quality/coverage | `python scripts/quality.py` | 155 | 155 | 0 | 0 | 0 | PASS; coverage 86.55%; skip-free gate |
| Compile | `python -m compileall -q src validation scripts tests quick_run.py run_mvp.py` | — | — | — | — | — | PASS (exit 0) |
| Encoding | `python scripts/check_encoding.py` | — | — | — | — | — | PASS; 0 mojibake |
| Hygiene | `python scripts/check_repo_hygiene.py` | — | — | — | — | — | PASS; 154 tracked files, 0 violations at implementation commit |
| Quickstart | `python quick_run.py` | — | — | — | — | — | PASS (exit 0); 17 synthetic trades; `SYNTHETIC_FIXTURE_ONLY` |
| Batch/stream parity | `PYTHONPATH=src python scripts/check_parity.py --csv tests/fixtures/synthetic_500.csv --strategy ma_5_20` | — | — | — | — | — | PASS; all five strategies also checked |
| Synthetic reproduction | `verification/reproduce_synthetic.py` | — | — | — | — | — | PASS; byte-identical memory/stream trades and summary |
| CI evidence parser regression | `verification/check_ci_evidence.py` | 4 cases | 4 | 0 | 0 | 0 | PASS; pass/skip/failure/empty-log cases |
| Integrity/pins/ledger | `python scripts/check_integrity.py` | — | — | — | — | — | **FAIL/BLOCKED**: two known pin mismatches; ledger 30 records PASS |
| pytest locally | `python -m pytest` | — | — | — | — | — | NOT_RUN: pytest is not installed locally; no unauthorized install |
| CI Ubuntu Python 3.10/3.12 | implementation SHA runs | — | — | — | — | — | See `08_CI_AND_GOVERNANCE_AUDIT.md`; not a Windows result |
| Windows | Windows CI / `msvcrt` ledger path | — | — | — | — | — | NOT_RUN |
| Final delivery SHA CI | fresh evidence commit | — | — | — | — | — | NOT_RUN until the evidence commit is pushed |
| Clean-room venv | fresh clone + venv | — | — | — | — | — | NOT_VERIFIED; no clean-room claim |

Exact command logs and return codes are in `verification/results.json` and `verification/*.log`. The quality gate now rejects empty, failed, or skipped runs; skipped tests are never counted as passes. CI results for PR #44 or another SHA are not used as evidence for this commit.
