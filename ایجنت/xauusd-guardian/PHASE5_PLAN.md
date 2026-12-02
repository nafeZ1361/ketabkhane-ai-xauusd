# PHASE 5 — FIREWALL

Status: **ACCEPTED — 100/100 (D-045)** — F1–F8 independently accepted. The former entry-ready header is retained only in Git history, not as current status.
Decision: D-028. Weights are frozen before implementation.

## Mission
Build a fail-closed, isolated firewall boundary for a future DEMO-only execution capability. This phase does not authorize DEMO activation, broker order submission, or any live-trading path.

## Frozen deliverables and weights

| Gate | Deliverable | Weight |
|---|---|---:|
| F1 | Typed firewall contracts; strict schema/version validation | 10 |
| F2 | Central fail-closed policy and authorization checks | 12 |
| F3 | Independent risk revalidation at the boundary | 12 |
| F4 | Restricted worker process and authenticated, replay-resistant IPC | 15 |
| F5 | Persistent, fail-safe Kill Switch and recovery semantics | 15 |
| F6 | Disabled execution boundary; no order construction/submission in this phase | 15 |
| F7 | Mandatory redaction and tamper-evident audit trail | 13 |
| F8 | Adversarial, mutation, regression and full-suite verification | 8 |
| **Total** | | **100** |

Completion is weighted accepted work / 100. A gate earns weight only after independent inspection PASS. In-progress, failed, blocked or unverified work earns zero.

## Entry gates (all required)
1. Phase 4 and 4b acceptance records verified against their cited independent evidence (D-024, D-027).
2. D-008 closed with a hermetic Python 3.11 environment, pinned transitive dependencies and verified package hashes; no system-site-packages; reproducible offline installation from a documented wheelhouse or equivalent immutable source; full suite and preflight evidence.
3. Owner-approved scope and this frozen plan recorded in D-028.
4. Redaction cannot be disabled by API or config; negative tests cover both paths.
5. Scope and authority of nested AGENTS.md files are unambiguous.

> Gate 2 status (2026-11-23): AP-7 independent PASS recorded (report `47a9e1f6...`); hermetic Python 3.11.8, pinned hashes, offline install, 377/0/0 and compileall are verified. Current D-008 preflight evidence (`preflight-20261123T194424Z.json`, SHA-256 `1d80668eeb25b3c9e08c55c87391eb2e3e6707ec82a9141f3e0ac066d50a72bc`) passed 9/9 checks. Independent GuardianInspector review returned PASS (`REVIEW-REPORT.md`, SHA-256 `ced929a1...b9f2`; result `fa07fc49...5d5d`). Gate 2 is MET.

All five Phase 5 entry gates are now independently verified. Phase 5 implementation gates F1–F8 remain NOT STARTED and earn zero completion weight until each is implemented, tested and independently accepted. No workaround or inherited system package may be treated as closing D-008.

## Security and scope constraints
- DEMO remains disabled; A-05 is absent. Activation requires A-05 plus separate explicit owner authorization.
- No LIVE mode, live flag, override, broker order submission, order request construction, order_send, or order_check in this phase.
- No account balance/equity/margin/profit access; A-04 remains absent.
- No new dependency without written justification and owner approval.
- No destructive data operation, applied-migration edit, evidence rewrite, force-push, or history rewrite.
- Preserve the accepted Phases 1–4b; changes require explicit regression evidence.
- Any order-related API, if ever separately authorized in a later phase, must remain isolated; this plan does not authorize implementing it.

## Per-gate acceptance
Each F1–F8 requires: implementation matching this plan; focused positive and negative tests; mutation/negative-control evidence where applicable; full suite + compileall with exact commands and exit codes; timestamped evidence and SHA-256 sidecar; updated state/decision records; independent read-only Inspector PASS on a frozen snapshot. Developer self-approval is prohibited. If inspector independence cannot be established, verdict is INDEPENDENCE_NOT_ESTABLISHED.

## Adversarial coverage
Unauthorized and malformed requests; unknown fields/versions; replayed, duplicated, stale, forged and unauthenticated IPC; risk drift; worker crash/restart; Kill Switch bypass and persistence failure; audit tampering; redaction bypass through API/config/nested data; attempts to reach any order API or LIVE mode. All must fail closed.

## Deferred / out of scope
Phase 6–11 detailed criteria are not invented here and require their own pre-registered plans. PHASE2-CLOCK-RECHECK-1 and D-019 remain separately tracked. No live execution test is part of project completion.

## F1 external Inspector evidence intake (2026-11-24)

An owner-supplied report body states `PASS` for inspection ID `PHASE5-F1-INSPECTION-e48729c` on target commit `e48729cbd92df86b63d3941d67fdcb8635210bf9`. The report's declared SHA-256 is `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854`.

