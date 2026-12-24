# Phase 6 — ruleset change, PR #21 merge, and why acceptance did not arrive

**Date:** 2026-12-02 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Ruleset change:** **done and verified**
**PR #21:** **merged** at `76eb8c0307671cd35aa5e74c49f644cb742f99c8`
**Trusted Inspector:** ran, technical job **PASS**, publisher job **FAILED**
**Phase 6 acceptance:** **not achieved** — `acceptance_gate=ACCEPTED` was never produced

---

## 1. Ruleset change — `require_last_push_approval` disabled

Ruleset `protect-trusted-inspector-source` (id `28492416`):

| Field | Before | After |
|---|---|---|
| `require_last_push_approval` | **true** | **false** |
| `required_approving_review_count` | 0 | 0 |
| `dismiss_stale_reviews_on_push` | true | true |
| `require_extra_approval_for_unattributed_changes` | true | true |
| rules `deletion`, `non_fast_forward`, `pull_request` | present | present |
| `enforcement` | active | active |
| `bypass_actors` | `[]` | `[]` |
| `current_user_can_bypass` | never | never |
| `updated_at` | `2026-12-01T20:57:12.865+03:30` | `2026-12-02T14:34:24.957+03:30` |

Verified by independent `GET` before and after, compared field by field with only that one field
normalised: `all_other_fields_identical: true`. Nothing else was touched, nothing was disabled or
deleted, no bypass was created, and `main` stayed protected.

`main` / `protect-main` untouched. No source code, PR content or other rule was modified by this step.

## 2. PR #21 merged

```
state        MERGED
mergedAt     2026-12-02T11:08:15Z
mergeCommit  76eb8c0307671cd35aa5e74c49f644cb742f99c8
head         b4644c8e4c935407057bdd270b9b6eafc9206bf7  (matched before merge)
```

Merge was pinned to that exact head with `--match-head-commit`. The trusted branch
`inspector/trusted-20261201` now points at `76eb8c0`. PRs #19 and #20 remain OPEN, Draft, unmerged.

## 3. Trusted Inspector run after the merge

Run [46868200233](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46868200233), push to
the trusted branch at `76eb8c0`:

| Job | Result |
|---|---|
| `Execute frozen snapshot in isolated job` (windows-latest) | **success** |
| `Verify trusted Inspector job and issue final acceptance` (ubuntu-latest) | **failure** |

Job 1 produced a genuine technical PASS:

```
technical_verdict        PASS (10/10)
target_sha_actual        cebb6e7566287c7371329d26e7475e3cc0c84239
trusted_workflow_source  PROTECTED_REF_MATCHED
acceptance_gate          DEFERRED_TO_PUBLISHER
blockers                 [PUBLISHER_MUST_VERIFY_TRUSTED_WORKLOAD_IDENTITY]
focused / full / compile 21 / 570 / exit 0
M4 / M5 / M9             each killed by its own test
manifest 9263b53e…  archive eea489…   both unchanged
```

The gate was deliberately deferred to a second job that re-verifies identity on a fresh runner. That
job never produced a verdict.

## 4. Root cause — one missing character

Job 2's step `Verify trusted job result and publisher OIDC` runs under `bash` and fails immediately:

```
/home/runner/work/_temp/0a57dd85-….sh: line 92: syntax error near unexpected token `('
/…/….sh: line 92: `    fh.write(f"- publisher identity: **{identity.get('verified')}**\n")'
```

Line 92 is Python. The cause is one line earlier in the script:

```bash
export GITHUB_OIDC_TOKEN="$(python -c 'import json,sys; print(json.load(sys.stdin)["value"])' <<< "$OIDC_JSON")
```

The double quote after `=` is **never closed**. Bash therefore treats everything that follows — the
`python - <<'PY'` line, the heredoc body, the terminator — as part of one unterminated string, and only
resumes parsing when it meets another `"` deep inside the Python code, which is where it hits `(` and
dies at line 92.

Proof, reproducible locally with Git's bash on the extracted block:

| File | `bash -n` |
|---|---|
| `block-extracted.sh` (as merged) | **exit 2**, `line 92: syntax error near unexpected token '('` |
| `block-fixed.sh` (+1 `"` at end of line 6) | **exit 0**, no output |

The two files differ by exactly one byte.

**Fix:** end that line with `)"` instead of `)` — append a closing double quote:

```bash
export GITHUB_OIDC_TOKEN="$(python -c '…' <<< "$OIDC_JSON")"
```

Equivalently, drop the opening `"` after `=`. Either is a one-character change in
`.github/workflows/guardian-phase6-trusted-inspector.yml`.

## 5. Consequences

- No `acceptance_gate=ACCEPTED` exists anywhere. Job 1 says `DEFERRED_TO_PUBLISHER`; job 2 never ran a
  line of its verification code.
- The final acceptance artifact was not produced: run 46868200233 has exactly one artifact,
  `guardian-phase6-raw-evidence` (61,578 bytes, job 1). The upload step for
  `guardian-phase6-final-inspector-evidence` logged `No files were found`.
- Phase 6 is **not accepted**, and I am not claiming otherwise.

## 6. What is required to finish

1. Fix the one character on a branch off `inspector/trusted-20261201` and merge it (a normal PR).
2. Re-run the trusted Inspector from the trusted branch and confirm `acceptance_gate = ACCEPTED`.

This was **not** done here because the task explicitly forbids modifying workflows. It is the sole
remaining blocker; everything else is verified.

Note for that step: the ruleset now has 0 required approvals and `require_last_push_approval: false`,
so the follow-up PR would merge without any review at all. Given this is the trust anchor, restoring
`required_approving_review_count` to 1 and re-enabling `require_last_push_approval` once the fix lands
is worth doing.

## 7. What was not done

No workflow or source modification. No fabricated approval. No bypass of any rule. `main` untouched.
PRs #19 and #20 untouched. Phase 7 not started.

## 8. Evidence

`docs/audit/2026-12-02-phase6-merge/evidence/`

| File | Content |
|---|---|
| `ruleset-before.json`, `ruleset-after.json`, `ruleset-request.json` | live ruleset before/after and the exact PUT body |
| `comparison.json` | field-by-field result, `all_other_fields_identical: true` |
| `pr21-merged.json` | MERGED, merge commit `76eb8c0…` |
| `run-46868200233.json` | job and step conclusions |
| `run-46868200233/report.json` | job 1 technical report |
| `block-extracted.sh`, `bash-n-original.txt` | the failing block and its `bash -n` error |
| `block-fixed.sh`, `bash-n-fixed.txt` (empty) | the one-byte fix and a clean parse |
