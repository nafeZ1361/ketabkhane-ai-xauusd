# 2026-12-12 — Stochastic isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 mode selector line 257; Stochastic block lines 2761–2790.
- BASE: facc99ceea1e333eca21f68ac78b92646c7267de on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Rolling raw %K, Pine-style NA-skipping SMA smoothing of K and D, and exact three source signal modes.
- SOURCE QUIRK: request.security uses timeframe.period, so the helper consumes supplied chart-timeframe bars without extra MTF resampling.
- TESTS: warm-up and K/D formula, NA-skipping SMA after zero-range bar, three modes, OB/OS crossover conditions, zero-range fail-closed, prefix invariance, invalid inputs.
- MODULE BLOB: 77b26dac1122f8aaa40dd0704efca0d8809f1d19.
- TEST BLOB: 9b3a433b5e845b88dcf86211e9f5403b58f3895b.
- AUDIT BLOB: 9ac28fc650da092bc6f329ed49cd87e1f51669d0.
- MAP BLOB: ff07deaaf88ba5e12a628a3b5d4dd850edc5f837.
- STATE BLOB: 48e358191c7cf518f61ff7d8baa65d613b29b29b.
- TESTS: Not run locally; exact-head CI pending. No PASS claimed.
- LIMIT: Pure research helper only; no Pine runtime differential or production integration.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.


## Follow-up correction
- Source review found overbought/oversold bounds were not enforced; they now require integer 50–90 / 10–50, matching Pine inputs.
- NA-skipping SMA now uses a bounded deque (O(period) auxiliary memory) instead of retaining the entire history.
- No signal formula changed. Exact-head CI pending.
