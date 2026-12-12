# 2026-12-12 — EMA seed/warm-up parity audit correction

- ROLE: Indicator-port auditor · ACTOR: ChatGPT GitHub MCP session.
- BASE: 2c8c625145141aaa0854037255a899aea5cb3450 on work/guardian-indicator-port-phase11-accepted-20261210.
- FINDING: The generic Python ema() helper uses an SMA seed and emits None before n values. The Pine v6 source ma_function calls ta.ema (source lines 82–90). The existing test pins only Python behavior and cannot establish v6 parity.
- DECISION: Mark generic ema() seed/warm-up parity NOT VERIFIED. No implementation change was made because the exact v6 initialization behavior has not been established from a trusted fixture.
- AUDIT BLOB SHA: 9aeea783a5bfd5be252db816b106afadbbf43c02.
- TEST COMMENT BLOB SHA: 9167f66d154d04e5934491a52643d3f6e9f579fb.
- STATE BLOB SHA: 38b3cf701e9361f3534188c01666b9f93084dae3.
- SAFETY: Do not use this helper to claim EMA-family parity or implement EMA Cross until a trusted Pine v6 fixture resolves the seed/warm-up behavior.
- TESTS: No code behavior changed; no local tests run. Exact-head CI is pending for the test-file comment update.
- SAFETY BOUNDARY: No MT5/account/order/DEMO/LIVE operation; no merge.
