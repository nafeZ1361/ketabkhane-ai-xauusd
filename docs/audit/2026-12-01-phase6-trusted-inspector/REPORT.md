# Phase 6 — Trusted Inspector, Branch Protection and Acceptance Verdict

**Date:** 2026-12-01 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Scope:** Phase 6 (`ایجنت/xauusd-guardian`) technical verification, trust anchor, protection, review status
**Final verdict:** **`NOT_ESTABLISHED`** — technical PASS, but inspector identity and independent human review are absent
**Phase 7:** **not authorized**

---

## 1. Verified commits

| Ref | SHA | State |
|---|---|---|
| `main` | `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` | unchanged by this work |
| PR #19 head | `cebb6e7566287c7371329d26e7475e3cc0c84239` | unchanged |
| PR #20 head | `a3bdcf0044007a6a2046ef6778034ff90441e541` | unchanged |
| **new** `inspector/trusted-20261201` | **`0ca21ff820cda69902f6cf377c2b37a3728c200a`** | created from `main` |

Commits on the new branch:

- `097a427a1db9f456ae1ae057fdd209d1c1c6a465` — trusted workflow and harness
- `0ca21ff820cda69902f6cf377c2b37a3728c200a` — pinned target file and push trigger

`main` was never pushed to; no history was rewritten; no branch or PR was merged.

## 2. Changed files

| File | Where | Purpose |
|---|---|---|
| `.github/workflows/guardian-phase6-trusted-inspector.yml` | `inspector/trusted-20261201` | inspection entry point on a protected branch |
| `.github/scripts/guardian_phase6_trusted_inspector.py` | `inspector/trusted-20261201` | harness; the reviewed PR #20 logic with the trust-anchor block replaced |
| `.github/inspector-target.txt` | `inspector/trusted-20261201` | pins the inspected commit |

No file on `main`, PR #19 or PR #20 was modified.

## 3. PR status

| PR | State | Draft | Merged | Head | Reviews |
|---|---|---|---|---|---|
| #19 | OPEN | yes | no | `cebb6e7…` | **none** |
| #20 | OPEN | yes | no | `a3bdcf0…` | 1 — `chatgpt-codex-connector`, state **COMMENTED**, on `456c4520` (not the head) |

A bot review comment on an older commit is not an approval and is not independent human review.

## 4. Branch protection and rulesets (live, verified by API)

| Ruleset | id | Applies to | Rules | Bypass |
|---|---|---|---|---|
| `main` (pre-existing) | `28491450` | `~DEFAULT_BRANCH` | deletion, non-fast-forward | none |
| `protect-main` (new) | `28492411` | `refs/heads/main` | deletion, non-fast-forward, pull_request (1 approval, dismiss stale, require last-push approval) | **empty** |
| `protect-trusted-inspector-source` (new) | `28492416` | `refs/heads/inspector/trusted-20261201` | deletion, non-fast-forward, pull_request (1 approval, dismiss stale, require last-push approval) | **empty** |

`branches/main` → `protected: true`; `branches/inspector/trusted-20261201` → `protected: true`.
`current_user_can_bypass: "never"` on both new rulesets.

**Operational consequence, stated plainly:** with exactly one collaborator (`nafeZ1361`), GitHub
cannot satisfy a one-approval rule, so **no pull request can be merged into `main` until a second
reviewer with write access is added**. That is the intended effect of the requested posture, not an
accident, and it is reversible by changing the ruleset.

## 5. Inspector provenance and identity

| Item | Value |
|---|---|
| Workflow ref | `nafeZ1361/ketabkhane-ai-xauusd/.github/workflows/guardian-phase6-trusted-inspector.yml@refs/heads/inspector/trusted-20261201` |
| Workflow commit | `0ca21ff820cda69902f6cf377c2b37a3728c200a` |
| Harness SHA-256 | `d7b6886e44077660632d16106d5d4e15d7674e02c8dba061b0e2e4890c22d200` |
| `trusted_workflow_ref_matched` | **true** |
| `trusted_workflow_source` | `PROTECTED_REF_MATCHED` |
| `identity_verified` | **false** |
| Execution principal | GitHub-hosted runner, workflow-scoped token `contents:read` + `actions:read` |
| Target SHA | `cebb6e7566287c7371329d26e7475e3cc0c84239` (checkout verified against `git rev-parse HEAD`) |

What the trust anchor now proves: the acceptance logic executed from a branch the candidate PR cannot
write to, the ref matched a preregistered constant, and the candidate was handled as data under a
read-only token. What it still does not prove: that the operator behind that branch is a different
principal from the developer.

## 6. Independent reviewer status

**None.** Repository collaborators: `nafeZ1361` only. PR #19 has zero reviews; PR #20 has one bot
comment on `456c4520`, not on the current head. Independent human approval is therefore
**`NOT_ESTABLISHED`**, and no approval was fabricated.

## 7. CI and test results

| Check | Value |
|---|---|
| Trusted run #1 (push) | [46686390283](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46686390283) — success |
| Trusted run #2 (dispatch, after protection) | [46689307291](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46689307291) — success |
| Technical verdict | **PASS**, 10/10 checks |
| Focused `tests/unit/test_backtest.py` | **21** tests, 0 failures, 0 errors, 0 skipped, exit 0 |
| Full suite | **570** tests, 0 failures, 0 errors, 0 skipped, exit 0 |
| `compileall` | exit 0 |
| M4 stop-first collision | killed by its own test |
| M5 long gap stop at open | killed by its own test |
| M9 opposite-signal exit | killed by its own test |

PR #20's own branch inspector still fails at `a3bdcf0` (run #26). That failure is **correct and
self-declared**: it reports `technical PASS 10/10` but `acceptance NOT_ESTABLISHED` because the
harness, the workflow and the trigger all belonged to the PR under inspection. It is superseded by
the trusted-source run and is not used as acceptance evidence.

## 8. Evidence links and hashes

| Item | Value |
|---|---|
| Run #1 | https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46686390283 |
| Run #2 | https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46689307291 |
| Artifact (both runs) | `guardian-phase6-trusted-inspector`, 90-day retention |
| Manifest (455 files) | `9263b53e5cd5bcbed9b24a8a52d0de8366167b07f989f0f3008d4a1b4da10461` — identical before and after |
| Git archive | `eea489248f01dd92e5bbce510269d33465b2f74f6c3b9a4c99d357715b82f9da` — identical before and after |
| Harness | `d7b6886e44077660632d16106d5d4e15d7674e02c8dba061b0e2e4890c22d200` |
| Local evidence | `docs/audit/2026-12-01-phase6-trusted-inspector/` |

## 9. Remaining blockers

| # | Blocker | Owner action required |
|---|---|---|
| 1 | `INSPECTOR_IDENTITY_NOT_VERIFIED` | a genuinely separate principal must execute or countersign the inspection; a hosted runner alone is not an identity |
| 2 | `INDEPENDENT_HUMAN_REVIEW_NOT_ESTABLISHED` | add a second collaborator and obtain their approval on the current head |
| 3 | Consequence of ruleset | `main` cannot be merged to until (2) is satisfied |

## 10. Final verdict

**`NOT_ESTABLISHED`.** The Phase 6 artifact passes every technical check, and the trust anchor is now
materially stronger than before: inspection logic no longer comes from the candidate PR, the source
branch is protected with an empty bypass list, the ref and harness are hashed, and manifest plus
archive are provably unchanged. Acceptance still fails on identity and independent review — the two
requirements that a single-operator account cannot satisfy on its own.

## 11. Phase 7

**Not authorized.** Phase 7 must not start until Phase 6 is `ACCEPTED` under the rules above.
