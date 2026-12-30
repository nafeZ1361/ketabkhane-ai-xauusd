# F5_FAILURE_MATRIX — Stage 3 (code-observed behaviour of `kill_switch.py` @ `409a5fcf…`; execution NOT_RUN)

| # | Scenario | Observed code path | Expected | Status |
|---|---|---|---|---|
| 1 | CLEAR→ACTIVE | `activate()` line 293; marker created BEFORE canonical change (`_create_active_marker`, line 204 docstring) | deny-first | OBSERVED |
| 2 | Pre-write failure | `_persist` raises `KillSwitchError` (line 201); `_latched_active` (line 143) | never CLEAR | OBSERVED |
| 3 | Partial write | tmp+fsync+`os.replace` (lines 180-190) | atomic | OBSERVED |
| 4 | Atomic-replace error | exception → KillSwitchError; read-back verify (line 191) | fail-closed | OBSERVED |
| 5 | Canonical missing/corrupt | `_safe_read` → invalid ACTIVE | ACTIVE | OBSERVED |
| 6 | Marker missing, canonical CLEAR | `read()` lines 150-155: standalone CLEAR → `_invalid()` | ACTIVE | OBSERVED |
| 7 | Marker missing, canonical ACTIVE | lines 154-155 honors ACTIVE | ACTIVE | OBSERVED |
| 8 | Marker corrupt | `_parse` → synthetic ACTIVE (line 57 `INVALID`, gen 0) | ACTIVE | OBSERVED |
| 9 | Stale/mismatched generation | CLEAR accepted only if canonical EQUALS marker (lines 167-170) | ACTIVE on mismatch | OBSERVED |
| 10 | Restart/recovery | `recover(expected_generation)` line 319; post-restart CLEAR without marker denied (row 6) | ACTIVE unless proven | OBSERVED |
| 11 | Concurrent activation | `_transition_lock` line 106 | serialized | OBSERVED |
| 12 | Crash at persistence point | latch + marker-first ordering | ACTIVE | OBSERVED |
| 13 | Read after failure | `is_active()`→`read()`; latch returns invalid (lines 146-147) | ACTIVE | OBSERVED |
| 14 | Windows path/replace semantics | `os.replace` same-dir tmp | portable-ish | NOT_VERIFIED (no Windows run) |

All rows: **execution NOT_RUN** in this sandbox (source not on active branch). PR #40 (`b7672d9f`, 5/5 checks) is the F5 remediation line and must be diff-tested against the frozen candidate in Stage 5. Gate 3 F5: `NOT_VERIFIED`, priority P0.
