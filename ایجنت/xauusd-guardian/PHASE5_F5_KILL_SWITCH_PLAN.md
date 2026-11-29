# Phase 5 F5 — Persistent Fail-Safe Kill Switch and Recovery Semantics

Status: ACCEPTED — 15/15 (D-042, 2026-11-29)
Base: F4 accepted HEAD c2bf2d455dc8ea7351260f3fdb88778404f2d274.
Branch: work/guardian-phase5-f5-kill-switch-20261127.

## Frozen scope

F5 adds a persistent, fail-safe kill-switch state boundary. It does not enable DEMO
execution, construct orders, connect to MT5, read account financial fields, alter
approvals, or add LIVE capability.

## Required behavior

- Default-deny / fail-safe: missing, unreadable, malformed, unsupported-version,
  ambiguous, or invalid state is treated as KILL ACTIVE.
- Persistent state survives process restart.
- State writes are atomic: write a complete canonical record to a same-directory
  temporary file, flush it, fsync it where supported, then replace the state file.
- Activation is fail-safe: if persistence cannot be confirmed, the caller receives
  failure and the effective state remains ACTIVE.
- Recovery is explicit only; restart must never auto-clear the kill switch.
- Recovery uses compare-and-swap generation semantics so stale recovery attempts
  cannot clear a newer state.
- Unknown JSON fields, wrong types, invalid generation, invalid state, invalid
  version and non-canonical records fail closed.
- No secrets, credentials, account fields, broker data, network access or external
  dependencies.
- The API exposes state/activation/recovery only; it is not an execution
  authorization API.

## Acceptance

Focused positive/negative/concurrency/restart/persistence-failure tests; mutation
probe proving fail-open corruption handling is detected; full suite + compileall;
static scan proving no order/MT5/account/approval surface; immutable source manifest
and recomputable evidence hashes; independent read-only Inspector on an exact frozen
snapshot using a separately pinned harness.

No points until independent PASS.


## Independent acceptance record

Exact inspected target: `de122c6da462b8b92cc29b768d8d99a297ac188d`.
Independent workflow: `46278025391` (SUCCESS).
Freeze job: `141393608327`.
Independent Inspector job: `141393686724`.
Pinned harness: `e5c9f39ddf3fd5b3dc736c997987bbd0c79f3033`.

Results: focused **13/0/0**; full Guardian **527/0/0**; compileall exit **0**; static forbidden findings **0**; mutation control detected; Inspector verdict **PASS**. The Inspector used a distinct temporary non-admin identity and removed it after evidence upload.

Evidence artifact: `15316978067`; artifact SHA-256: `e85f63596034d0a4c89b409e4a6a3290232946b4c09f82ceebad567d9b7e6a5d`.

The inspected recovery semantics classify any integer generation that is not the current persisted generation as **stale**; non-integer input remains **invalid**. Missing/corrupt/non-canonical state fails closed to ACTIVE and persistence is verified after atomic replacement.

F5 is accepted for the full **15/15**. F6 is the next gate.
