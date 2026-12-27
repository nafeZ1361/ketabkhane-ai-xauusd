# Feature Inventory

Implementation commit: `3058c17fcab7adfb993c960a6db608d70ee86772`.

| Feature | Definition / source | Lookback and availability | Leakage assessment / test |
|---|---|---|---|
| ATR-proxy volatility ratio | Mean high-low short window / mean high-low long window | Up to 14/50 bars ending at current bar | Causal slices; no future bars. Full numerical reference audit remains open. |
| Normalized price slope | OLS slope of closes over trailing window / mean price | Up to 20 bars ending at current bar | Causal; no future bars. |
| Range compression | Trailing high-low span / short ATR proxy | Up to 20 bars | Causal; denominator zero fallback requires review. |
| Lag-1 return autocorrelation | Autocorrelation of trailing close returns | Up to 20 bars | Causal; small-sample interpretation required. |
| FracDiff | Fixed-threshold binomial weights applied to current/past prices | Width derived from `d` and threshold, not dataset length | Prefix-stability regression passes; warm-up uses available past weights only. |
| Supertrend bands/trend | TR and causal Wilder-style smoothing | Period 10 default | Prefix-stability regression fixed and passes. |
| Returns/volume/spread/time features | Not fully implemented as a validated feature schema | — | NOT_STARTED; no feature-count inflation claimed. |

A complete feature schema with dataset version, availability timestamp, source provenance, and per-feature leakage approval is still required.
