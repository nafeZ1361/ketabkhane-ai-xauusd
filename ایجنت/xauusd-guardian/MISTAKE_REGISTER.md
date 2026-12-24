# MISTAKE_REGISTER — XAUUSD Guardian

Append-only. One entry per realised mistake that produced, or could have produced, a wrong claim.
Never rewrite an entry; add a new one that references it.

---

## M-001 — Framing a local commit as if the defect were unfixed everywhere

- **When:** 2026-12-09, `reports/TECHNICAL_AUDIT_20261209.md`.
- **What happened:** the audit reported the short-side ASK defect as live "on the shared base" after
  measuring `origin/work/guardian-dataset-aromarkets-20261204 @ d80e2a2`. It did not check that the
  **local** branch of the same name (`021aff5`) is 7 commits ahead and already contains the fix as
  `c603c9e`. A reader would have concluded no fix existed.
- **Root cause:** compared a remote ref by name and treated it as the branch. Ref name ≠ branch
  state when a local branch has no upstream and diverges.
- **Impact:** advisory only — no code, no acceptance, no merge decision was based on it.
- **Correction:** `reports/T012_ENGINE_VERIFICATION_20261209.md` §1, and
  `reports/RECOVERY_AUDIT_CURRENT.md`.
- **Prevention (applied):** before characterising a branch, run
  `git merge-base --is-ancestor <remote> <local>` and `git rev-list --count <a>..<b>`; never infer
  branch state from a remote-tracking ref that shares its name.

## M-002 — A filename that asserts a transformation the metadata refuses to certify

- **When:** created 2026-12-04 (`4593875`), detected 2026-12-09.
- **What happened:** the research database is named `xauusd_research_utc_corrected.sqlite3`, while
  its own provenance metadata records `timezone.state = UNVERIFIED`, rejects the EU-DST model at
  79.5 % agreement, and states that timestamps must not be converted and that timezone-dependent
  backtests stay prohibited. The importer line is precise — *"source DATE/TIME preserved as UTC
  without broker offset"* — i.e. relabelled, not converted.
- **Root cause:** the name describes the *intent* of the rebuild (stop applying a wrong offset)
  rather than the *proof state* of the result.
- **Impact:** every downstream consumer that trusts the filename inherits a false premise. This is
  the exact failure mode the charter forbids ("a filename containing UTC does not prove conversion").
- **Prevention (proposed, not applied — needs owner):** rename to
  `xauusd_research_rawstamp.sqlite3` or add a `PROVENANCE.json` sibling with
  `timezone_state: UNVERIFIED`; until then, treat the current name as a warning label.

## M-003 — Adding a "proof" test that cannot discriminate

- **When:** 2026-12-09, `test_short_target_triggers_on_ask_low_including_spread`.
- **What happened:** the new positive test passed on the **unfixed** engine. For a short, ASK ≥ BID,
  so a take-profit reachable on ASK is always reachable on BID; the test could never distinguish the
  fix from the defect.
- **Impact:** none on the verdict — it was caught by running it red-first, and it is documented as
  coverage-only in §5 of the T-012 report. Had it been cited as proof, it would have been fabricated
  evidence.
- **Prevention (applied):** every regression test must be run against the unfixed code first and must
  fail there; a test that passes both ways is labelled *coverage*, never *evidence*.


## M-004 — A status file that said "NOT STARTED" about work already accepted elsewhere

- **When:** detected 2026-12-09 (T-014); introduced progressively between 2026-11-22 and 2026-12-04.
- **What happened:** `PROJECT_STATE.md` stated "Phase 5 … NOT STARTED" through Phase 11, while the
  remote repository carried D-034 … D-057 — independent acceptance of Phases 5, 6, 7, 8, 10, 11 — and
  30 open PRs. A new agent reading the file would have restarted finished work; an owner reading it
  would have concluded the project was far behind where it is.
- **Root cause:** the state file is only updated on the branch where work happens. Because none of
  those branches were merged, the update never reached the checked-out tree; nothing reconciled the
  two, and CI drift checks the root research docs, not this file.
- **Impact:** no code or acceptance decision was based on it, but it is the single most misleading
  document in the repository — it fails in the direction that wastes the most effort.
- **Correction:** `PROJECT_STATE.md` now carries a phase table citing a decision ID and the tree that
  holds it for every phase (D-062); the old table is retained as history.
- **Prevention (applied):** no status row may state a phase state without naming the decision ID and
  the ref where that decision exists. "NOT STARTED" is only admissible with a search that shows it.

## M-005 — Incomplete source-shape validation during R43-02 scripted edits

- **When:** 2026-12-24, R43-02 migration implementation on PR #43.
- **What happened:** an automated text edit added revision-payload writes but initially failed to add the corresponding revision_payloads list declaration because the replacement pattern assumed a different source line shape. The new regression test also initially omitted the required MarketStore quota_bytes argument. Follow-up migration-suite updates also missed existing assertions that expected only three migrations after migration 0004 was added.
- **Root cause:** source edits were generated from string-pattern assumptions without validating every resulting source block, constructor signature, and migration-version expectation before the first push.
- **Impact:** intermediate CI runs failed and remediation required additional correction commits. No PASS or acceptance claim was made from those intermediate runs; the final exact-SHA checks passed.
- **Correction:** re-fetched and inspected the affected source, added the missing list initialization and test argument, updated migration discovery/reversal/storage expectations, then reran Guardian CI and the root matrix on exact SHA 5cce127.
- **Prevention:** after scripted edits, re-read each complete modified function/test block, verify constructor signatures and migration inventory assertions, and require exact-SHA CI before replying to or resolving a review thread.

## M-006 — SHA-256 manifest helper used an incomplete round-constant table

- **When:** 2026-12-25, final PR #43 evidence-package refresh.
- **What happened:** a shortened in-tool SHA-256 implementation used to refresh the manifest omitted several SHA-256 round constants. Re-verification against the standard SHA-256("abc") known vector failed and showed the refreshed manifest hashes did not match the stored files.
- **Root cause:** the helper implementation was copied in abbreviated form and was not checked against a known vector before being used to produce evidence hashes.
- **Impact:** the manifest refresh was invalid. The mismatch was detected before any claim of manifest PASS; the earlier verified manifest was not represented as the result of this refresh.
- **Correction:** replaced the helper with the full standard SHA-256 constant table, verified SHA-256("abc") against the published known digest, and recalculated every manifest entry from the current GitHub file contents.
- **Prevention:** never use an untested hash helper for evidence; validate a known vector first, then verify every manifest entry's digest and byte length after commit.

## M-007 — Second manifest refresh still used an incomplete SHA-256 constant table

- **When:** 2026-12-25, after the M-006 correction attempt.
- **What happened:** the first replacement of the SHA-256 helper still omitted two round constants. The known-vector check failed again and the manifest verification showed mismatches; no manifest PASS claim was made.
- **Root cause:** the helper was manually recopied rather than imported from a trusted standard-library implementation, allowing the same omission to recur.
- **Impact:** a second evidence-manifest refresh was invalid and required another correction cycle. No code or project acceptance status was affected.
- **Correction:** used a 64-entry constant table, asserted its length, verified SHA-256("abc") against the published digest, then recalculated and re-verified every manifest entry against GitHub file contents and byte lengths.
- **Prevention:** prefer a standard cryptographic library for SHA-256. If unavailable, validate both the full constant count and a published known vector before generating or verifying manifests.
