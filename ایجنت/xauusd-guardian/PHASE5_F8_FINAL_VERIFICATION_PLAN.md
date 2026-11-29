# Phase 5 F8 — Adversarial, Mutation, Regression and Full-Suite Verification

Status: **ACCEPTED — 8/8 (D-045, 2026-11-29)**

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


## Independent acceptance record

Exact inspected target: `f098952ed0de97127d2ab7d502599049033f03ae`.
Independent workflow: `46282000073` (SUCCESS).
Freeze job: `141406094904`.
Independent Inspector job: `141406183161` (SUCCESS).
Pinned harness: `b6028bc8ea12b388fb7d305cee2b6bcd53f9ad01`.

Results: all nine required focused suites present and passing (**183/0/0**); full Guardian suite **549/0/0**; compileall exit **0**; adversarial probes exit **0**; static forbidden execution findings **0**; policy mutation detected (exit 1); audit mutation detected (exit 1); Inspector verdict **PASS**. Inspector ran under a distinct temporary non-admin identity, verified against the runner identity, then removed after evidence upload.

Evidence artifact: `15318457893`; artifact SHA-256: `43d75990b17d17b9933d9f112a3f2f3d56ad7c302ad1791295a9db86116f878c`.

F8 is accepted for **8/8**. Phase 5 completion is **100/100**. This closes Phase 5 verification only; it does not authorize merge, DEMO activation, MT5 order submission, account financial reads, or LIVE trading.


Final harness pin fixed to independently verified commit `b6028bc8ea12b388fb7d305cee2b6bcd53f9ad01`; prior run proved the harness verdict PASS but failed only at workflow pin verification.
