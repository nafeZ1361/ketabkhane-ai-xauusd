+# 2026-12-11 — A2.5 ledger integrity

- ROLE: Developer · ACTOR: Codex /root
- SCOPE: Synthetic experiment-ledger integrity only. No market data, MT5, DEMO, order path, PR #33, branch, merge, or publishing action.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` on `fix/w1-timezone-validation`; pre-existing dirty/untracked worktree preserved. `DECISION_LOG.md` had pre-existing append-only edits; DEC-2026-034 was appended without rewriting prior entries.
- CHANGED: `validation/ledger.py` — `a9e6e39c48801a1264776f48551469b9cab075cd06b613335df2392015fa3277`; `tests/test_ledger.py` — `6272edfbbb9dda6fc9dfc30b9eae89034915f33808db754489463ee072d29be8`; evidence and canonical state records listed in the evidence report.
- TESTS: `PYTHONPATH=src python -m unittest tests.test_ledger tests.test_a4_pipeline -v` → exit 0, 6 passed; `PYTHONPATH=src python -m unittest discover -s tests -v` → exit 0, 133 passed; `python scripts/check_encoding.py` → exit 0, 0 mojibake; `python -m compileall -q validation tests` → exit 0.
- VERDICT: PASS
- EVIDENCE: `docs/evidence/2026-12-11-ledger-integrity.md` — `6da0e30ef6c9e2b4dea4a6011007b2da92b375ace3b3f421722afb3be8bc3e0f`
- REMAINING: A2.5 metrics/PSR/DSR/PBO/bootstrap; unavailable datasets; valid Git identity; remote CI and genuinely independent inspection. No commit or push was attempted because the configured email remains the placeholder `your-email@example.com`.
