# Phase 5 F7 — Mandatory Redaction and Tamper-Evident Audit Trail

Status: **PRE-REGISTERED — 0/13**

## Mission

Make sensitive-data redaction mandatory and provide a tamper-evident append-only audit
record format for safety-relevant events.

## Frozen scope

- Redaction cannot be disabled through API, formatter, or configuration.
- Structured/nested mappings, lists, tuples and embedded strings are scrubbed.
- Account financial fields and credential-like fields are removed before audit serialization.
- Audit records form a cryptographic hash chain: sequence + previous record hash +
  canonical event/payload + timestamp -> record hash.
- Verification detects modification, deletion, insertion, and reordering.
- Append operations never truncate an existing audit trail.
- No credentials, account financial data, broker execution data or LIVE capability is added.
- No new dependency.

## Acceptance

1. Focused redaction tests cover API/config/nested-data bypasses.
2. Focused audit tests cover chain creation, restart/append, tampering, deletion,
   insertion/reordering and sensitive-field scrubbing.
3. Full suite + compileall pass.
4. Mutation/negative-control evidence proves the audit integrity check is active.
5. Static scan confirms no order/MT5/account execution surface is added.
6. Exact frozen source is independently inspected using a separately pinned harness.

No F7 points until independent PASS.
