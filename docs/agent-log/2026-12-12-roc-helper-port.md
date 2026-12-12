# 2026-12-12 — Rate of Change (ROC) isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 lines 1865–1875; default period 9, minimum 1; formula at 1873; strict signals at 1874–1875; leading selection at 4036–4038.
- BASE: 44eeba202845fd99666dcfdb7fa903531ec2fef7 on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Added a pure helper for percent change from the prior period source value, strict positive/negative signals, warm-up None, and fail-closed zero denominator.
- TESTS: Added five focused cases for arithmetic/signs, zero change, zero denominator, prefix invariance, and invalid inputs.
- MODULE BLOB SHA: eb5a9c6231660481322323a6221476581271fec3.
- TEST BLOB SHA: e59abef22c19c0084a7c289c520f84bbce3a5900.
- AUDIT BLOB SHA: 1ff1583b01dccf2c56ad6edc61630f1412d432e6.
- MAP BLOB SHA: dede89807762372bc051488d65959f92f9833bef.
- STATE BLOB SHA: 7c5f2fc9be9ba6a526421862befa69fe30dd4c54.
- TESTS: NOT RUN locally. Exact-head CI pending; no PASS or acceptance claimed.
- LIMIT: Helper-level only; no TradingView runtime differential test, no production wiring.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.
