# 11 — Clean-Room Delivery

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- Verdict: `PARTIAL / CLEAN_ROOM_NOT_VERIFIED`

## Documented workflow

From a fresh checkout with Python >=3.10, from the repository root:

```bash
python -m venv .venv
# activate .venv using the platform's documented activation command
PYTHONPATH=src python -m unittest discover -s tests -t .
python scripts/quality.py
python run_mvp.py run --csv tests/fixtures/synthetic_500.csv --out artifacts/test
python quick_run.py
```

For the direct UI module command on a POSIX shell, use `PYTHONPATH=src python -m xauusd_research.ui --port 8765`; on PowerShell first set `$env:PYTHONPATH = (Resolve-Path "src").Path`. `run_mvp.py` and `scripts/quality.py` configure their own `src` path.

The runtime project is stdlib-only. CI installs only `pytest==8.3.4` as a test runner; pytest was not installed in this sandbox and no unauthorized installation was performed. A clean-room run must use the committed fixture, not an absent `data/sample_300k.tsv`.

Expected local engineering result: 155 tests pass with zero skips, recursive coverage at least 80%, and synthetic `trades.csv`, `summary.json`, and `manifest.json` are generated. `quick_run.py` uses only the synthetic fixture and labels its output `SYNTHETIC_FIXTURE_ONLY`. Expected research gates remain `STATISTICAL_ACCEPTANCE=BLOCKED`, `TIMEZONE_STATE=UNVERIFIED`, `REFERENCE_BACKTEST=BLOCKED`, and `EXECUTION_AUTHORIZATION=NONE`.

## Verification limitation

A fresh clone/venv and the complete CI matrix were not executed in this sandbox. Therefore this guide is documented but not claimed as clean-room verified. The owner must run it on the exact final delivery commit and attach the resulting environment, commands, exit codes, and artifact hashes.
