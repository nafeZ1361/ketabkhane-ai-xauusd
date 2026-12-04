> **SUPERSEDED / INVALID — 2026-12-04 UTC audit**
>
> This report records a prior build that incorrectly treated MT5 Python UTC epoch timestamps as broker server wall-clock time and applied a second EU-DST conversion. Its database range, backtest metrics, commission derivatives, and conversion-reversibility checks are **not valid evidence** and must not be used as a baseline or profitability claim.
>
> Rebuild from the immutable raw TSV by parsing DATE/TIME directly as UTC, with no broker offset/DST conversion. Preserve this report as historical provenance only. Replace it with a new report only after the corrected database, exact source timestamp coverage, M1/M5 integrity, backtest reconciliation, and artifact hashes all pass. Historical broker server-time/DST and DEMO commission applicability remain UNVERIFIED.
>
> The report below is retained verbatim for audit history; every result it contains is superseded until revalidated.
>
> ---
>
# Reference EMA 20/50 M5 backtest — research run on the independent Aron dataset

**Status: RESEARCH PASS — PROVISIONAL.** The pipeline is reproducible and every integrity check passes.
Two inputs remain unverified, so nothing here is evidence-grade: the **historical server-time rule** and
the **DEMO commission schedule**. Any day-boundary, session-dependent or cost-attributed conclusion is
therefore provisional.

| Item | Value |
|---|---|
| Database | `data/research/xauusd_research.sqlite3` (1.25 GB, local only, gitignored) |
| DB SHA-256 | `6c4937d855438f5c2471a67ad7d4339f5fcc2a43fb08d4bef7ea1f2b75f98651` |
| Source | `data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv`, SHA-256 `7556a810…34af` (unchanged, verified before import) |
| Bars | M1 3,234,040 · M5 647,746 |
| UTC range | 2017-10-01T21:00Z → 2026-12-04T10:38Z |
| Strategy | `ema_cross_v1` (EMA 20/50, M5), fixed by the project |
| Costs | point 0.01 · slippage 1 point · commission 0 per round trip |
| Report | `artifacts/research/backtest_reference/report.md` (+ `report.json`, 5.06 MB, local only — over the repo's commit limit) |
| Validation | `artifacts/research/validation.json` — all six checks `true` |

## 1. What was built

1. **Import.** The TSV is opened read-only and its SHA-256 is re-verified before the first row. Every one
   of the 3,234,040 rows is written to the `bars` table as M1 — no row dropped, sorted, filled or repaired.
2. **Time conversion.** MetaTrader wrote server time. `guardian.domain.market.broker_clock.BrokerClock`
   converts each stamp once, using the EU rule (UTC+2 winter, UTC+3 summer). The conversion is proved
   reversible for **all 3,234,040 rows**: converting back reproduces the exact raw stamp, 0 failures.
   1,346,688 bars were written under the winter offset and 1,887,352 under the summer offset.
3. **Resampling.** M5 comes only from `guardian.domain.backtest.resample_m1_to_m5` — clock-aligned buckets,
   first open, max high, min low, last close, summed tick volume, **maximum** spread — applied per calendar
   day so no bucket is split. 3,322 partial buckets (fewer than five M1 bars) were kept as-is and 1,865
   in-day gap buckets were left empty. **Nothing was synthesised.**
4. **Backtest.** `scripts/backtest.py` against the research DB with the requested costs.

## 2. Reference result (commission 0)

| Metric | Value |
|---|---|
| Bars seen | 647,746 |
| Signals / trades | 12,716 / 12,716 |
| Wins / losses / breakeven | 3,380 / 9,324 / 12 |
| Win rate | 26.58 % |
| Net P&L | **1,697.19 price units** |
| Expectancy | 0.1335 price units per trade |
| Profit factor | 1.044 |
| Max drawdown | 2,318.23 price units |
| Report `content_sha256` | `e667da3c6d7abc5d621f788802b93c78e5e3c10f8ea9dc470044b76384b4ed2f` |

**P/L units.** The engine reports *price units per one abstract unit* — not account currency.
Converting at the verified contract size (100 oz) and the fixed research size (0.01 lot) gives a
multiplier of 100 × 0.01 = 1, so one price unit equals one US dollar at that size **by construction**.
That is a unit conversion, not a profitability claim.

## 3. Fixed 0.01-lot map

`artifacts/research/lot_commission/lot_map.json` — one row per trade (12,716), each with price units, USD at
0.01 lot, and a running cumulative. No compounding, no equity-relative sizing, no per-trade variation.
Summary in `lot_commission.md`.

## 4. Commission sensitivity

`artifacts/research/lot_commission/lot_commission.json` (levels carry the engine digest each):

| commission (price units) | USD at 0.01 lot | trades | net (price units) | net USD | max DD USD |
|---|---|---|---|---|---|
| 0 (reference) | 0.00 | 12,716 | 1,697.19 | 1,697.19 | 2,318.23 |
| 0.005 | 0.005 | 12,716 | 1,633.61 | 1,633.61 | 2,367.37 |
| 0.01 | 0.01 | 12,716 | 1,570.03 | 1,570.03 | 2,416.50 |
| 0.02 | 0.02 | 12,716 | 1,442.87 | 1,442.87 | 2,514.77 |
| 0.05 | 0.05 | 12,716 | 1,061.39 | 1,061.39 | 2,809.58 |

The trade count is identical at every level (asserted, not assumed) and each level moves the net by exactly
`commission × 12,716` — the sweep is arithmetic, not a second model.

**Commission allocation stays provisional.** The broker's published Standard XAUUSD tier (0 USD per lot per
side at ≤10 lots of daily two-sided volume; 5 USD per lot per side above it) would imply zero commission at
this size, but it is not confirmed for `AronMarkets-Demo`, and its effective date (2025-08-17) cannot be
back-projected over 2017–2026. It is therefore *not* applied as a fact.

