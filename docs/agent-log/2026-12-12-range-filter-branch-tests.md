# 2026-12-12 — Range-filter Type 2 and average-filter test coverage

- ROLE: Test engineer · ACTOR: ChatGPT GitHub MCP session.
- SCOPE: Add regression tests for existing pure helper branches, without changing production implementation.
- BASE: `d530aa58db1af85bdc47a21de60ec4caa25914fc` on `work/guardian-indicator-port-phase11-accepted-20261210`.
- FINDING: The audit described Type 2 transitions and optional average-filter behavior, but the focused test module did not pin either branch.
- CHANGE: Added deterministic Type 2 filter/upper/lower vectors and conditional average-filter EMA vectors for filter and both bands.
- TEST FILE BLOB SHA: `5d23f6db2190f48d4d8686fa3d7587ae238d3455`.
- STATE UPDATE BLOB SHA: `6a90cc9dbaa649a9921b728b9b303a993f8bea36`.
- TESTS: NOT RUN locally. Exact-head CI pending; no result claimed.
- LIMIT: Helper-level regression vectors only; no Pine runtime differential test or full port acceptance.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge or trading authorization.
