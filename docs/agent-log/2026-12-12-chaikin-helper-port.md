# 2026-12-12 — Chaikin Money Flow isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 lines 1897–1909; default period 20, minimum 1; AD multiplier and rolling MF/volume ratio at 1905–1906; strict directional signals at 1908–1909; leading selection 4109–4110.
- BASE: a1d6143df7117b96e888d4b8800e89c643000e46 on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Added pure rolling Chaikin Money Flow over closed OHLCV inputs, with strict positive/negative signals, warm-up None, and zero-volume denominator None.
- VALIDATION: Five focused test functions for arithmetic, signal directions, zero-neutral, zero range/volume, prefix invariance, and input validation.
- MODULE BLOB SHA: 33b915823c8f3cfd8159f34f1735b8f2104170f8.
- TEST BLOB SHA: a0acedc06473d8d9360a7ab79cce81c51d62ebc3.
- AUDIT BLOB SHA: 96e875efe5f9086748a3fab5f09dae2c849bd9ec.
- MAP BLOB SHA: 2b835abae48442ac542cf218ac331b16fba53c7e.
- STATE BLOB SHA: 1a4ff9c375b545fbdd61c4e77875fce8bd111b6d.
- TESTS: NOT RUN locally; exact-head CI pending. No PASS claimed.
- LIMIT: Helper-level only; caller supplies closed OHLCV; no Pine runtime differential, production integration or independent Inspector.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.


## CI result
- Exact tested SHA: 96d07475bb2ecf7e6ed9860e3b5a8f8dd831ab93.
- Guardian CI run 49019422144 / job 150777237280: SUCCESS; tests and compile succeeded; pytest reached 100%.
- Windows windows-latest, CPython 3.11.9 x64. No numeric pytest count in retained log.
- No Pine runtime differential, independent Inspector or production integration.
