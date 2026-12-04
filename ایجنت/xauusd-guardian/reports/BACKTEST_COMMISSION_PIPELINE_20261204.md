# Backtest-to-commission scenario pipeline — 2026-12-04

## Implemented bridge

Added `scripts/export_backtest_commission_deals.py`. It reads an offline backtest JSON report and an explicit per-trade lot map, then exports one OPEN and one CLOSE deal row per backtest trade using the report's UTC entry/exit timestamps. The generated CSV is accepted by `scripts/run_commission_scenarios.py --input-kind deals`.

The lot map schema is:

```csv
trade_index,volume_lots
0,0.01
1,0.02
```

Indices are zero-based and must cover every trade exactly once. Volumes must be positive finite decimals. Timestamps must be timezone-aware and whole-second precision. Missing/extra indices, duplicate indices, invalid volume, naive timestamps, and exit-before-entry are rejected.

## Reproducible command sequence

Run the reference backtest with flat commission set to zero so its result is not already charged a separate commission assumption:

```powershell
python scripts/backtest.py --db data/guardian.sqlite3 --symbol XAUUSD. --point-size 0.01 --slippage-points 1 --commission-per-round-trip 0 --out reports/backtest_no_commission
```

Prepare `reports/trade_lots.csv` using explicit lot sizes derived from a separately approved sizing rule or an explicitly declared research scenario. Do not copy example values above as approved project values.

Export deal legs:

```powershell
python scripts/export_backtest_commission_deals.py --backtest-report reports/backtest_no_commission/report.json --trade-lots reports/trade_lots.csv --out reports/backtest_commission_deals.csv
```

Calculate the fee sensitivities:

```powershell
python scripts/run_commission_scenarios.py --input reports/backtest_commission_deals.csv --input-kind deals --out reports/backtest_commission_scenarios.json
```

## Important scope limits

- The accepted reference backtest uses one abstract unit and does not infer a real lot size. The lot map is therefore mandatory and cannot be fabricated from the OHLC data.
- The exporter creates fee-input deal legs; it does not change the original backtest P/L or automatically subtract the resulting daily fees from its metrics. A subsequent accounting integration must reconcile daily fee totals to each trade/day before reporting fee-adjusted P/L.
- The public Standard commission rule remains provisional for AronMarkets-Demo applicability and effective only from 2025-08-17. Zero and flat-rate cases are sensitivities, not broker confirmations.
- The current broker-day conversion uses a provisional historical EU-DST model. The live 2026-12-04 probe supports UTC+2 for the observed winter date only; it does not validate past DST dates.
- No account history, positions, deals, balance, equity, margin, or other financial fields are read. No MT5 connection or order action is performed by this pipeline.
- The M1 price dataset contains no trade lots and cannot supply the lot map.

## Validation

Unit tests cover explicit two-sided OPEN/CLOSE generation, deterministic UTC epoch conversion, complete index mapping, missing mapping refusal, naive timestamp refusal, and non-positive lot refusal. CI status is pending for the final branch head after this addition.


## CI correction note

An initial CI run exposed that an empty lot-map file was rejected as a missing-header error before the intended missing-index check. The loader was corrected to validate CSV headers independently from row count, so an empty but correctly headed map now fails with the explicit missing-trade-index diagnostic. The test regex was also changed to a raw string to avoid a Python invalid-escape warning. Final-head CI is pending; no PASS is claimed until it completes on the exact branch HEAD.
