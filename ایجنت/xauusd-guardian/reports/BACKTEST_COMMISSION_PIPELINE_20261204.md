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

Generate `reports/trade_lots.csv` with `scripts/generate_research_lot_map.py`. Choose exactly one explicit research mode; no parameters have defaults. Fixed mode requires `--fixed-lots <value>`. Risk mode requires `--capital-usd`, `--risk-percent`, `--contract-size`, `--lot-step`, `--min-lots`, and `--max-lots`. Both modes also require `--metadata-out`. Example command shapes (values intentionally omitted):

```powershell
python scripts/generate_research_lot_map.py --backtest-report reports/backtest_no_commission/report.json --mode fixed --fixed-lots <EXPLICIT_RESEARCH_LOTS> --out reports/trade_lots.csv --metadata-out reports/trade_lots_metadata.json
python scripts/generate_research_lot_map.py --backtest-report reports/backtest_no_commission/report.json --mode risk --capital-usd <SYNTHETIC_RESEARCH_CAPITAL_USD> --risk-percent <RESEARCH_RISK_PERCENT> --contract-size <VERIFIED_OUNCES_PER_LOT> --lot-step <VERIFIED_LOT_STEP> --min-lots <VERIFIED_MIN_LOTS> --max-lots <VERIFIED_MAX_LOTS> --out reports/trade_lots.csv --metadata-out reports/trade_lots_metadata.json
```

Risk mode requires a stop on every trade. It floors to lot step and refuses to round up to minimum or clamp above maximum. The metadata sidecar labels the result research-only. No value is preselected or treated as an approved project policy.

Export deal legs:

```powershell
python scripts/export_backtest_commission_deals.py --backtest-report reports/backtest_no_commission/report.json --trade-lots reports/trade_lots.csv --out reports/backtest_commission_deals.csv
```

Calculate the fee sensitivities:

```powershell
python scripts/run_commission_scenarios.py --input reports/backtest_commission_deals.csv --input-kind deals --out reports/backtest_commission_scenarios.json
```

## Current execution status

- Bridge implementation and its validation tests are present.
- Research lot-map generator supports explicit fixed-lot and stop-distance risk-sensitivity modes; both write a research-only metadata sidecar. No parameters are preselected.
- CI workflow run **1480: SUCCESS** on commit prefix `2237f1d` (reported exact branch-head result, 2026-12-04).
- No lot map has been supplied or generated; commission scenarios have therefore **not been run against the backtest**.
- Status: `NOT_RUN_MISSING_EXPLICIT_LOT_MAP`.
- No fee-adjusted P/L, expectancy, profit factor, drawdown, or win rate is claimed.



## 2026-12-04 broker-spec reconciliation and baseline research scenario

The earlier statement that contract size and lot grid were wholly unverified is superseded by the read-only MT5 capture recorded in `reports/BROKER_SPECIFICATION_REPORT.md` and its raw evidence manifest. That capture identifies `AronMarkets-Demo`, USD account currency, and symbol `XAUUSD.` and records:

| Input | Captured value | Evidence status |
|---|---:|---|
| Contract size | 100 troy ounces / lot | VERIFIED from this DEMO terminal's `symbol_info` |
| Tick size | 0.01 USD/oz | VERIFIED |
| Tick value | 1.00 USD / tick / lot | VERIFIED |
| Volume minimum | 0.01 lot | VERIFIED |
| Volume step | 0.01 lot | VERIFIED |
| Volume maximum | 10.00 lots | VERIFIED |

For this symbol, a price move of $1.00/oz corresponds to $100 gross P/L per 1.00 lot, before fees, swap, spread and slippage. This follows both the captured contract size and tick-value cross-check. Do not substitute generic XAUUSD assumptions for this server-specific capture.

