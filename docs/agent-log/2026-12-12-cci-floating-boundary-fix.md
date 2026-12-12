# 2026-12-12 — CCI floating-point boundary test correction

- BASE: a8792b1dbdad9983adb7b33afbc61b296cbfe42e on work/guardian-indicator-port-phase11-accepted-20261210.
- CI run 49018622815 failed only in the CCI strict-threshold test. The theoretical 100.0 boundary was represented slightly above 100.0 in binary floating-point, so a literal threshold assertion incorrectly expected no signal.
- Corrected the test to use the exact computed CCI value as the threshold, then assert strict equality is not a signal. Added the mirrored short-side boundary assertion.
- Production CCI implementation unchanged. This corrects the test oracle, not the trading rule.
- TEST BLOB: 60d71a9493f5f81994de8d96a2402e4e326541e0.
- Prior failed CI: https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49018622815.
- New exact-head CI pending; no PASS claimed.
- No production wiring, MT5/account/order/DEMO/LIVE action, or merge.