The evidence intake is registered at `evidence/external-inspector/PHASE5-F1-INSPECTION-e48729c-REGISTRATION.md`. This is a transcription/registration of information supplied in chat, **not the original report file**. Original report bytes and detached sidecar were unavailable; therefore the declared digest has not been recomputed. Raw `review-result.json`, pytest logs, compileall log, harness output and manifest files were not available for independent verification. Inspector identity and snapshot immutability are recorded as report claims, not re-executed by this registration.

GitHub Actions on the claimed exact target were checked: PR workflow runs `45452649612` and `45452649554` both report SUCCESS. These runs corroborate CI status only and do not authenticate the external Inspector report.

**Disposition:** F1 remains **INDEPENDENT ACCEPTANCE PENDING / 0 of 10** until an independent Inspector reviews this registration and determines whether the evidence-integrity limitations satisfy the acceptance policy. F2-F8 remain NOT STARTED; Phase 5 remains 0/100. No acceptance criteria are waived.


## F1 independent Inspector method addendum — D-033 (2026-11-26)

The owner approved replacing the local Windows GuardianInspector account/session procedure for F1 with the isolated GitHub Actions method in PHASE5_F1_GITHUB_INSPECTOR_PLAN.md. This supersedes the local SID/session/NTFS-ACL execution mechanism for F1 only; it does not waive independent inspection or any F1 contract/test/evidence requirement.

The Inspector must run on a separate ephemeral Windows runner from the freeze job, consume the exact source archive artifact after SHA-256 verification, use the separately pinned harness commit, run from a distinct writable copy, verify the hash-locked wheelhouse and offline install, execute focused/full tests and compileall, run black-box/static/mutation checks, and upload raw evidence with recomputable hashes.

The hosted runner is not claimed to be a separate human reviewer, a distinct local Windows SID, or proof of NTFS ACLs. No repository secrets or write token may be passed to target code. F1 remains 0/10 until one exact-run artifact is inspected and every acceptance condition in the new plan is verified. F2-F8 remain NOT STARTED.


## F1 acceptance — D-034 (2026-11-26)

**F1: ACCEPTED, 10/10.** Independent CI inspection passed on exact target commit `1cee6409d6bdf0355e80e7e93ba83e3d49efd1e5`, workflow run [45893671363](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/45893671363). Both freeze and Inspector jobs succeeded. Frozen TAR SHA-256: `e5f3eb806c0bf4f598dd2c1ab752ccfaa7d89d2d584bdee97edff05ca0c62125`. Evidence artifact ID `15152603251`, ZIP SHA-256 `4a821504395909a2d77db8943d347d3bed05d8a12f36efaff73f0648325322b4`; all 25 sidecar entries were recomputed and matched. Pinned harness: `9d0d8ed0bee62d7947a45cfab3c4b8c1aa03bec5`.

Acceptance details: non-admin Inspector SID distinct from runner; all five ACL probes passed; eight hash-pinned wheels verified and installed offline; pip check clean; focused **66/0/0**, full suite **443/0/0**, compileall exit 0; black-box **11/11**, static findings **0**, mutation control detected the mutant, frozen manifest **253 files unchanged**. Full raw evidence and limitations are recorded in `PHASE5_F1_GITHUB_INSPECTOR_PLAN.md`.

**Phase 5 completion is now 10/100. F2–F8 remain NOT STARTED.** This acceptance does not authorize merge, DEMO activation, order construction/submission, or LIVE trading. D-033 limitations remain: hosted CI execution is not an external human review or proof of local Windows ACLs.


## F2 implementation record — 2026-11-27

Candidate implementation: `work/guardian-phase5-f2-policy-20261127`, commit
`54ecf9de7fe7944e90435a76415d3900ef3d69fa`.

The central pure policy is in `src/guardian/firewall/policy.py`; focused tests are in
`tests/unit/test_firewall_policy.py`. The only permitted operation is an empty
`POLICY_STATUS` request in exact Phase-5 / DEMO context. Execution/order operations,
LIVE operations, account financial reads, unknown operations, malformed context and
unexpected status payloads fail closed. A-09 remains Phase-12-only and does not
authorize Phase-5 execution.

GitHub Actions `guardian-ci` run `45895035484` completed SUCCESS: 468 full-suite
tests passed and compileall exited 0. This is CI regression evidence, not independent
inspection. F2 remains **IMPLEMENTED / INDEPENDENT INSPECTION PENDING / 0 of 12**.
See `PHASE5_F2_POLICY_PLAN.md` for the frozen behavior and independent acceptance
requirements. No approval record, execution capability, MT5 call, order API, or
financial account access was added.


### F2 hardening addendum — 2026-11-27

Before independent inspection, the policy was hardened to re-serialize and re-parse
the typed request before making an authorization decision. This closes the low-level
frozen-dataclass mutation gap; three adversarial tests cover injected schema version,
privileged message type, and non-JSON payload.

Hardened candidate: `c35705ab1a3ee8bfc184eea3864402f98499da00`.
GitHub Actions run `45895338899` completed SUCCESS: **471** full-suite tests passed;
compileall exit 0. F2 remains 0/12 pending independent inspection.


