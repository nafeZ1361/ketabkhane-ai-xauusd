# Rebuilt research dataset — source timestamps preserved as UTC

**Status: PASS on every acceptance check.** The database is a fresh build that stores the source
timestamps **exactly as they appear in the TSV** — no broker offset, no DST conversion. The reference
backtest and the lot/commission artifacts reconcile with it.

| | |
|---|---|
| Branch / commit | `work/guardian-dataset-aromarkets-20261204` · baseline `a2066b894a674b4f4ea60f4663ebcaac205dbb29` |
| Database | `data/research/xauusd_research_utc_corrected.sqlite3` (1.25 GB, local only) |
| DB SHA-256 | `2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26` |
| Source | `data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv`, SHA-256 `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af` (verified before the build, unchanged after) |
| M1 rows | **3,234,040** (= expected source rows) |
| M5 rows | 647,746 |
| Timestamp basis | source DATE/TIME parsed directly as UTC; **no offset or DST applied** |
| Range in DB | 2017-10-02T00:00:00Z → 2026-12-04T12:38:00Z — identical to the raw first and last stamps |

The previous database (`xauusd_research.sqlite3`) was **not touched**; this is a new file at a new path,
and the builder refuses to overwrite an existing database.

## 1. Acceptance checks (`artifacts/research_utc_corrected/validation.json`)

| Check | Result | Detail |
|---|---|---|
| Source SHA-256 | **true** | re-hashed before and after the run |
| Counts | **true** | M1 3,234,040 · M5 647,746 |
| Monotonic + unique keys | **true** | both timeframes, strict |
| **Source UTC timestamp match** | **true** | every one of **3,234,040** TSV stamps compared row-by-row with the stored `time_utc` — 0 mismatches, 0 extras |
| M5 aggregation | **true** | 500 sampled buckets re-aggregated from their own M1 rows (1 partial bucket preserved) |
| Cross-artifact reconciliation | **true** | same 12,716 trades, same net, same bar count in report and lot map |
| **Overall** | **true** | — |

Because the timestamp check walks the source file in order against a sorted cursor, "matched" here means
*value-by-value*, not merely "the count is right": the database cannot contain a shifted clock and pass.

## 2. Reference EMA 20/50 M5 backtest

`--point-size 0.01 --slippage-points 1 --commission-per-round-trip 0`

| Metric | Value |
|---|---|
| Bars seen | 647,746 |
| Signals / trades | 12,716 / 12,716 |
| Wins / losses / breakeven | 3,380 / 9,324 / 12 |
| Win rate | 26.58 % |
| Net P&L | **1,697.19 price units** |
| Expectancy | 0.1335 price units |
| Profit factor | 1.044 |
| Max drawdown | 2,318.23 price units |
| Report `content_sha256` | `fea9e558fb6d611011198bf1c25f6c837c206240f64a608a3d8709261e2d01a1` |

The metrics are **identical** to the earlier offset-shifted build (`e667da3c…`). That is expected — a
whole-hour shift moves no bucket boundary — and it is useful evidence: the shift never changed the trades,
only the labels. **No result from the old run was reused**; this run was executed end-to-end on the new
database, as its different report digest shows.

## 3. Fixed 0.01-lot map and commission sweep

| commission (price units) | trades | net (price units) | net USD at 0.01 lot | max DD USD |
|---|---|---|---|---|
| 0 | 12,716 | 1,697.19 | 1,697.19 | 2,318.23 |
| 0.005 | 12,716 | 1,633.61 | 1,633.61 | 2,367.37 |
| 0.01 | 12,716 | 1,570.03 | 1,570.03 | 2,416.50 |
| 0.02 | 12,716 | 1,442.87 | 1,442.87 | 2,514.77 |
| 0.05 | 12,716 | 1,061.39 | 1,061.39 | 2,809.58 |

Contract size 100 oz × 0.01 lot = multiplier 1, so one price unit equals one US dollar **at that fixed
size** — a unit conversion, not a profitability claim. Trade count is constant across levels (asserted) and
each level differs by exactly `commission × 12,716`.

## 4. Artifact hashes

| Artifact | SHA-256 | Committed |
|---|---|---|
| `backtest_reference/report.json` (5.31 MB) | `9e8d18a80c11783626e5721658665253d9d1a69a62848756196d15c216de6990` | no — above the 5 MB limit, reproducible |
| `backtest_reference/report.md` | `6b4299e84797ba9745088d5be56b0159a558c739082782b011d1669130b0232b` | yes |
| `build_summary.json` | `e709ee372329826add09ec98555d05f62877e2ac4d4134ac04e3c904f2b0579a` | yes |
| `lot_commission/lot_commission.json` | `e2e4542e71702f5bfaf80a1fb5281377938ce0a03c7b8a9ef2104b38843392bc` | yes |
| `lot_commission/lot_commission.md` | `81a784dd1f6f3a91f817c4ff641ddcc612a76e265e56dbba35a87bc8c74e653f` | yes |
| `lot_commission/lot_map.json` | `d830a025840bd47d64d3839207e28a4e40050bdff8c4928b9bb1bf193c877be8` | yes |
| `validation.json` | see the committed file (it re-hashes its siblings) | yes |
| database (1.25 GB) | `2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26` | no — far above the limit |

## 5. Still UNVERIFIED (unchanged by this rebuild)

- **Broker server wall-clock / DST history.** The database now treats the source stamps as UTC because the
  export rendered them that way. Whether the broker's historical server clock equalled UTC for the whole
  2017-10 → 2026-12 span is **not** established. Anything keyed to the broker day (daily volume, 23:59
  server cut-off, session boundaries, day-based drawdown) remains provisional.
- **DEMO commission applicability.** The published Standard tier is not applied as fact; the sweep brackets it.
- **Spread model**: per-bar stored spread, bucket maximum on M5 — not a tick fill model.

## 6. Reproduce

```powershell
python scripts/build_research_dataset.py --tsv data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv `
  --expect-sha256 7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af `
  --db data/research/xauusd_research_utc_corrected.sqlite3 `
  --summary artifacts/research_utc_corrected/build_summary.json

python scripts/backtest.py --db data/research/xauusd_research_utc_corrected.sqlite3 --symbol XAUUSD. `
  --point-size 0.01 --slippage-points 1 --commission-per-round-trip 0 `
  --out artifacts/research_utc_corrected/backtest_reference

python scripts/research_lot_commission.py --db data/research/xauusd_research_utc_corrected.sqlite3 `
  --out artifacts/research_utc_corrected/lot_commission

python scripts/validate_research_dataset.py --db data/research/xauusd_research_utc_corrected.sqlite3 `
  --source data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv `
  --artifacts artifacts/research_utc_corrected --out artifacts/research_utc_corrected/validation.json
```

The build takes roughly ten minutes for 3.2 M rows; the validator walks all 3.2 M source timestamps and
takes a few minutes. Both are deterministic.

## 7. Safety

No MT5 connection, no account read, no order, no risk-policy activation, no merge, no change to PR #26,
and the raw TSV was opened read-only and never modified.
