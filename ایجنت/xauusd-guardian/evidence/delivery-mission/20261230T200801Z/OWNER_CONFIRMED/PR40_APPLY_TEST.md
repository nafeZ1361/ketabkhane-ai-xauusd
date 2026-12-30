# PR #40 delta applied in scratch + tested

Method: faithful copy of candidate `409a5fcf27b1a8a85daa4afb06948aca9e4937a8` in /tmp; the 3 delta files replaced with PR #40 head (`b7672d9f…`) versions fetched via contents API. Raw GitHub diff saved as `pr40_vs_candidate.diff` in this bundle.

| File | SHA256 before (candidate) | After (PR40) | Bytes after |
|---|---|---|---|
| `ایجنت/xauusd-guardian/DECISIONS_LOG.md` | `cf88571a33c98444` | `2fa5ef41a2c2680f` | 104741 |
| `ایجنت/xauusd-guardian/src/guardian/firewall/kill_switch.py` | `f7d070bebe9a5ea0` | `86579fc6fc7d99a9` | 13829 |
| `ایجنت/xauusd-guardian/tests/unit/test_firewall_kill_switch.py` | `aa07b7eece719310` | `bc8efbf97d4dd3b4` | 10956 |

Test sequence (same 10-file targeted suite):
1. PR40 applied, before DEF-EXEC-01 prototype: exit 2 — collection ERROR on `test_firewall_worker.py` (PROCESS_INFORMATION ImportError). The 9 other files were not run in this attempt (collection interrupted).
2. After DEF-EXEC-01 prototype stub (below): exit 0 — 244 passed, 1 skipped, 0 failed (progress-dot count from raw log; see TEST_RESULTS.md).

Note: PR40 file versions are byte-smaller than candidate versions despite compare stats +5/-1 (kill_switch) — recorded as observed; semantics verified by test run, not by byte size.