## D-037 — F2 independent acceptance — 2026-11-27

**Verdict: ACCEPTED — F2 12/12. Phase 5 progress: 22/100 (F1 10/10 + F2 12/12).**

- Exact inspected target: `a85bfc13ebb99ed034113540c7936ab57725341a`.
- Independent workflow: [45896771516](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/45896771516); Freeze job `140172493274`, Inspector job `140172600121`, both SUCCESS.
- Immutable Inspector harness pin: `0297a23415b15824f176067d355ba2c09aa95788`.
- Focused F2 JUnit: **28 passed / 0 failures / 0 errors / 0 skipped**.
- Full Guardian JUnit: **471 passed / 0 failures / 0 errors / 0 skipped**; compileall exit 0.
- Independent black-box: **15/15**; static policy findings: **0**; execution-permissive mutation detected with seven expected probe failures.
- Frozen manifest: **256 files stable**; archive SHA-256 before/after identical:
  `30ee63f9be0b2615ceb9cf6ddc1bb83a8d461b1003546c42a6dde6121a743222`.
- Evidence artifact `15154865015`, ZIP SHA-256
  `fc7cf9a5273bcfbfc3e3b2c69d5eda59e9aa64d74a507857d2964d879f5bf0c8`.
  All 25 SHA256SUMS sidecar entries were independently recomputed and matched.
- Inspector identity and ACL probes passed; eight hash-pinned wheels verified, offline installation and pip check passed; ephemeral Inspector account removed after upload.
- Exact evidence, hashes, limitations, and scope are recorded in
  `PHASE5_F2_POLICY_PLAN.md`.

F2 is accepted at **12/12**. F3–F8 remain NOT STARTED. This acceptance does not authorize
DEMO execution, order construction/submission, MT5 connectivity, LIVE trading, approval
changes, or merge. PR #8 remains Draft and unmerged.


## F3 pre-registration — D-038 (2026-11-27)

F3 is pre-registered in `PHASE5_F3_RISK_PLAN.md` before implementation. Scope is a pure firewall-boundary validator that recomputes the Phase 4 maximum size from explicit Decimal inputs and a separately supplied RiskSpec, then denies any proposed size outside that bound, lot step, minimum or maximum. The validator is not execution authorization; F2 remains unchanged and denies all execution/order operations. No account equity read, MT5, broker access, order construction/submission, DEMO activation, LIVE path, approval change or Phase 4 rule change is authorized. F3 earns 12/12 only after exact-snapshot independent Inspector PASS and complete evidence verification. Branch: `work/guardian-phase5-f3-risk-20261127`, based on accepted F2 HEAD `841ab0c3b03bbfb3258603aee95774919db69429`.


## D-039 — F3 independent acceptance (2026-11-27)

**F3: ACCEPTED, 12/12. Phase 5: 34/100.** Exact inspected target `3f02fc28cc8dfb3685d75e037588493cbbf998c6`; independent workflow `45898985819` SUCCESS (Freeze `140179835997`, Inspector `140179938236`); pinned harness `0205030532305303941cdc58b05876182ec63fc0`. Focused suite **35/0/0**, full suite **506/0/0**, compileall 0; independent black-box **10/10**, static findings **0**, mutation detected; frozen manifest **259 files stable**, source TAR SHA-256 `a0b2c9b11d3b9bfddbfa198e9a998766cf14dba28a554ba8a62f6aa7ba2927e5`. Evidence artifact `15154967843`, ZIP SHA-256 `00183d71ab05132de38cc4e5d93b95b1d0326bcafb59ad19234d41f8583c8f9c`; all 25 sidecar hashes independently matched. Full record and explicit limitations: `PHASE5_F3_RISK_PLAN.md`.

F3 adds only pure risk arithmetic revalidation; it grants no execution capability. F4–F8 remain NOT STARTED. PR #8 remains Draft/unmerged. No A-04 data, MT5, order, DEMO activation or LIVE action.


## Phase 5 F4 implementation start — 2026-11-27

- F3 accepted at **12/12**; Phase 5 total **34/100**.
- F4 branch: `work/guardian-phase5-f4-worker-20261127`, based directly on accepted F3 HEAD `9a4113be8a5b16ebd141c2b429f40f6946c0688f`.
- F4 plan: `PHASE5_F4_WORKER_PLAN.md`; implementation covers restricted Windows worker creation, anchored launcher, authenticated replay-resistant localhost IPC, handshake and lifecycle controls.
- First Windows security review identified that UAC elevation type alone is insufficient to prove restriction. F4 was hardened to use `TokenHasRestrictions` as the restriction predicate and to fail closed if a restricted worker cannot be created/verified.
- Current status: **IMPLEMENTED / INDEPENDENT INSPECTION PENDING — 0/15**.
- Draft PR #10 exists only for CI/inspection; it is **Draft and unmerged**. PR #8 remains unchanged, Draft and unmerged.
- No A-04 account reads, A-05 DEMO activation, MT5, order construction/submission or LIVE path was added.
