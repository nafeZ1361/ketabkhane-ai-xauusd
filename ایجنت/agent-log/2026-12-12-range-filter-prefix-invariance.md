# 2026-12-12 — Range-filter prefix-invariance regression

- ROLE: Test engineer · ACTOR: ChatGPT GitHub MCP session.
- BASE: 0ed30fd9d6115092c08dd48e1ebae8badff5c8bc on work/guardian-indicator-port-phase11-accepted-20261210.
- SCOPE: Test-only causality check for the already implemented range-filter helper.
- COVERAGE: Type 1 and Type 2; smooth=True and smooth=False; average_filter=False and True; every strict non-empty prefix of the fixture.
- ASSERTION: Filter and both band series for each prefix must exactly equal the same prefix of the full-series output.
- LOCAL TESTS: NOT RUN in this remote-only session. Guardian CI run 49016225949 on exact test commit a9dede95ae5d7bc5a08eae7fadedd52366a0768c completed SUCCESS (job 150766881718). Tests and Compile steps passed on Windows CPython 3.11.9 x64; pytest reached 100%, with no numeric summary in the retained log.
- LIMIT: Does not prove no-lookahead for unported higher-timeframe/pivot families or production integration.
- SAFETY: No production behavior, MT5/account access, orders, DEMO/LIVE activation, or merge.
