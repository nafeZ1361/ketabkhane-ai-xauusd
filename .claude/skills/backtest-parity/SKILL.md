---
name: backtest-parity
description: Use after any change to backtest, stream, costs, or trade logic, and before reporting that streaming and batch engines agree. Runs the parity check on the committed fixture or a named dataset.
---

# Backtest parity

The batch engine (`backtest.py`) and the streaming engine (`stream.py`) must produce identical trades and metrics.

1. Committed fixture (always available): `PYTHONPATH=src python scripts/check_parity.py --csv tests/fixtures/synthetic_500.csv`
2. Other strategies: add `--strategy <name>` (see `src/xauusd_research/strategies.py`).
3. Configuration variants: add `--trend-window N` and/or `--profile config/scenario_s1.json` (any broker profile JSON). Run the variant that a report will use, and record the output.
4. Expected output ends with `PARITY PASS` and `same_trades True`.

If it fails, do not adjust tolerance. Find the first differing trade index and write a regression test before fixing (see `error-regression`).
