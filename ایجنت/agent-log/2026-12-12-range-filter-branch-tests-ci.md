# 2026-12-12 — Range-filter Type 2 and average-filter CI result

- ROLE: Test engineer · ACTOR: ChatGPT GitHub MCP session.
- EXACT TESTED SHA: `b024809a3eabb97a093b44d05de71c7af79fcf84` on `work/guardian-indicator-port-phase11-accepted-20261210`.
- CI: Guardian run `49015890359`, job `150765787881`, overall SUCCESS.
- Tests: SUCCESS; pytest progress reached 100%; no numeric summary is exposed in the retained log.
- Compile: SUCCESS.
- Runtime: Windows `windows-latest`, Python 3.11.9 x64.
- EVIDENCE: `ایجنت/xauusd-guardian/evidence/range_filter_branch_tests_ci_20261212.md`.
- STATE UPDATE BLOB SHA: `a9d1c2f3a87ef71ddae3a1d13d2a68a492a80f6c`.
- LIMITS: Python 3.11.8 local run and independent Inspector pending; helper tests are not Pine runtime parity proof.
- SAFETY: No MT5/account/order/DEMO/LIVE operation; no merge.
