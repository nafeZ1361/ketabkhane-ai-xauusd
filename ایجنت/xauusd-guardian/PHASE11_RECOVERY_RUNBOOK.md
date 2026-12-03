# Phase 11 — Synthetic Recovery and Rollback Runbook

Status: PROCEDURE DEFINED; CI exercises the underlying unit fixtures. This is not a production recovery authorization or a claim that the full Phase 11 acceptance gate has passed.

## Scope and invariants

- Use disposable pytest `tmp_path` fixtures only.
- Never point a test or recovery command at `data/`, an operator's persistent kill-switch file, a broker terminal, or an account.
- Do not connect to MT5, inspect account financial fields, construct orders, submit orders, or enable DEMO/LIVE.
- A missing, malformed, non-canonical, stale, or unreadable kill-switch record must remain effectively ACTIVE.
- Recovery is explicit and compare-and-swap guarded by the current generation. It is not an automatic restart action.

## Reproducible fixture command

Run from `ایجنت/xauusd-guardian` in the repository's approved Python 3.11 environment:

```powershell
python -m pytest -q tests/unit/test_firewall_kill_switch.py
python -m compileall -q src scripts tests
```

The current CI gate has also run the project test suite on Python 3.10 and 3.12 and the Guardian CI suite on Windows Python 3.11. The recorded exact PR CI candidate and run IDs are in `PHASE11_READINESS_GAP_REGISTER.md`.

## Fixture proof matrix

| Fixture case | Expected result | Recovery / rollback interpretation |
|---|---|---|
| Missing file | `ACTIVE` | Fail closed; do not create a CLEAR state |
| Empty, malformed, unknown version/state, invalid generation, extra field | `ACTIVE` | Preserve block; operator investigation required |
| Valid activation then new store instance | `ACTIVE` persists | Restart does not clear the switch |
| Explicit recovery with current generation | `CLEAR` at generation + 1 | Demonstrates the guarded transition only inside the disposable fixture |
| Recovery with stale generation | raises `KillSwitchError`; remains `ACTIVE` | Compare-and-swap prevents stale rollback |
| No explicit recovery | remains `ACTIVE` | No automatic clearing |
| Persistence/atomic-replace failure | raises `KillSwitchError`; reads fail closed | Failed rollback does not report success |
| Non-canonical rewritten record | `ACTIVE` | Ambiguous state is blocked |

These cases are implemented in `tests/unit/test_firewall_kill_switch.py`. CI success is evidence that the configured suite passed; it is not evidence that an operator performed a real recovery.

## Rollback protocol for a disposable fixture

1. Stop the test process and retain its pytest output.
2. Discard only the temporary directory owned by pytest after the test has completed.
3. Do not copy fixture state into any persistent path.
4. If any test fails, preserve the failure output, leave the production kill switch untouched, and classify the readiness gate as BLOCKED pending code review and a new test run.

## Explicit non-authorization

This runbook does not authorize clearing a real kill switch, changing approval records, enabling execution, accessing account data, or starting Phase 12. A Phase 11 PASS still requires the remaining control evidence, exact frozen manifest, legitimate Phase 1 disposition, and independent read-only Inspector PASS.

<!-- Rerun branch marker: validates the immutable D-056 snapshot; this marker does not modify D-056 evidence. -->
