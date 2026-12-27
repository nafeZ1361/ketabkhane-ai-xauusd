---
name: validating-xauusd-strategies
description: Use when a XAUUSD backtest looks profitable, when comparing strategy variants or parameter sets, when a result is about to be reported, or when someone proposes going live. Triggers include "the backtest shows", "it beats buy-and-hold gold", "tuned the parameters", "ready to trade".
---

# Validating XAUUSD Strategies (project-adapted)

Adapted for this repository from the MIT-licensed `rohannavghane/validating-trading-strategies`
method. Equity-only checks were replaced with CFD/XAUUSD equivalents. Research only: nothing here
is investment advice, and nothing here authorises live or MT5 trading (AI_MEMORY/00_START_HERE.md: real or MT5 trading is banned until phase C).

## Core principle

A profitable backtest is the null hypothesis. A result counts only if it survives an attempt to
break it. A check that was skipped has not passed.

## Rule zero: pre-register before running

Write the rules, parameter grid, cost profile, data window, and pass/fail thresholds to a file
under `validation/prereg/` (or `docs/`) **before** seeing results. Thresholds written after a
result are not a test. Tuning and judging on the same window is not a test.

## Kill battery (run all that apply)

| # | Check | Fails if |
|---|---|---|
| 1 | No look-ahead | Any signal uses the current or a future bar's close (signals must be shifted before fills). |
| 2 | Realistic fills and costs | Fills are not next-bar-open with spread + slippage (+ swap for overnight holds) from a `VERIFIED` or clearly labelled `PROVISIONAL` profile. |
| 3 | Beats buy-and-hold gold | Excess over XAUUSD buy-and-hold is within noise. "Positive PnL" is not the bar. |
| 4 | Beats a random-entry control | Same exits and trade frequency, with **direction from a coin flip**. The real edge must beat every seed. |
| 5 | Data-integrity controls | Gaps, duplicates, out-of-order rows, and DST ambiguity were handled by fail-closed rules, not silently repaired (`schema.py`, `timezones.py`). |
| 6 | Out-of-sample holds | The untouched OOS window collapses. OOS access must be logged (`access_log.jsonl`) and the window must not have been read while tuning. |
| 7 | Neighbours hold; search deflated | A lone peak fails. The headline must be deflated (DSR) for the number of configurations tried (N). PBO is reported. |
| 8 | Works at realistic size | Edge depends on unrealistic lot size vs. the broker profile, or on a single session. |
| 9 | Not a few lucky trades | Removing the best 5 trades erases the edge. |
| 10 | Survivable drawdown | Max drawdown exceeds what the risk profile in `config/risk.yaml` allows. |
| 11 | Survives costs and tax | Margin exists only in the gross number. Tax is out of scope here and must be stated, not assumed. |
| 12 | Alpha, not gold beta | Excess comes from long-only gold exposure in an up-trend. Check flat and down sub-periods. |

## Reject ruthlessly

- A pass is a **candidate** for paper study, never a deployment decision.
- Report failed checks with numbers. A validation that never rejects anything is broken.
- Prefer total PnL and smaller drawdown over win rate.
- Any profitability statement must carry its label: `NO_TRADING_COSTS`, `PROVISIONAL_COST_SCENARIO`, or `VERIFIED_COSTS`.

## Red flags, STOP

- The threshold was set after the result.
- The random control was not run, or it used the real signal's direction.
- OOS data was read during tuning.
- A single period or about five trades carries the result.
- Someone wants to deploy on backtest evidence alone.

Any of these means the strategy is unproven. Return to the battery.
