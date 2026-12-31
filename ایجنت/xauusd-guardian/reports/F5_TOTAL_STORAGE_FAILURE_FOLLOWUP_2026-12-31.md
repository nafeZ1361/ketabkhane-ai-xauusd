# F5 — Total storage failure with a pre-existing CLEAR marker

- Date: 2026-12-31
- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Project: `ایجنت/xauusd-guardian/`
- Inspected candidate HEAD: `0083e94cdb50e069a4d47ad5ed279ab5388e999e`
- Source: `src/guardian/firewall/kill_switch.py`
- Source SHA-256 of retrieved exact-HEAD file: `f7d070bebe9a5ea081e7521b9e887af603d762875e05a89e9da17218b16cc586`
- Status: **FAIL — D1 BLOCKER**

## Finding

The existing total-storage-failure regression deletes the marker before simulating marker creation failure. It therefore does not cover the case where a valid persisted `CLEAR` marker already exists and the filesystem refuses the attempt to open/truncate that marker. If the canonical ACTIVE fallback also fails, the current `KillSwitchStore` latches ACTIVE only in process memory. A fresh store/process can still read the unchanged matching `CLEAR` marker and canonical record as CLEAR.

## Reproduction

A scratch copy of the exact-HEAD `kill_switch.py` was used. No repository files or market/account data were touched.

1. Create a store and call `activate()`.
2. Call `recover(expected_generation=...)` to persist a valid matching `CLEAR` canonical record and marker.
3. Inject an `OSError` on `Path.open(marker_path, "wb")` before the existing marker is truncated.
4. Inject failure of `_persist_active_fallback`, representing failure of the canonical fallback write.
5. Call `activate()` and then construct a fresh `KillSwitchStore` instance.

Observed output:

```text
activate_error: sidecar and direct ACTIVE fallback both failed; stop required
current_store_active: True
fresh_store_active: False
marker_unchanged: True
canonical_unchanged: True
```

## Root cause

`_latched_active` is process-local. When neither the existing CLEAR marker nor the canonical record can be durably changed, no persistent state distinguishes the failed activation attempt from the previously valid CLEAR state. The current-process latch is fail-closed, but it cannot protect a fresh process after restart.

## Security and acceptance impact

This violates the frozen F5 invariant for a fresh reader after storage failure. The existing test `test_total_activation_storage_failure_latches_current_store_active` removes the marker before injecting failure, so it does not detect this pre-existing-CLEAR case.

**D1 disposition: BLOCKED.** Do not treat the current F5 implementation as fully accepted, do not claim global fail-closed behavior under total durable-write failure, and do not weaken the gate or suppress this finding.

## Required engineering resolution

A process-local flag is insufficient. The system needs a separately durable fail-stop/startup protocol or an independent failure domain that a new process must verify before it can trust CLEAR. The protocol must cover the failure-before-truncate case, canonical fallback failure, process crash/restart, and concurrent readers. If all durable state channels are unavailable, startup and all consumers must remain blocked by an independently enforced supervisor/authorization boundary. The design must be reviewed before implementation because a same-directory second file alone does not solve total storage failure.

## Verification boundary

- Exact-HEAD Windows CI on candidate `0083e94cdb50e069a4d47ad5ed279ab5388e999e`: 1,277 passed, 0 failed, 0 errors, 0 skipped; `compileall` succeeded. This proves the current test suite passes but does not invalidate this newly reproduced uncovered scenario.
- Independent Trusted Inspector: NOT VERIFIED.
- No MT5 connection, account read, order operation, DEMO/LIVE execution, or authorization change occurred.
- `EXECUTION_AUTHORITY = NONE` remains unchanged.
