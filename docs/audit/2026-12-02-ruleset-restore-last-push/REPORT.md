# Ruleset `28492416` — `require_last_push_approval` restored to `true`

**Date:** 2026-12-02 (UTC) · 15:52 Asia/Tehran
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Ruleset:** `protect-trusted-inspector-source` (id `28492416`)
**Result:** **saved and verified**
**Files, branches, PRs, workflows changed:** none · **Merged:** nothing

---

## 1. Before / after

| Field | Before | After |
|---|---|---|
| `require_last_push_approval` | **false** | **true** |
| `required_approving_review_count` | 0 | 0 |
| `dismiss_stale_reviews_on_push` | true | true |
| `require_extra_approval_for_unattributed_changes` | true | true |
| `require_code_owner_review` | false | false |
| `required_reviewers` | `[]` | `[]` |
| rules | `deletion`, `non_fast_forward`, `pull_request` | same |
| `enforcement` | active | active |
| `bypass_actors` | `[]` | `[]` |
| `current_user_can_bypass` | never | never |
| `updated_at` | `2026-12-02T14:34:24.957+03:30` | `2026-12-02T15:52:50.122+03:30` |

Field-by-field comparison of the two saved snapshots with only that field normalised:
**`all_other_fields_identical: true`**. Nothing else was touched; the ruleset was not disabled, no
bypass actor was added, and `main` / `protect-main` were left alone (`branches/main.protected: true`).

## 2. GitHub response

```
PUT /repos/nafeZ1361/ketabkhane-ai-xauusd/rulesets/28492416   →  200
{"id":28492416,"name":"protect-trusted-inspector-source","target":"branch",
 "enforcement":"active","conditions":{"ref_name":{"include":["refs/heads/inspector/trusted-20261201"]}},
 "rules":[{"type":"deletion"},{"type":"non_fast_forward"},
          {"type":"pull_request","parameters":{"required_approving_review_count":0,
           "require_last_push_approval":true, ...}}], ...}
```

Independent `GET` afterwards:

```
require_last_push_approval        = true
required_approving_review_count   = 0
dismiss_stale_reviews_on_push     = true
require_extra_approval            = true
rules                             = deletion, non_fast_forward, pull_request
enforcement                       = active
bypass_actors                     = []
current_user_can_bypass           = never
```

Effective rules on the branch (`/rules/branches/inspector/trusted-20261201`) also report
`pull_request  true  0` — the setting is live, not just stored.

## 3. One correction to the premise

The request framing was "restore … after Phase 6 acceptance". **Phase 6 is not accepted.** The trusted
run after the PR #21 merge (`46868200233`) passed every technical check but failed in the publisher job
on a one-character bash defect, so `acceptance_gate=ACCEPTED` has never been produced.

I applied the change anyway, deliberately: the setting is a protective control, leaving it off while the
work is still in flight is the greater risk, and the change is exactly the one requested. Flagging it
rather than silently treating Phase 6 as done.

## 4. Interaction worth knowing

`require_last_push_approval: true` together with `required_approving_review_count: 0` is accepted by
GitHub and is the same combination that existed before this setting was disabled. In practice it means
the most recent push needs an approval, but zero approvals are required in total — so the review gate
is still effectively open. If the intent is a real review gate, `required_approving_review_count` must
also go back to `1`. I did not change it, because the instruction said one field only.

## 5. Evidence

`docs/audit/2026-12-02-ruleset-restore-last-push/evidence/`

| File | Content |
|---|---|
| `ruleset-before.json` | live ruleset before the write (`require_last_push_approval: false`) |
| `ruleset-request.json` | exact PUT body sent |
| `ruleset-after.json` | live ruleset after the write (`true`) |
| `comparison.json` | before/after comparison, `all_other_fields_identical: true` |
