# Implementation map

- `INDICATORS_INBOX/candles_legacy.pine`: source-faithful original candle script.
- `INDICATORS_INBOX/diy_custom_strategy_builder_zp_v1.pine`: source-faithful Pine v6 builder block; excludes unrelated trailing prose.
- `src/guardian/domain/indicators/candles.py`: pure candle predicates over closed bars.
- `src/guardian/domain/indicators/custom_builder_core.py`: reusable numeric primitives and range filter.
- `src/guardian/domain/indicators/builder_signals.py`: pure backtest signal composition.
- `tests/unit/test_indicator_function_port.py`: isolated unit tests.

Integration into the production Guardian signal/backtest service remains a separate reviewed step after the remaining indicator families and parity decisions are completed.