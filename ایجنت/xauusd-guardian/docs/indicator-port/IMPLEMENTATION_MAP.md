# Implementation map

- `INDICATORS_INBOX/candles_legacy.pine`: supplied candle-pattern source.
- `INDICATORS_INBOX/diy_custom_strategy_builder_zp_v1.pine`: supplied Pine v6 Builder source with unrelated leading text removed.
- `src/guardian/domain/indicators/candles.py`: pure candle predicates over closed bars with finite OHLC checks.
- `src/guardian/domain/indicators/custom_builder_core.py`: reusable numeric primitives and range filter with finite market-input checks plus the explicit source `smooth` switch (D-059).
- `src/guardian/domain/indicators/builder_signals.py`: pure backtest signal composition.
- `src/guardian/domain/indicators/donchian.py`: pure Donchian Trend Ribbon state helper over caller-supplied closed OHLC arrays; not wired into production signal generation.
- `src/guardian/domain/indicators/roc.py`: pure Rate of Change values and strict long/short signal helper over caller-supplied closed source values; not wired into production signal generation.
- `src/guardian/domain/indicators/cci.py`: pure CCI values and strict threshold signals over caller-supplied closed source values; not wired into production signal generation.
- `src/guardian/domain/indicators/awesome_oscillator.py`: pure AO/AC values and the three source-mode signal predicates over caller-supplied closed `hl2`; not wired into production signal generation.
- `src/guardian/domain/indicators/chaikin.py`: pure Chaikin Money Flow values and strict positive/negative signal helper over caller-supplied closed OHLCV bars; not wired into production signal generation.
- `src/guardian/domain/indicators/stochastic.py`: pure smoothed %K/%D and the three source-mode signal predicates over caller-supplied closed chart-timeframe OHLC bars; not wired into production signal generation.
- `src/guardian/domain/indicators/choppiness.py`: pure Choppiness Index and shared strict threshold confirmation filter over caller-supplied closed OHLC bars; not wired into production signal generation.
- `src/guardian/domain/indicators/volatility_oscillator.py`: pure candle-body population-standard-deviation thresholds over caller-supplied closed open/close bars; not wired into production signal generation.
- `src/guardian/domain/indicators/dpo.py`: pure centered/uncentered DPO and strict positive/negative predicates over caller-supplied closed close values; history-offset coercion still requires Pine runtime differential.
- `tests/unit/test_indicator_function_port.py`: focused unit tests; not yet independently accepted.
- `docs/indicator-port/AUDIT_2026-12-12.md`: source-by-source audit of the implemented slice, D-059 range-filter follow-up, confirmed source defects, lookahead risks and remaining divergences.

Production signal/backtest integration remains blocked until complete family coverage, Pine parity, no-lookahead tests, full Guardian CI and independent Inspector acceptance.
