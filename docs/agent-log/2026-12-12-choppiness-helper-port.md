# 2026-12-12 — Choppiness Index isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 CI limit input line 247; calculation lines 2200–2210.
- BASE: fb3a2b27e3f582defdb713d9a8850484ff3ec08c on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Rolling sum of ATR(1)/true range, high-low window range, base-10 log index, strict shared filter below the configured limit.
- SOURCE QUIRK: The same ci_filter is applied to both long and short confirmations; it is not directional.
- TESTS: formula, strict limit equality, warm-up, period-one/zero-range fail-closed, prefix invariance, invalid inputs.
- MODULE BLOB: 32961c26b8a8be2b345bebc77da696510b1a2d54.
- TEST BLOB: 2955b24ff9a305bbc402a4355ce116e9b69cbf7f.
- AUDIT BLOB: 3af999e2645b6a10f2a8bdfe726a0f54b291a825.
- MAP BLOB: f630238087da0d6c5486fd22a658dbcbb7e59010.
- STATE BLOB: acab133013116d6f710fa8d2147f40edc0cac891.
- TESTS: Not run locally; exact-head CI pending. No PASS claimed.
- LIMIT: Pure research helper only; no Pine runtime differential or production integration.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.
