# Ruleset change, PR #21 review and Phase 6 status

**Date:** 2026-12-01 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Ruleset change:** **SUCCESS**
**PR #21:** **BLOCK**
**Phase 6:** **`NOT_ESTABLISHED`** (unchanged)
**Phase 7:** not authorized

---

## 1. Ruleset change — SUCCESS

Target: `protect-trusted-inspector-source` (id `28492416`), branch `refs/heads/inspector/trusted-20261201`.

| Field | Before | After |
|---|---|---|
| `required_approving_review_count` | 1 | **0** |
| `dismiss_stale_reviews_on_push` | true | true |
| `require_last_push_approval` | true | true |
| `require_extra_approval_for_unattributed_changes` | true | true |
| rules `deletion`, `non_fast_forward` | present | present |
| `enforcement` | active | active |
| `bypass_actors` | `[]` | `[]` |
| `current_user_can_bypass` | never | never |

Verified by an independent `GET` after the `PUT`: a normalised comparison of every field except the
approval count reports **identical**; only the count changed. The ruleset was **not** disabled and no
bypass actor was created.

`protect-main` (`28492411`) and the pre-existing `main` ruleset (`28491450`) were **not** touched:
`rules/branches/main` still returns `deletion`, `non_fast_forward`, `pull_request`, and
`branches/main.protected` is `true`.

**Security note you should weigh:** with zero required approvals, the trusted inspector source can now
be changed by the sole write-capable account without any review. That is precisely the review gate the
trust anchor relied on. I did not revert it, because the change was explicitly requested; recommend
restoring it to `1` as soon as the immediate need is served, and before any change to the harness is
merged.

## 2. Permissions — all required capabilities present

| Capability | Evidence |
|---|---|
| Repository administration | `repos/…` → `permissions.admin: true` |
| Rulesets read/write | created `28492411`, `28492416`; updated `28492416` (PUT 200) |
| Pull request read/write | comments posted on #19, #20, #21 |
| Branch and commit read/write | pushed `inspector/trusted-20261201` (`097a427a…`, `0ca21ff8…`) |
| Actions workflow and run read | listed runs, viewed jobs/steps |
| Checks read | `statusCheckRollup` on PR #21 |
| Workflow artifact read | downloaded artifacts from runs `46686390283`, `46689307291`, `46700178249` |

Token scopes reported by `gh auth status`: `gist`, `read:org`, `repo`, `workflow`.
No permission was missing; nothing was skipped.

## 3. PR #21 — BLOCK

`work/phase6-inspector-acceptance-20261201` → `inspector/trusted-20261201`, head `c37bc065…`, Draft,
0 reviews, one file changed (`guardian_phase6_trusted_inspector.py`, +28 −6).

### 3.1 Security defect — `identity_verified` becomes self-attestation

The diff sets:

```python
runtime_identity_verified = all((
    os.environ.get("GITHUB_ACTIONS", "").lower() == "true",
    bool(report["run_id"]) and str(report["run_id"]).isdigit(),
    bool(report["run_attempt"]) and str(report["run_attempt"]).isdigit(),
    bool(report["runner_name"]),
    report["runner_os"] == "Windows",
    report["workflow_ref"] == trusted_ref,
    bool(report["workflow_sha"]),
    report["workflow_sha"] == os.environ.get("GITHUB_SHA", ""),
))
report["identity_verified"] = runtime_identity_verified
```

Every input is produced by the same run that performs the check. This proves “a GitHub Actions run of
this workflow happened here”, which was already known, and says nothing about a separate inspector
principal. Turning it into `identity_verified: true` is a false attestation — and it is the only thing
that removes `INSPECTOR_IDENTITY_NOT_VERIFIED`.

### 3.2 Governance defect — the review gate is deleted, not decided

```python
if not technical_pass:
    acceptance_blockers.append("TECHNICAL_VERIFICATION_FAILED")
...
report["human_reviewer_independence"] = "NOT_REQUIRED_BY_PHASE6_PLAN"
report["acceptance_gate"] = "ACCEPTED" if not acceptance_blockers else "NOT_ESTABLISHED"
report["verdict"] = "PASS" if not acceptance_blockers else "BLOCK"
```

The frozen plan requires an *independent read-only Inspector PASS* (criterion 11). It does not state
that self-asserted runtime metadata satisfies that criterion. Waiving independent review is an owner
decision that belongs in `DECISIONS_LOG` with its residual risk, not a constant in code that
reclassifies the blocker.

Combined effect: trusted ref matched + identity “verified” + no human blocker → `ACCEPTED` / `PASS`,
derived entirely from the workflow vouching for itself. That is the superficial PASS the standing
brief forbids.

### 3.3 CI is red

`CI — Test & Evidence Gate` run [46696884085](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46696884085):
`test (3.10)` and `test (3.12)` both **FAILURE**, `2 failed, 118 passed`, cause
`SchemaError: input file not found: data/sample_300k.tsv`. The fixture is gitignored and absent — a
pre-existing repository condition unrelated to this diff, but the checks are not green.

Nothing was merged; PR #21 stays Draft.

## 4. Trusted Inspector — re-run after the ruleset change

Run [#46700178249](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46700178249)
(dispatch from `inspector/trusted-20261201`): **success**.

| Item | Value |
|---|---|
| Target SHA | `cebb6e7566287c7371329d26e7475e3cc0c84239` (checkout verified) |
| Technical verdict | **PASS**, 10/10 |
| Focused / full / compileall | 21 · 570 · exit 0 |
| M4 / M5 / M9 | each killed by its own test |
| `trusted_workflow_source` | `PROTECTED_REF_MATCHED` |
| `identity_verified` | **false** |
| `acceptance_gate` | **`NOT_ESTABLISHED`** |
| Blockers | `INSPECTOR_IDENTITY_NOT_VERIFIED`, `INDEPENDENT_HUMAN_REVIEW_NOT_ESTABLISHED` |
| Manifest / archive | `9263b53e…` / `eea489…`, both unchanged |

The ruleset change did not loosen the harness: it still refuses to accept.

## 5. Remaining blockers

1. **`INSPECTOR_IDENTITY_NOT_VERIFIED`** — no separate principal executes or countersigns the inspection.
2. **`INDEPENDENT_HUMAN_REVIEW_NOT_ESTABLISHED`** — single collaborator; no human approval on any PR.
3. **Review gate at 0** on the trusted source — restore to `1` before merging harness changes.
4. **PR #21 open with a security defect** — do not merge as written.

## 6. Verdicts

| Item | Result |
|---|---|
| Ruleset change | **SUCCESS**, scoped and verified |
| Permissions | complete |
| PR #21 | **BLOCK** |
| Phase 6 | **`NOT_ESTABLISHED`** |
| Phase 7 | **not authorized** |
| PR #19 / #20 / #21 | Draft, unmerged |

## 7. Evidence

`docs/audit/2026-12-01-phase6-pr21-review/evidence/`

| File | Content |
|---|---|
| `ruleset-28492416-before.json` | ruleset before the change (approvals = 1) |
| `ruleset-28492416-request.json` | exact PUT body (only the count differs) |
| `ruleset-28492416-after.json` | ruleset after the change (approvals = 0) |
| `main-rules-after.json` | effective rules on `main`, unchanged |
| `pr21.json`, `pr21.diff` | PR metadata and the reviewed diff |
| `report.json`, JUnit and mutation logs | trusted inspector run 46700178249 |
