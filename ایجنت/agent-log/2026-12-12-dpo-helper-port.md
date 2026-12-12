# 2026-12-12 — DPO isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 DPO lines 2114–2129; default length 10, centered false.
- BASE: a7a24c015e551dcafc55522f1b87f2d0cbacf27b on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Centered/uncentered DPO, historical SMA/close offsets, strict positive/negative predicates.
- NOT VERIFIED: Pine history-offset coercion for period / 2 + 1; Python currently uses period // 2 + 1. No parity claim until trusted Pine runtime fixture.
- TESTS: both modes, warm-up, direction, prefix invariance, invalid inputs.
- MODULE BLOB: 0fd0d62cdfbb0b00e3c7cab7ff6771e1c280c0e5.
- TEST BLOB: eef8917de8fb0bf8e2b33ad65c7192da39414ef2.
- AUDIT BLOB: cc64f3d3c24077745ba7b8c6e8efdb3590dd3e8e.
- MAP BLOB: 603d36556359e8c2364dbc0af60f1be2c62e4a83.
- STATE BLOB: b41ebcea1a633d9a39d9870b9bd217421bef1d3c.
- TESTS: Not run locally; exact-head CI pending. No PASS claimed.
- LIMIT: Pure research helper only; no production integration.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.
