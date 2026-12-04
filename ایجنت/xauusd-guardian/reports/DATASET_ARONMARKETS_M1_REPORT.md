> **TIMESTAMP-SEMANTICS CORRECTION (2026-12-04; supersedes conflicting statements below):** The MetaTrader 5 Python API documentation states that bar/tick open times returned by `copy_rates_range` are UTC. The current repository adapter and exporter also explicitly treat `rate["time"]` as a UTC Unix epoch and render it with `timezone.utc`. Therefore the TSV's `<DATE>/<TIME>` columns are UTC, **not Aron broker wall-clock time**. The earlier claims in this report that they are server-clock timestamps, and the DST/seam inference based on those labels, are invalid and must not be used. The raw prices, row count, monotonicity and OHLC/precision checks are not thereby invalidated. Historical Aron server wall-clock/DST remains unverified and requires independent broker documentation or dated MQL5 clock evidence. Pure price/indicator backtests that do not use broker-day/session boundaries may use the UTC timestamps; session-dependent tests and broker-day commission allocation remain blocked until the historical wall-clock rule is established. Source: https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesrange_py

# Independent XAUUSD M1 dataset — Aron Markets DEMO terminal

**Status: VALIDATED / TIMEZONE UNVERIFIED.** A new, independently collected dataset exists and passes
every structural and precision check. It is **not** cleared for timezone-dependent or evidence-grade
backtests, because the server-time rule is still unresolved.

| Item | Value |
|---|---|
| Dataset | `data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv` (not committed — 196 MB, `data/raw/*.tsv` ignored) |
| SHA-256 | `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af` |
| Rows | 3,234,040 |
| Server-clock range | 2017-10-02 00:00:00 → 2026-12-04 12:38:00 |
| Source | `XAUUSD.` on `AronMarkets-Demo`, Aron Markets Ltd, DEMO, USD, terminal build 6230 |
| Method | read-only `copy_rates_range(TIMEFRAME_M1)`, one calendar year per call, concatenated in order |
| Metadata | `data/metadata/aronmarkets_xauusd_m1_20171001_20261204.json` |
| Validation | `evidence/data/aronmarkets_m1_validation.json` |
| Timezone analysis | `evidence/data/aronmarkets_server_time_analysis.json` |

## 1. Independence

The export was produced in one session directly from the terminal. Neither existing CSV was read,
merged or consulted for any value. Independence is checkable, not just asserted:

| Property | This dataset | Previously supplied CSV |
|---|---|---|
| Rows | 3,234,040 | 3,489,359 |
| First stamp | 2017-10-02 00:00 | 2016-10-03 01:00 |
| Median spread | **9 points** | **30 points** |
| p99 spread | 54 points | 60 points |
| Zero-spread bars | 179,150 (5.5 %) | 57 |

A different spread regime and a different start date cannot be produced by copying the older file.

## 2. What the terminal actually holds — and what was excluded

The first probe of each year showed that the "history" before late 2017 is **not M1**:

| Period | Bars | Shape | Verdict |
|---|---|---|---|
| 2015, 2016 | 259 per year | exactly one bar per trading day, all stamped `02:00:00` | daily aggregates stored as M1 — **excluded** |
| 2017-01 … 2017-07 | 19–26 per month | one bar per day at `02:00:00` | same — **excluded** |
| 2017-08, 2017-09 | 391, 480 | a few bars per day | still placeholder — **excluded** |
| 2017-10 onward | 23,744 in October, then ~27k–32k/month | 0.53–0.71 bars per minute | genuine M1 — **exported** |

The collector now **refuses to write a file** (exit 4) if any exported month falls below 0.05
bars/minute, so a placeholder period cannot leak into a dataset later. Nothing was filled,
interpolated, sorted or repaired; the export is exactly the terminal's bars, in the terminal's order.

## 3. Validation results (`evidence/data/aronmarkets_m1_validation.json`)

