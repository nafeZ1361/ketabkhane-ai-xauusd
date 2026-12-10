# Pine Indicator Function Port — status and audit

## Source hygiene
The source file contained unrelated Persian request text and Guardian PR #37 report beginning after the second script's final plot. These were excluded from the clean source artifact. The two preserved Pine blocks are `INDICATORS_INBOX/candles_legacy.pine` and `INDICATORS_INBOX/diy_custom_strategy_builder_zp_v1.pine`.

## Implemented first slice
- Pure closed-bar candle-pattern evaluator for all 15 named predicates.
- Reusable SMA, EMA, RMA, WMA, VWMA, HMA, conditional EMA/SMA/stdev, True Range, range-size and Type 1/Type 2 range-filter primitives.
- Builder signal-composition state machine: leading condition + selected confirmations + consecutive-leading expiry + alternate state.
- Isolated tests cover warm-up, no-lookahead, closed bars, chronology, range calculations, composition and fail-closed validation.

## Confirmed source findings
1. Hammer, Inverted Hammer and Hanging Man use signed `(open-close)` instead of `abs(open-close)` in source. Preserved for parity; correction requires separate versioned behavior.
2. QQE Mod leading switch assigns `isqqeabove` to both long and short at source lines 4154–4156, despite `isqqebelow` existing. Confirmed directional defect; corrected adapter must use `isqqebelow` for short.
3. DV is a volatility/regime gate (`dvup`) on both sides; do not assume it's a directional signal. Choppiness is similarly a one-sided regime filter.
4. Signal expiry tooltip claims delayed confirmation, but actual `longCond`/`shortCond` are same-bar conjunctions; count is consecutive leading bars and accepted while `count <= signalexpiry`.
5. Alternating mode begins with `CondIni=0`, suppressing the first direction until an opposite state has been seeded.
6. `request.security(... lookahead_on)` appears in the pivot block; higher-timeframe pivot values need confirmed-bar alignment before backtesting. Pivot-high/low functions also require right-side confirmation.

## Not yet ported
The complete builder is 4,468 lines. Remaining families include RQK, Supertrend, Half Trend, Ichimoku/SuperIchi, TSI, TDFI, trendline breakout, range detector, Heiken-Ashi oscillator, Donchian, Stochastic, RSI variants, VWAP, CCI, EMA crosses, B-Xtrender, Bull/Bear Power, DPO, Bollinger oscillator, Chandelier Exit, DMI/ADX, PSAR, MACD, SSL, WAE, Chaikin, Vortex, STC, AO, volatility oscillator, Wolfpack, QQE, Hull, volume/PVSRA, zones, FVG, sessions, pivots, Fibonacci/ZigZag. No claim of full port or profitability is made.

## Backtest contract
Use Guardian MarketBar/UTC, reject forming or malformed bars, compute only from current/past bars, align higher-timeframe features only after close, and timestamp pivots at confirmation. Keep source-parity and corrected strategies versioned separately. Execution modelling (bid/ask, spread, commission, slippage, gaps, session) must use verified broker data. No MT5/order/account interface belongs in these indicator modules.

## Verification boundary
This initial slice was tested in an isolated stdlib + pytest environment only. Guardian full suite, Windows Python 3.11.8 environment, CI and independent Inspector have not been run; no PASS/acceptance is claimed.