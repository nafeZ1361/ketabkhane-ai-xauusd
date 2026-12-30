# DEF-EXEC-01 — proposed minimal fix (prototype in scratch ONLY, not applied to any branch)

Root cause (exact): `src/guardian/firewall/worker_security.py` defines `PROCESS_INFORMATION` only in the `else:` (Windows) branch; the `if os.name != "nt":` branch stubs only `verify_current_worker_token`/`create_restricted_worker`/`is_launched_worker`. `launcher.py` imports `PROCESS_INFORMATION`, `close_process_handles`, `exit_code`, `terminate_process`, `wait_process` unconditionally → ImportError on POSIX at collection time.

Proposed fix (in `def_exec_01_proposed.patch`): extend the non-Windows branch with (a) a `PROCESS_INFORMATION` ctypes stub (same field layout; importability only) and (b) fail-closed stubs for the four missing functions raising `WorkerSecurityError("F4 restricted worker requires Windows")` — consistent with the branch's existing stub style. No Windows-branch behaviour changes.

Validation: with PR40 files applied + this prototype, targeted suite (10 files incl. worker) exit 0 on Linux (see TEST_RESULTS.md). Windows runtime behaviour NOT_VERIFIED (no Windows runner). Status: PROPOSED — to be applied only on the authorized freeze branch with its own review (mission protocol §3), not merged from scratch.