| Check | Result |
|---|---|
| Parse failures / short rows | 0 / 0 |
| Duplicate timestamps | 0 |
| Out-of-order rows | 0 |
| OHLC violations | 0 |
| Non-positive prices | 0 |
| Negative spreads | 0 |
| Weekend bars | 0 |
| Off the 0.01 tick grid | **0** |
| More than 2 decimals | **0** |
| Zero-range bars | 4,234 |
| Zero tick-volume bars | 0 |
| Zero real-volume bars | 3,234,040 (**real volume unusable**) |
| **Verdict** | **PASS** (structural + precision) |

**Spread** (points): min 0, p50 9, p95 23, p99 54, max 1,014, mean 10.07; 179,150 bars report 0
(5.5 % — mostly thin hours, but a zero-spread bar must never be treated as a free trade).

**Gaps**: 1,216 of 1–4 min, 123 of 5–59 min, 1,974 of 1–4 h, 26 of 4–24 h, 486 of >24 h (one per
weekend). The 1–4 h gaps are the daily break; **no bar was synthesised to close any of them**.

## 4. Timezone — UNVERIFIED

Three observations, none of them conclusive:

1. The export carries no offset. Its modal week-open is `01:00`, but **95 week-open days start at
   `00:00` outside any US/EU DST disagreement window**, so no single rule explains the whole file.
2. The "US-anchored session + EU server clock" model that explained 99.8 % of the *older* CSV reaches
   only **79.5 %** here and is **REJECTED** for this dataset.
3. A live clock probe on 2026-12-04 at 09:11Z measured the server **UTC+2**.

Conclusion recorded in the metadata: `UNVERIFIED`. Bar timestamps must not be converted to UTC on this
evidence, and timezone-dependent reference backtests remain prohibited. The concrete resolution paths
are the broker's server-time documentation, or a UTC-anchored event (a scheduled release whose
spread/volume spike is visible at a known UTC minute) reproduced on at least one date per DST regime.

## 5. Licence and provenance

Broker-supplied historical data; redistribution terms are **not established** in the repository, so the
file stays out of git and must not be republished. The raw export is immutable: corrections, if ever
needed, belong in a separate derived artifact under `data/processed/` with its own manifest.

## 6. Conflicts with the earlier dataset (recorded, not resolved by force)

| Field | Conflict | Status |
|---|---|---|
| Spread regime | median 9 points here vs 30 points in the older CSV | **OPEN** — a cost model from one dataset cannot be transferred to the other |
| Continuous series | older CSV starts 2016-10; the terminal has no genuine M1 before 2017-10 | **EXPLAINED** — merging would require inventing 12 months of bars, which is forbidden |

## 7. Reproduce

```powershell
# 1. export (read-only; writes the TSV and a summary sidecar)
python scripts/export_m1_history.py --symbol XAUUSD. --start 2017-10-01 `
  --out data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv

# 2. validate (structural + precision + SHA-256)
python scripts/validate_m1.py data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv `
  --sha256 --tick-size 0.01 --digits 2 `
  --out evidence/data/aronmarkets_m1_validation.json

# 3. timezone evidence
python scripts/analyze_server_time.py data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv `
  --symbol XAUUSD. --out evidence/data/aronmarkets_server_time_analysis.json
```

Both the exporter and the validator are deterministic for a fixed terminal history; a re-export after
new bars arrive will change the SHA-256, which is why the hash is recorded per export.

## 8. Status and next actions

**PASS** for collection, provenance and structural/precision validation. **BLOCKED** for use as an
evidence-grade backtest input, on two independent grounds: the timezone rule is unverified, and the
commission model is still unknown (`reports/BROKER_SPECIFICATION_REPORT.md` §3).

Next, in order: (1) resolve the server-time rule; (2) record the commission tiers; (3) rebuild
`data/processed/` from this raw export through `resample_m1_to_m5` only; (4) only then run a reference
backtest, labelled as a scenario until swap and commission are verified.
