# Data source — XAUUSD M1 (owner-provided)

- Source file: `C:\Users\User\Desktop\ایجنت\XAUUSD._M1_200803110200_202612042354.csv` (196906305 bytes)
- Owner-provided: **YES** (declared 2008-03-11 → 2026-12-04)
- Symbol: `XAUUSD.` (M1)
- Imported rows: 3238308
- Malformed rows skipped: 0
- OHLC invariant violations: 0
- First bar: server 2008-03-11 02:00:00 / UTC 2008-03-11 00:00:00+00:00
- Last bar: server 2026-12-04 23:54:00 / UTC 2026-12-04 21:54:00+00:00
- Output: `data/XAUUSD_M1.csv` (352345112 bytes)
- SHA-256: `e87db8f4268de3cb9d423e5d43a74c7ca548a3d56db5b15f167eafd9625f79f4`

## Timezone

The source stores server wall-clock timestamps. `time_server_epoch` keeps the raw
epoch encoding, `time_server` renders the wall clock, and `time_utc` applies the
modelled EU DST rule (UTC+2 winter, UTC+3 summer) from
`guardian.domain.market.broker_clock`. The model is not a per-year measured
offset; a probe that disagrees must block downstream use.

## Costs

- Spread: per-bar `spread` column from the source (points); variable.
- Commission: **UNKNOWN**. Conservative default for the reference run: 0,
  explicitly documented as an assumption.
- Slippage/swap: **UNKNOWN**.

## Limitations

- The CSV is local only: `*.csv` is gitignored and the file exceeds 5 MB.
- Provenance beyond "owner-provided" is not independently verified.
- Gaps are preserved; nothing is interpolated or repaired.
- No account, order or position API was used.
