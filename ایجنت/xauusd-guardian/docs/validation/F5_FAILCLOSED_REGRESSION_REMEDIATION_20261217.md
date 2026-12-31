# F5 fail-closed regression remediation

Status: IMPLEMENTATION CANDIDATE · CI PENDING ON CURRENT HEAD · NOT INDEPENDENTLY ACCEPTED

Base commit: c43d2c74cb630fdbc9c96112959f0fcde7d629b5
Candidate branch: fix/guardian-f5-clear-state-failclosed-20261217

## Confirmed defect

The previous implementation's persistence-failure test began from a missing state file. It did not cover activation after a valid persisted CLEAR. If canonical `os.replace()` failed after that valid CLEAR, a separate reader could continue to observe the old CLEAR state.

## Candidate remediation

- Establish an ACTIVE sidecar before canonical activation.
- Treat malformed or unreadable marker data as ACTIVE.
- If sidecar creation/open fails, attempt a direct canonical ACTIVE fallback. If both storage paths fail, raise `KillSwitchError` and require the caller to stop; no software can promise durable state when all writes fail.
- Serialize transitions with an OS process lock: POSIX `flock`, Windows `msvcrt.locking`.
- Flush file contents and, on POSIX, the containing directory where supported.
- Recovery writes canonical CLEAR first, then a matching CLEAR marker. The marker is retained as a durable decision record rather than unlinked.
- Accept a CLEAR marker only when it exactly matches the canonical CLEAR record.
- Reject recovery when a valid canonical ACTIVE generation is newer than its marker.
- Keep generation-zero explicit recovery compatible with the existing integration contract.

## Regression coverage added

- Activation persistence failure from a valid CLEAR.
- Missing-marker creation failure and direct ACTIVE fallback.
- Total storage failure latches the current store ACTIVE and raises.
- Recovery canonical-write failure.
- Recovery marker-commit failure after canonical CLEAR.
- Corrupt and mismatched marker/canonical records.
- Stale recovery generation and stale marker against a newer canonical ACTIVE generation.
- Concurrent activation from four independent processes.

## Verification still required

1. Current-head CI on Windows/Python 3.11.8 and the configured compatibility matrix.
2. Current-head focused and full Guardian suite results.
3. Trusted, isolated independent inspection on the exact frozen candidate.
4. Crash-point testing around marker creation, file fsync, atomic replace, directory fsync, and marker commit.
5. Review symlink/ACL assumptions and lock behavior on supported Windows and POSIX filesystems.
6. Verify mirrored agent logs byte-for-byte if any agent-log records are later added.

## Important limits

- Windows standard-library directory fsync is not implemented here; file fsync is used. Do not claim absolute power-loss durability across all Windows filesystems.
- If both marker and canonical fallback writes fail, the operation raises and callers must stop. A separate process cannot infer an in-memory latch after total storage failure.
- The current trusted-inspector workflow bootstrap is not yet a fully isolated sandbox and does not produce cryptographic attestation.
- No test result or independent PASS is claimed until evidence is collected against the exact final commit.

No MT5 connection, account financial read, order construction, order submission, DEMO execution, LIVE capability, or execution authority is added. No Phase 5 re-acceptance or DEMO readiness is claimed by this implementation note.
