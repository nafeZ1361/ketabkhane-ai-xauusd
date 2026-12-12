# 2026-12-12 — Donchian Trend Ribbon isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: INDICATORS_INBOX/diy_custom_strategy_builder_zp_v1.pine, dchannel(len) lines 1485–1492; dlen=15 line 1488; leading selection lines 4032–4034.
- BASE: 2ec48e73de020c96cccd3a852e7533f30177dd97 on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Added a pure helper that compares the current close against the previous period's highest high / lowest low, carries the previous trend when neither strict breakout occurs, and emits 0 during warm-up.
- VALIDATION: Added tests for warm-up, strict equality boundary, long breakout, state carry, short reversal, prior-window semantics, prefix independence and invalid inputs.
- MODULE BLOB SHA: 3d2d5c241eb551c27330b0903209d848d2b17efc.
- TEST BLOB SHA: 3aebdac30c32b7c35c7b4f14a20126f5edcbe54f.
- AUDIT BLOB SHA: 43c055bc8919273451af793189772f81945df269.
- MAP BLOB SHA: 206d682b31ad036fa8d924d01194ae824d9a76b6.
- STATE BLOB SHA: f5369b0cfdd2166914fe8e200760c4ff012a5568.
- TESTS: NOT RUN locally in this remote-only session. Exact-head CI pending; no PASS or acceptance claimed.
- LIMIT: Pure research helper only. No SignalService/backtest wiring, no Pine runtime differential test, no broker/account/order capability.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.
