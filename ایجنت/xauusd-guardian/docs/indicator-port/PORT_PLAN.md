# Pine Indicator Function Port — Phase 11 accepted-line transfer

## Branch and scope
This port is transferred onto the current Guardian line rooted at `work/phase12-inspector-trust-boundary-20261210`, which records Phase 11 acceptance under D-056. It is not based on the stale Phase 11 candidate branch. The transfer does not merge or modify the protected/default branch.

## Source hygiene
The Builder Pine source had an unrelated Persian word prefixed to its first comment. The prefix was removed; source logic is otherwise retained. Only the two supplied Pine scripts are included. No credentials, account data, or market datasets are added.

## Implemented first slice (still a draft)
- Source-faithful candle-pattern evaluator over closed, chronologically ordered bars.
- SMA, EMA, RMA, WMA, VWMA, HMA, conditional EMA/SMA/stdev, True Range, range-size and Type 1/Type 2 range-filter primitives.
- Builder signal composition with selected same-bar confirmations, consecutive-leading expiry and alternating state.
- Fail-closed finite-value checks added at the candle and range-calculation boundaries.

## Confirmed source findings
1. Hammer, Inverted Hammer and Hanging Man use signed `(open-close)` instead of `abs(open-close)` in source. Preserved for parity; any correction must be separately versioned.
2. QQE Mod leading switch assigns `isqqeabove` to both long and short at source lines 4154–4156, despite `isqqebelow` existing. Confirmed source defect; corrected adapter must be separately versioned and tested.
3. DV is a volatility/regime gate (`dvup`) on both sides; do not assume it's directional. Choppiness is also a regime filter.
4. Expiry tooltip describes delayed confirmation, but actual `longCond`/`shortCond` are same-bar conjunctions; the counter is consecutive leading bars and accepted while count is within the configured limit.
5. Alternating mode begins with `CondIni=0`, suppressing the first direction until an opposite state has been seeded.
6. Pivot code uses `request.security(... lookahead_on)`; higher-timeframe pivot values require confirmed-bar alignment before backtesting. Pivot highs/lows require right-side confirmation.

## Remaining work
The Builder includes many unported families (RQK, Supertrend, Half Trend, Ichimoku/SuperIchi, TSI, TDFI, trendline breakout, range detector, Heiken-Ashi oscillator, Donchian, Stochastic, RSI variants, VWAP, CCI, EMA crosses, B-Xtrender, Bull/Bear Power, DPO, Bollinger oscillator, Chandelier Exit, DMI/ADX, PSAR, MACD, SSL, WAE, Chaikin, Vortex, STC, AO, volatility oscillator, Wolfpack, QQE, Hull, volume/PVSRA, zones, FVG, sessions, pivots, Fibonacci/ZigZag). No claim of full port or profitability is made.

## Verification boundary
This commit is a source-transfer and hardening draft. GitHub CI and Guardian full-suite results must be checked on this exact head. Independent Inspector acceptance is still required. No integration into the live signal path, MT5 access, account access, DEMO execution or order capability is added.
