# Data source — XAUUSD M1

- Source terminal: `C:\Program Files\Aron Markets MT5\terminal64.exe` (build 6230)
- Symbol: `XAUUSD.` (digits 2, point 0.01)
- Timeframe: M1
- Requested window (UTC): latest available bars
- Requested window (server wall): latest 80000 bars → now
- Extraction time (UTC): 2026-12-06T16:47:29.915082+00:00
- Bars: 80000
- First bar: server 2026-09-15 17:07:00 / UTC 2026-09-15 14:07:00+00:00
- Last bar: server 2026-12-04 23:54:00 / UTC 2026-12-04 21:54:00+00:00
- File: `C:/Users/User/Desktop/ایجنت/repo_check/ایجنت/xauusd-guardian/data/XAUUSD_M1.csv` (8795703 bytes)
- SHA-256: `cb953b650aea646db1221d9dec5bb890960ee32cdf12f33905659b5e05d7dae9`

## Timezone

MT5 stores server wall-clock timestamps. This export keeps the raw epoch in
`time_server_epoch`, renders the server wall clock in `time_server`, and derives
`time_utc` with the modelled EU DST rule (UTC+2 winter, UTC+3 summer) from
`guardian.domain.market.broker_clock`. The model is not a per-year measured
offset; a probe that disagrees with it must block any downstream use.

## Costs

- Spread: per-bar `spread` column from MT5 (points); it is variable and not a
  constant assumption.
- Commission: **UNKNOWN** for this account. No number is invented here.
- Slippage/swap: **UNKNOWN**. Must be an explicit parameter in any backtest.

## Limitations

- The CSV is local only: `*.csv` is gitignored and the file exceeds the 5 MB
  repository limit. Only this document and the export script are committed.
- No account, balance, equity, margin, profit, order, position or trade API was
  called.
- Gaps are preserved as gaps; nothing is interpolated, sorted or repaired.
