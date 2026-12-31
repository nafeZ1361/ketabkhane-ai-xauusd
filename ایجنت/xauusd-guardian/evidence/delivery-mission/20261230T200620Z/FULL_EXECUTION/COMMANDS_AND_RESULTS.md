# COMMANDS_AND_RESULTS — 2026-12-30T20:06:20Z (see TEST_RESULTS.md for full table)

1. Live `gh api` branches recheck — exit 0 — heads unchanged.
2. `curl codeload.../tar.gz/<candidate>` — sha256 `ddc23e10…`, 1,719,854 B — extracted to /tmp/candidate only.
3. Safety grep of targeted tests for MetaTrader5/order_* — only absence-assertions found.
4. `/tmp/gvenv/bin/python -m pytest -q <9 targeted files>` — exit 0.
5. Same incl. `test_firewall_worker.py` — exit 2 (collection ImportError, DEF-EXEC-01).
6. `python -m compileall -q src scripts tests` (candidate) — exit 0.
7. `PYTHONPATH=src python -m unittest discover -s tests -t .` (mainline copy) — exit 1, 120 ran, errors=2.
8. Candidate preflight/collect scripts — NOT_RUN (may probe MT5; prohibited/unnecessary).
