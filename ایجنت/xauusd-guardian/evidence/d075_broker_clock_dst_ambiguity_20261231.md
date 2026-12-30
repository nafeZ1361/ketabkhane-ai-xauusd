# D-075 — Broker clock DST ambiguity fail-closed remediation

Status: IMPLEMENTATION CANDIDATE / LOCAL TESTS PASS / EXACT-HEAD CI PENDING

## Frozen input

- Repository: \`nafeZ1361/ketabkhane-ai-xauusd\`
- Project: \`ایجنت/xauusd-guardian/\`
- Base PR #48 branch head: \`00a0413977c6ba434e0770c0de121ede2cf06aec\`
- Patch SHA-256: \`6dfaa62523d4fc7ce889dbc9ee65dd4c36e8e67258dbdea1fcd2ddf2c041c3fb\`

## Reproduction

The previous \`BrokerClock.to_utc\` tried to infer one offset from a single server-wall timestamp.

- Fall-back: server wall time 03:30 occurs twice under UTC+3 and UTC+2. The old function selected UTC+2 for both occurrences, shifting the first occurrence by one hour.
- Spring-forward: server wall time 03:30 is skipped when the clock jumps from 02:59 to 04:00. The old function still returned a UTC instant for this nonexistent local time.

A single repeated wall-clock value cannot identify which UTC occurrence was intended without sequence context.

## Remediation

- Enumerate both configured offset candidates.
- Return only when exactly one candidate agrees with the broker calendar.
- Raise \`AmbiguousServerTimeError\` when two candidates are valid.
- Raise \`NonexistentServerTimeError\` when no candidate is valid.
- Preserve normal conversion outside transition gaps.
- Do not guess; a future sequence-aware resolver is still required for full historical coverage.

## Verification

Environment: Linux x86_64, CPython 3.13.5, pytest 9.0.2.

\`\`\`text
pytest tests/unit/test_broker_clock.py tests/unit/test_server_time_rules.py tests/unit/test_time_sync.py
34 passed, exit code 0

python -m compileall -q src tests
exit code: 0
\`\`\`

## Remaining limitations

- No sequence-aware resolver for bar/tick batches.
- No new evidence selecting EU DST over other broker clock rules.
- No absolute broker-vs-UTC or broker-vs-Windows historical validation.
- No real MT5 connection or broker probe was performed.
- Exact-head Windows/Python 3.11.8 CI and independent review remain pending.
- D1 and timezone/data provenance remain BLOCKED.

No account reads, order operations, DEMO/LIVE execution, or authority changes. \`EXECUTION_AUTHORITY = NONE\`.
