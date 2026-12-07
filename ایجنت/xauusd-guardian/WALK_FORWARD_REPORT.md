# WALK-FORWARD REPORT — fixed EMA 20/50 on M5

**Status: `INCONCLUSIVE` for strategy quality — mechanically reproducible, but two inputs are unverified.**

This report is produced by `scripts/run_walk_forward.py`. It walks forward over chronological slices of the
verified dataset, runs the unchanged reference engine on each out-of-sample window, and reports what comes
out. Nothing is optimised, and no parameter was selected by looking at these results.

## 1. Inputs (all recorded, none assumed)

| Input | Value |
|---|---|
| Database | `data\research\xauusd_research_utc_corrected.sqlite3` |
| DB SHA-256 | `2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26` |
| Raw source TSV SHA-256 | `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af` (matches expected) |
| M5 bars | 647,746 |
| Range (UTC, as stored) | 2017-10-02T00:00:00+00:00 → 2026-12-04T12:35:00+00:00 |
| Strategy | `ema_cross_v1 (EMA 20/50, M5, parameter-free)` (parameter-free) |
| Engine commit | `b6270d4eed9769050dd08c9a73b9610e50346e7f` |
| Cost model digest | `6e00b7692edad90abd966d56d144d6005c329c7a1a84ba5180dff02ca3200455` |
| Costs | point 0.01, slippage 1 pt, commission 0 (primary) |

## 2. Method

Expanding train window, fixed validation and test windows, embargo of 12 bars between partitions:

- initial train 40%, validation 5%, test 5%, step 5%
- train windows expand; validation and test windows keep a fixed length
- the step equals one test length, so OOS windows never overlap
- the engine is re-run from scratch on each test window; no result is stitched or extrapolated

*Planning note:* an earlier plan (0.50/0.10/0.10/0.10) produced only three folds and is preserved as walk_forward_3fold.json; the plan was widened for coverage.

**What this is not.** The strategy has no tunable parameters, so this is *not* a parameter-selection
walk-forward and it does not, by itself, protect against overfitting. It measures out-of-sample
*stability* of one fixed rule across independent time slices.

## 3. Fold results (primary costs)

| Fold | OOS bars | From | To | Trades | Net (price units) | Win rate | Profit factor | Max DD |
|---|---|---|---|---|---|---|---|---|
| 1 | 32,387 | 2021-11-23 | 2022-05-11 | 628 | -9.54 | 26.43% | 0.9931269992219244402178611567 | 122.02 |
| 2 | 32,387 | 2022-05-11 | 2022-10-24 | 609 | -62.88 | 25.78% | 0.9531689878602815223058017428 | 203.75 |
| 3 | 32,387 | 2022-10-24 | 2023-04-11 | 621 | 166.35 | 28.18% | 1.127389266678919316302150340 | 147.90 |
| 4 | 32,387 | 2023-04-11 | 2023-09-22 | 683 | -277.10 | 25.04% | 0.7871866551978373064635045466 | 362.12 |
| 5 | 32,387 | 2023-09-22 | 2024-03-08 | 651 | 157.07 | 28.57% | 1.140979957455593153402206206 | 80.16 |
| 6 | 32,387 | 2024-03-08 | 2024-08-22 | 609 | 63.67 | 28.90% | 1.034413611942879998270401159 | 185.51 |
| 7 | 32,387 | 2024-08-22 | 2025-02-06 | 637 | -159.96 | 25.59% | 0.9186744690911124555775302378 | 423.71 |
| 8 | 32,387 | 2025-02-06 | 2025-07-23 | 623 | 618.70 | 29.86% | 1.222857780931557771206068705 | 538.36 |
| 9 | 32,387 | 2025-07-23 | 2026-01-07 | 632 | 263.95 | 27.85% | 1.072203104227417210572099156 | 461.99 |
| 10 | 32,387 | 2026-01-07 | 2026-06-23 | 641 | 1722.99 | 28.24% | 1.261582255419930770632173438 | 729.30 |

**Aggregate:** 6334 trades across 10 usable folds · net **2483.25** price units · best 1722.99 · worst -277.10 · mean 248.325 · 6/10 folds positive.

## 4. Cost sensitivity

The same folds at a higher commission, to show how much of the result is cost-driven. The level is a
**sweep value, not a broker quote** — the DEMO commission schedule is unverified.

| Commission (price units) | Trades | Net total | Positive folds |
|---|---|---|---|
| 0.01 | 6334 | 2419.91 | 6/10 |
| 0.05 | 6334 | 2166.55 | 6/10 |

## 5. Limitations that must travel with these numbers

1. **Historical server clock/DST is unverified.** Bar timestamps are stored as exported and labelled UTC;
   the broker's historical rule has not been confirmed, so session and day-boundary structure inside each
   fold is provisional.
2. **DEMO commission is unverified.** No figure here is an account-accurate net result.
3. **Spread model is per-bar** (bucket maximum on M5), not a tick-level fill model.
4. **Parameter-free strategy.** No tuning means no selection bias, but also no evidence that the rule is
   optimal or that any other rule would not do better.
5. **In-sample instrument.** One symbol, one venue, one period.
6. **No statistical significance test is applied here.** A fold-level sign count is a description, not a test.

## 6. Verdict

`INCONCLUSIVE` — the machinery is reproducible and the folds are honestly out-of-sample, but the
time and cost inputs are unverified, so the result cannot be promoted to an accepted reference backtest.
No profitability claim is made.

## 7. Reproduce

```powershell
python scripts/run_walk_forward.py --db data/research/xauusd_research_utc_corrected.sqlite3 --out artifacts/walk_forward
```

