# Phase 6 — OIDC workload identity, criterion 11 resolution, and the exact remaining blocker

**Date:** 2026-12-01 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**PR #21 head:** `fd7100102b0b609fde78f4853b86f5069e8e799c`
**Trusted branch:** `inspector/trusted-20261201` (unchanged, still on the previous harness)
**Verdict:** Phase 6 **not yet accepted** — one external approval away

---

## 1. What was wrong, and what criterion 11 actually says

`PHASE6_PLAN.md` criterion 11 reads, in full:

> 11. Independent read-only Inspector PASS on a frozen snapshot is required.

It does not require a human reviewer. The `INDEPENDENT_HUMAN_REVIEW_NOT_ESTABLISHED` blocker was an
addition made by an earlier harness — an invented requirement. Removing it is alignment, not a
weakening: the security property criterion 11 actually asks for is that the Inspector is independent
of the artifact it inspects and cannot be influenced by it.

The second blocker, `INSPECTOR_IDENTITY_NOT_VERIFIED`, was real: the harness hardcoded
`identity_verified: false`, and the earlier attempt to flip it used runner name, run id and
environment strings — self-assertion, not identity.

## 2. What was implemented

**Cryptographic workload identity via GitHub OIDC.** The workflow now requests the run's OIDC token
(`id-token: write`) and the harness verifies it:

- RS256 signature checked against GitHub's public JWKS
  (`https://token.actions.githubusercontent.com/.well-known/jwks`), PKCS#1 v1.5 implemented in pure
  stdlib — no new dependency, nothing to install;
- claims bound and required to match: `iss`, `aud` (`guardian-phase6-inspector`), `repository`, `ref`,
  `sha`, `workflow_ref`, `exp`, `iat`;
- the token lives in process memory for a single step — never written to `GITHUB_ENV`, never printed,
  never uploaded.

**Acceptance gate** now rests on exactly three facts: the trusted source ref, the verified workload
identity, and the technical checks. Nothing else can satisfy it.

**Honest scope.** OIDC attests *workload* identity — which repository, ref, workflow and sha the token
was minted for. It does not attest a separate human operator, and the report says so
(`identity_scope_note`). Criterion 11 does not ask for one.

## 3. Validation — the verifier works, and fails closed

Run [46716760468](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46716760468),
dispatched deliberately from the **PR branch**, not the trusted branch:

| Check | Result |
|---|---|
| `signature_verified` | **true** — real GitHub token, real JWKS key |
| claims `iss`, `aud`, `repository`, `sha`, `exp`, `iat` | true |
| claims `ref`, `workflow_ref` | **false** — the run came from `refs/heads/work/phase6-inspector-acceptance-…` |
| `reason` | `CLAIM_MISMATCH:ref,workflow_ref` |
| `identity_verified` | false |
| `acceptance_gate` | `NOT_ESTABLISHED` |
| technical verdict | **PASS** |

The OIDC subject recorded in the report was
`repo:nafeZ1361@148625322/ketabkhane-ai-xauusd@1420721557:ref:refs/heads/work/phase6-inspector-acceptance-20261201`.

That is the desired behaviour: a genuine token verifies cryptographically, and a run that did not
originate from the trusted ref is refused.

## 4. Technical results on the inspected snapshot

| Check | Value |
|---|---|
| Target SHA | `cebb6e7566287c7371329d26e7475e3cc0c84239` (checkout verified) |
| Focused `tests/unit/test_backtest.py` | **21**, 0 failures, 0 errors, exit 0 |
| Full suite | **570**, 0 failures, 0 errors, exit 0 |
| `compileall` | exit 0 |
| M4 / M5 / M9 | each killed by its own test |
| Manifest (455 files) | `9263b53e5cd5bcbed9b24a8a52d0de8366167b07f989f0f3008d4a1b4da10461`, unchanged |
| Git archive | `eea489248f01dd92e5bbce510269d33465b2f74f6c3b9a4c99d357715b82f9da`, unchanged |

PR #21 CI stays green: `test (3.10)` and `test (3.12)` **SUCCESS** (run `46716591636`).

## 5. The remaining blocker — exact

PR #21 targets `inspector/trusted-20261201`, protected by ruleset `protect-trusted-inspector-source`
(id `28492416`): `required_approving_review_count = 1`, `bypass_actors = []`,
`current_user_can_bypass = never`, enforcement active.

Live state of PR #21 right now:

```
state            OPEN
isDraft          true
mergeable        MERGEABLE
mergeStateStatus BLOCKED
reviewDecision   REVIEW_REQUIRED
```

The repository has exactly one collaborator (`nafeZ1361`). GitHub does not permit self-approval, and
the ruleset has no bypass. Therefore:

**Required action (external, human):** add a second collaborator with write access and have them
review and approve PR #21 at head `fd71001…`. Everything else is done.

Once approved and merged, the same harness executes from `refs/heads/inspector/trusted-20261201`; the
`ref` and `workflow_ref` claims then match, the blocker list empties and the gate reports `ACCEPTED`.
That last step is an inference from the code path — it is **not** a result I can produce without the
approval, and I am not claiming it as one.

## 6. What was not done

No merge. No force-push. No ruleset change. No self-approval. `main` untouched
(`branches/main.protected = true`, no pushes). PRs #19, #20, #21 all remain Draft and unmerged.
Phase 7 not started.

## 7. Evidence

`docs/audit/2026-12-01-phase6-oidc/evidence/`

| Item | Value |
|---|---|
| Validation run | https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46716760468 |
| `report.json` | `42dc37d13bbcde43e54d4012bb6b46cb6fb3858a59afeeff139185c6bf6d7bf2` |
| `evidence-index.json` | `1b37249e3b266f0c30da6f527cd1787f66efdf96d7e6f5719246506c7ad1e04f` |
| harness script | `bf3a295b60218adcad9dbcd5d92af56b12fbaa6db61acfabb3e19866ba66d76d` |
| PR snapshot | `evidence/pr21.json` (`mergeStateStatus: BLOCKED`, `reviewDecision: REVIEW_REQUIRED`) |
| Ruleset snapshot | `evidence/ruleset-28492416.json` |
