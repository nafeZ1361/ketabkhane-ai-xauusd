# 2026-12-12 — Volatility Oscillator isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 lines 2097–2110; default length 100.
- BASE: 5c7f17167fd9e2be1152fc7a6640737573b0fac8 on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Candle body (close-open), population standard deviation (ta.stdev default biased=true), strict body > stdev / body < -stdev signals.
- SOURCE QUIRK: This is a threshold comparison, not a crossover; current bar is included in the stdev window.
- TESTS: warm-up, population standard deviation, long/short direction, zero variance, prefix invariance, invalid inputs.
- MODULE BLOB: 142cb29477e8809fcfd981e55c4efd785a01d40d.
- TEST BLOB: e8de95cf84ce86ec22f255bcad4f870e72263d40.
- AUDIT BLOB: 10ac7472f3bfcc7236cf65ae701fb62cd66695a1.
- MAP BLOB: e3588da0caad64143be86c6a5e627a39c682ff78.
- STATE BLOB: beb56ea80b329bf47e252e8d60158efcb39f3732.
- TESTS: Not run locally; exact-head CI pending. No PASS claimed.
- LIMIT: Pure research helper only; no Pine runtime differential or production integration.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.