**Baseline research sizing is now fixed-volume 0.01 lot per trade.** This is the broker-captured minimum tradable volume and is selected only as a reproducible minimum-size research baseline. It is not a risk recommendation, not an approved live/DEMO policy, and does not claim that 0.01 is optimal. No capital amount or risk percentage is invented. Do not use risk mode until a separately approved research capital/risk scenario is supplied.

Reproducible command after the offline backtest report exists:

```powershell
python scripts/generate_research_lot_map.py --backtest-report reports/backtest_no_commission/report.json --mode fixed --fixed-lots 0.01 --out reports/trade_lots_001.csv --metadata-out reports/trade_lots_001_metadata.json
python scripts/export_backtest_commission_deals.py --backtest-report reports/backtest_no_commission/report.json --trade-lots reports/trade_lots_001.csv --out reports/backtest_commission_deals_001.csv
python scripts/run_commission_scenarios.py --input reports/backtest_commission_deals_001.csv --input-kind deals --out reports/backtest_commission_scenarios_001.json
```

The backtest JSON is not committed in the repository (the processed data directory is empty and the raw M1 source is intentionally excluded from Git). Therefore the per-trade map and fee run cannot be materialized from this GitHub checkout alone. Run the above commands in the local Guardian workspace that has the validated dataset and generated backtest report; do not fabricate trade rows.

The public Standard XAUUSD commission schedule remains a **provisional scenario** for the DEMO server: 0 USD/lot/side when daily two-sided volume is <=10 lots; if above 10, 5 USD/lot/side on the entire daily volume. The account tier is owner-confirmed Standard, but DEMO schedule applicability/effective dates still require broker confirmation. Keep gross P/L and fee sensitivities separate until that is resolved.

Source/evidence pointers:
- Server-specific capture and SHA manifest: `reports/BROKER_SPECIFICATION_REPORT.md`, `data/metadata/broker_spec_xauusd.json`, `data/metadata/broker_source_manifest.json`, `evidence/broker_spec_20261204T091833Z.json`.
- Public Aron Standard conditions: https://arongroups.co/standard-account/ and https://arongroups.co/trading-accounts/.
- Official Aron MT5 symbol-specification training material also lists XAUUSD contract size 100: https://dl.aron-groups.co/support/En/Training/How_to_Add_Symbols_in_MetaTrader_5_PC_version.pdf

## Important scope limits

- The accepted reference backtest uses one abstract unit and does not infer a real lot size. The lot map is therefore mandatory and cannot be fabricated from OHLC data.
- The current backtest engine's P&L, expectancy and drawdown are raw price units per abstract unit, not USD or account-currency values. The USD conversion path must be separately validated against XAUUSD contract size, lot size, quote currency and the broker's contract specification before commission can be deducted from USD P/L.
- The exporter creates fee-input deal legs; it does not change original backtest P/L or automatically subtract daily fees from its metrics. A later accounting integration must allocate each broker-day fee to its constituent trade legs and must preserve the daily threshold rule.
- The public Standard commission rule remains provisional for AronMarkets-Demo applicability and effective only from 2025-08-17. Zero and flat-rate cases are sensitivities, not broker confirmations.
- The current broker-day conversion uses a provisional historical EU-DST model. The live 2026-12-04 probe supports UTC+2 for the observed winter date only; it does not validate past DST dates.
- No account history, positions, deals, balance, equity, margin, or other financial fields are read. No MT5 connection or order action is performed by this pipeline.
- The M1 price dataset contains no trade lots and cannot supply the lot map.

## Validation

Unit tests cover explicit two-sided OPEN/CLOSE generation, deterministic UTC epoch conversion, complete index mapping, missing mapping refusal, naive timestamp refusal, and non-positive lot refusal.

## CI correction note

An initial CI run exposed that an empty lot-map file was rejected as a missing-header error before the intended missing-index check. The loader was corrected to validate CSV headers independently from row count, so an empty but correctly headed map now fails with the explicit missing-trade-index diagnostic. The test regex was also changed to a raw string to avoid a Python invalid-escape warning. Both corrections are included in the CI-verified head above.
