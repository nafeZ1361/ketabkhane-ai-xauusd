# F5 fail-closed regression remediation — implementation note

Status: IMPLEMENTATION CANDIDATE · NOT TESTED HERE · NOT INDEPENDENTLY ACCEPTED

Base commit: c43d2c74cb630fdbc9c96112959f0fcde7d629b5
Branch: fix/guardian-f5-clear-state-failclosed-20261217

## Confirmed defect

The accepted historical implementation was byte-identical to the implementation on the current F01–F06 branch. Its persistence-failure test started from a missing state file. It did not test activation after a valid persisted CLEAR. If os.replace failed in that case, the previous CLEAR record remained readable.

## Candidate remediation

- Introduces a persistent ACTIVE sidecar marker before canonical state transitions.
- Treats any marker presence, malformed marker, or unreadable marker as ACTIVE.
- Keeps the marker in place after activation and only removes it after a verified CLEAR record is durably written.
- Serializes activate/recover transitions with an OS-level process lock (fcntl on POSIX, msvcrt on Windows).
- Fsyncs the containing directory on POSIX after directory-entry changes; Windows uses file fsync and does not claim portable directory fsync.
- Adds regression coverage for activation failure from a valid CLEAR, marker corruption, recovery persistence failure, and concurrent process activations.

## Required verification before acceptance

1. Run focused kill-switch tests on Linux and Windows/Python 3.11.8.
2. Run the full Guardian suite, compileall, static forbidden-surface scan, and mutation controls.
3. Exercise crash points around marker creation, canonical replace, recovery replace, marker unlink, and directory fsync.
4. Review lock behavior, ACL/symlink assumptions, partial writes, and process termination.
5. Freeze exact source/tree hashes and run the separately pinned independent Inspector.

No test result, independent PASS, Phase 5 re-acceptance, DEMO readiness, or execution authority is claimed by this note. No MT5 connection, account read, order construction, order submission, or LIVE capability is added.
