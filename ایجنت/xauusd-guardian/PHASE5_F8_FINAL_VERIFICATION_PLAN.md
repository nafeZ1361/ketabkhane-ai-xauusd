# Phase 5 F8 — Adversarial, Mutation, Regression and Full-Suite Verification

Status: **PRE-REGISTERED — 0/8**

## Mission

Perform the final Phase-5 verification gate across F1–F7. F8 adds no execution capability;
it proves the accepted firewall remains fail-closed under adversarial inputs and regressions.

## Frozen scope

- Full Guardian suite and compileall.
- Re-run representative focused suites for F1 contracts, F2 policy, F3 risk,
  F4 worker/IPC, F5 kill switch, F6 disabled execution, and F7 redaction/audit.
- Adversarial probes: malformed request, execution request, stale kill-switch recovery,
  corrupt kill-switch state, audit tamper, redaction bypass attempt, and worker/IPC replay boundary.
- Static scan for order/MT5/account-financial/LIVE execution surface.
- Mutation controls for at least one safety boundary and one audit/redaction boundary.
- Exact frozen source and independently pinned harness; distinct non-admin Inspector identity.
- No production capability expansion and no merge.

## Acceptance

F8 earns 8/8 only after independent PASS on the exact frozen snapshot with raw evidence,
recomputable artifact hash, focused/full test exits, compileall, adversarial results,
static findings and mutation controls all verified.

No F8 points until independent PASS.


Final Inspector workflow registered on the F7 integration base; the adversarial probe environment was corrected and acceptance will freeze the exact F8 branch head.


Harness syntax corrected and pinned at `ae463a143c07213df4524dd2bb8dba399903ef6d`; final acceptance rerun follows.
