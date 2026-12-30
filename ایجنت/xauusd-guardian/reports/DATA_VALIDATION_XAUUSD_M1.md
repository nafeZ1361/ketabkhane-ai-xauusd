# XAUUSD M1 dataset validation

**Dataset:** `data/raw/XAUUSD_M1_201610030100_202610092354.csv`
**SHA-256:** `e539f77788859c25f6d8b53606f89e7e3531af1c46ff53207d9f0831dc2acb9e`
**Size:** 214,692,947 bytes
**Validator:** `scripts/validate_m1.py --sha256` → `evidence/data/xauusd_m1_validation.json`
**Verified:** 2026-12-03 (local automation), interpreter `C:/Python311/python.exe` 3.11.8

## 1. What was verified

The raw file was copied into `data/raw/` unchanged and the copy was proved identical to the
source by SHA-256 (both hashes computed independently and compared). The validator streams the
file once and reports structure, ordering, OHLC sanity, spread distribution, gap topology and
the local clock behaviour of the session. It never rewrites, samples or repairs the input.

| Check | Result |
|---|---|
| Rows | 3,489,359 |
| Range (local clock) | 2016-10-03 01:00:00 → 2026-10-09 23:54:00 (3,658 days) |
| Parse failures / short rows | 0 / 0 |
| Duplicate timestamps | 0 |
| Out-of-order rows | 0 |
| OHLC violations | 0 |
| Non-positive prices | 0 |
| Negative spreads | 0 |
| Weekend bars | 0 |
| Verdict | **PASS** (structural only) |

Coverage is 66.3% of a full 24/7 calendar, which is expected for a Mon–Fri instrument whose feed
omits minutes without ticks. The weekday histogram is even (673k–709k bars per weekday).

## 2. Data-quality findings

| Finding | Evidence | Consequence |
|---|---|---|
| **Real volume is unusable** | 3,251,252 of 3,489,359 bars (93.2%) report `vol = 0` | no volume-based feature may be built on this column; `tickvol` is the only activity proxy |
| **Spread tail is extreme** | p50 = 30 points, p95 = 50, p99 = 60, **max = 2005** (~$20), 57 zero-spread bars | cost modelling must use a capped or quantile spread, not the raw bar spread, or a single news spike dominates |
| Flat bars | 8,702 bars with high = low | harmless but inflates zero-range ATR inputs |
| Near-zero activity bars | 3 bars with `tickvol = 0` | negligible; flagged, not removed |
| Multi-day holes | 4 gaps ≥ 4 days: Sep 2017 (5.2 d), Jul 2017 (4.2 d), Sep 2017 (4.2 d), Dec 2017 → Jan 2018 (3.4 d) | these are provider outages, not holidays; any test spanning them must be reported as data-limited |
| Weekend gaps | 534 gaps > 24 h ≈ one per week | expected; the resampler must not "fill" them |

## 3. Timezone: not established by the file

The export carries no offset. Measuring the local clock instead of assuming it gives a mixed picture:

- The modal first bar of a day is `01:00:00` (1,435 days) or `01:01:00` (809 days); the modal last
  bar is `23:58:00` (1,295) or `23:54:00` (472).
- **169 days open before 01:00** (`00:00`–`00:05`), clustered in DST transition weeks
  (2016-10-31…11-04, 2017-03-13…15, 2026-03-25…27).
- The modal daily close shifts from `23:54:00` (2016-10 → 2018-07) to `23:58:00/23:59:00`
  (2018-08 onward), and the Friday close shifts from `22:54:00` to `22:58:00/22:59:00`.

A single continuous export with one session definition cannot shift its close clock by five minutes
and its Friday close by an hour. **The file is at best two concatenated exports with different
session/DST conventions.** The absolute UTC offset therefore cannot be derived from the data alone.

Status: `UNVERIFIED`. The project's existing assumption (Europe/Kyiv, EET/EEST, UTC+2/+3 via
`guardian.domain.market.broker_clock`) is recorded as an **assumption**, not as a verified fact.
Any conversion must be applied once, at ingestion, and never per row.

## 4. Missing broker specification

No artefact in the repository states the contract size, tick value, stops level, volume step, swap
rates, commission model or the server's DST rule for this instrument. Consequently:

- every USD figure produced from this data is **PROVISIONAL**;
- the fixed-volume risk contract (`RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md`) still lacks the confirmed
  `contract_size` and `tick_value` it needs to size a position;
- `stops_level` (10 points) seen in earlier Phase 1 preflight evidence is the only broker constant on
  record, and it concerns the live DEMO server, not this historical feed.

The exact field list is recorded in `data/metadata/xauusd_m1_2016_2026.json` under
`broker_specification.needed_fields`.

## 5. What this pass does not claim

- It does not establish that the feed matches any particular broker's execution prices.
- It does not establish the timezone, the symbol suffix, or that the file is a single continuous export.
- It does not validate any backtest result. A structurally clean file can still be financially wrong.

## 6. Next actions

1. Obtain the broker symbol specification for `XAUUSD.` (timezone + DST rule, contract size, tick
   value, stops level, volume step, swap, commission) and record it in `data/metadata/`.
2. Re-run `validate_m1.py` after any re-export; the SHA-256 pin makes drift detectable.
3. Build `data/processed/` from the raw file only through `guardian.domain.backtest.resample_m1_to_m5`
   (clock-aligned buckets, conservative max spread, gaps preserved), then validate alignment with
   `validate_m5_alignment`.