## 5. Validation (`artifacts/research/validation.json`)

| Check | Result |
|---|---|
| Source SHA-256 unchanged | **true** (re-hashed after the run) |
| Row counts | M1 3,234,040 · M5 647,746 — **true** |
| Strictly increasing, no duplicate keys (both timeframes) | **true** |
| UTC conversion reversible | **true** — 0 failures (full-scan proof in the build summary, sampled proof in the report) |
| M5 = aggregation of its 5 M1 bars | **true** — 500 buckets sampled, 0 mismatches, 1 partial bucket preserved |
| Cross-artifact consistency | **true** — same 12,716 trades, same net, same bar count in report and lot map |

Artifact hashes (SHA-256):

| Artifact | SHA-256 |
|---|---|
| `backtest_reference/report.json` (not committed, 5.06 MB) | `16bf65b0a875d77e00d05c3497a473ae922fc107366c116071568b3ff59385a2` |
| `backtest_reference/report.md` | `b75a3eded1d77dca9691af780b8dc2904350db148ee8576bc15ab971f81156fe` |
| `lot_commission/lot_commission.json` | `ac26c551729c50114328b544be46bdc706a6bfbd2fc410b8cb361922a0261e2b` |
| `lot_commission/lot_commission.md` | `11ae19387d922663259d2d88b3c95a5b6d445f6ef65caf781d32dcd363249e27` |
| `lot_commission/lot_map.json` | `fd1b43d88858baaeda10a030ddf24fa15b337326664d7f51b09d22e3edcbdd0c` |

## 6. Provisional and unverified

1. **Server-time rule.** EU DST is the project's documented model and it makes the conversion reversible,
   but the broker has not confirmed the historical rule for `AronMarkets-Demo`. Day boundaries, session
   breaks and anything that assumes 00:00/23:59 server time remain provisional. A 2017 bar at 00:00 server
   becomes 21:00/22:00 UTC depending on season; changing the rule shifts every such boundary by an hour.
2. **Commission.** Unverified for the DEMO server; the sweep brackets the plausible range instead of
   asserting one value.
3. **Spread model.** The engine applies each bar's stored spread; the M5 bucket uses the maximum in the
   bucket, which is conservative but not a tick-level fill model.
4. **P/L.** Price units per abstract unit; the USD column is a fixed-size conversion, not an account result.
5. **No profitability claim.** One in-sample instrument, one strategy, no out-of-sample split, no walk
   forward, no Monte Carlo on this dataset.

## 7. Reproduce

```powershell
# 1. research database (3.2 M rows; ~35 minutes, deletes and rebuilds the DB)
python scripts/build_research_dataset.py --tsv data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv `
  --expect-sha256 7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af `
  --db data/research/xauusd_research.sqlite3

# 2. reference backtest
python scripts/backtest.py --db data/research/xauusd_research.sqlite3 --symbol XAUUSD. `
  --point-size 0.01 --slippage-points 1 --commission-per-round-trip 0 `
  --out artifacts/research/backtest_reference

# 3. fixed 0.01-lot map and commission sensitivity
python scripts/research_lot_commission.py --db data/research/xauusd_research.sqlite3 `
  --out artifacts/research/lot_commission --point-size 0.01 --slippage-points 1

# 4. validation
python scripts/validate_research_dataset.py --db data/research/xauusd_research.sqlite3 `
  --artifacts artifacts/research --out artifacts/research/validation.json
```

## 8. Status

- **Pipeline and artifacts: PASS.** Reproducible, hash-linked, integrity-checked.
- **Evidence-grade use: BLOCKED** on the two unverified inputs above.
- No MT5 connection, no account read, no order, no risk-policy activation, no merge, and PR #26 untouched.
