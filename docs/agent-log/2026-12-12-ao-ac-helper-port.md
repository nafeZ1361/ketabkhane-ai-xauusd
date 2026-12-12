# 2026-12-12 — Awesome Oscillator / AC isolated helper port

- ROLE: Indicator-port engineer · ACTOR: ChatGPT GitHub MCP session.
- SOURCE: DIY Builder Pine v6 mode selector line 228; AO/AC block lines 2277–2307.
- BASE: 96d07475bb2ecf7e6ed9860e3b5a8f8dd831ab93 on work/guardian-indicator-port-phase11-accepted-20261210.
- IMPLEMENTATION: Fixed standard AO 5/34, configurable AC residual, and exact predicates for Zero Line Cross, AC Zero Line Cross and AC Momentum Bar.
- SOURCE QUIRK: The source's two named Cross modes are not cross-event tests; their actual level/momentum predicates are preserved. Unused source diff/reverse variables omitted.
- TESTS: warm-up, AO defaults, AC custom periods, all modes, prefix invariance, invalid inputs.
- MODULE BLOB: 995cd55810ed4d425a34ac3d4dbb89b0e36e73b0.
- TEST BLOB: 8ffc5ee8246c1f45159e700feb3060854df3a892.
- AUDIT BLOB: 49505c5bd37829d1400465ade1d2ec2ad547b895.
- MAP BLOB: 42591760cf4b6cef6dfc09c733a936743a3298e3.
- STATE BLOB: f07813269984182746716a00c27d3559f80c0e83.
- TESTS: Not run locally; exact-head CI pending. No PASS claimed.
- LIMIT: Pure research helper only; no Pine runtime differential or production integration.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.


## CI result
- Exact tested SHA: 4c1247722585beb741efe6e5e10501f28b09aef5.
- Guardian CI run 49019600984 / job 150777795321: SUCCESS; tests and compile succeeded; pytest reached 100%.
- Windows windows-latest, CPython 3.11.9 x64. No numeric pytest count in retained log.
- Source code checks AO/AC levels and momentum, not actual cross events; this source quirk is preserved.
- No Pine runtime differential, independent Inspector or production integration.
