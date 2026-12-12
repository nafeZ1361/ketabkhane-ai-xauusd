# 2026-12-12 — CCI isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 CCI block; rolling SMA and ta.dev; defaults length 20, bands +100/-100.
- BASE: 2db767ae42e914a15fbd07df56770b9c56ce3266 on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Added rolling CCI formula using mean absolute deviation, strict upper/lower signals, and unavailable warm-up/zero-deviation values.
- TESTS: Formula fixture, strict threshold, long/short direction, zero deviation, prefix invariance, invalid period/source/threshold.
- MODULE BLOB: abf089d5ec845c2a7976eec55f8b77010588fa08.
- TEST BLOB: cf17150ebb333544848a40d4d1b6354058970472.
- AUDIT BLOB: 515c99672a95a8c8752c75083483f61793c17795.
- MAP BLOB: dd76456173c08c54e63b97fa164873bdb4a79b72.
- STATE BLOB: bf33d19fbcdcb0339088c8d1a50c942c64d79c52.
- TESTS: Not run locally; exact-head CI pending. No PASS claimed.
- LIMIT: Pure research helper only; no Pine runtime differential or production integration.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.
