# COMMANDS_AND_RESULTS — 2026-12-30T20:14:22Z

1. Inspect entrypoints (grep imports/mains) — preflight imports mt5_readonly lazily at line 75 after terminal check; safe to attempt offline (package absent).
2. `python -m pytest -q -p no:cacheprovider` (full Guardian suite, repo tree) — exit 0 — 1265 passed / 2 skipped / 0 failed.
3. `python -m compileall -q src scripts tests` — exit 0.
4. `python scripts/phase12_gate.py` — exit 2 — BLOCKED (6 blockers, fail-closed correct).
5. `timeout 90 python scripts/preflight.py` — exit 1 — python/config PASS, terminal_exe FAIL (missing Windows exe on Linux); no MT5 connection occurred.
