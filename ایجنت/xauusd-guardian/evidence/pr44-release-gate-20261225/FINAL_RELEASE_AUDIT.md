# Final release audit — PR #44 (Mission 2)

- Repository: nafeZ1361/ketabkhane-ai-xauusd
- PR: #44 (open, not merged, not draft)
- Branch: arena/32cb9841-ketabkhane-ai-xauusd
- Audited code SHA: b52126ab81247a24fbb0ac7c26a0ca36d716bdf4
- Base: main at c667cdb5ed3ad2707a6205bb2c672c93f409c00e (unchanged)
- Date: 2026-12-25 (local)

## Verdict: BLOCKED_PENDING_OWNER_DECISION

The engineering controls added in this run are ready for review. The project is not ready for release or merge, because the research-integrity items below need owner decisions. No merge, no main change, no pin rewrite, no DEC change, no DEMO/LIVE or broker work was done.

## Reasons for the verdict

1. Two registered pins do not match their canonical files (F-01, F-02). Correcting them needs a recorded decision.
2. The canonical gates source is in conflict between DEC-2026-032 and commit 1dad958 (F-11). The repository evidence points to config/gates.yaml, but the choice is the owner's.
3. The A3 DSR/PBO run was not pre-registered, and its PBO gate was switched off after a failing result (F-04, F-05). Statistical acceptance is BLOCKED.
4. The A3 data file is absent, so the run cannot be reproduced (F-07).
5. Phase 5 is blocked on D-008. Phase 6 is not started (ACCEPTANCE_MATRIX.md).

## Answers to the mission questions

**What was actually fixed?**
- Hash control: a manifest of pinned artifacts (validation/PIN_MANIFEST.json) and a checker (scripts/check_hash_pins.py) that fails on any change to a canonical file or pin, on CR bytes, on a missing expected file, and on a BLOCKED entry whose error is no longer OPEN.
- scripts/hash_gates.py: now hashes config/gates.yaml, prints by default, and refuses to write a pin without an existing DEC reference.
- .gitattributes: LF pinned for validation/** and config/gates.yaml. This removes the CRLF mechanism behind the two wrong pins. No blob changed.
- CI: ci.yml and gov-drift.yml run the hash checker and the error ledger. Before this, gov-drift checked only test counts.
- Tests: tests/test_hash_pins.py, 14 negative tests. Test-count claims updated to 165 in CURRENT_STATE.md, 01_STATE.md and AI_HANDOFF.md.
- Provenance: scripts/hash_provenance.py reads every committed version of each hashed file from Git.
- Not changed on purpose: both wrong pin values, DEC-031, DEC-032, the evidence files, and the history.

**Which tests ran, on which SHA?**
All the local checks in VERIFICATION_RESULTS.md ran on b52126a: pytest 165 passed, quality PASS at 84.79%, ledger PASS, hash pins PASS against the known state, compileall, encoding, hygiene, legacy transfer and parity, all exit 0. CI runs 51825042341 (test 3.10, test 3.12, drift-check) and 51825042331 (governance drift) succeeded on b52126a.

**What is still open?**
F-01, F-02, F-04, F-05, F-06, F-07, F-08, F-11, F-12, F-13, F-14, F-15, F-16, F-17, F-19 (see FINDINGS_REGISTER.md). Also, from the earlier audit and not re-verified in this run: the swap model, unwired regime/fracdiff/ml modules, and the thin indicator tests.

**Which decisions belong only to the owner?**
1. Canonical gates file: A) config/gates.yaml (repository evidence favours this), or B) restore validation/gates.yaml. Then re-pin via DEC.
2. Pin disposition for validation/gates.sha256 and validation/prereg/gap_sensitivity.sha256: re-pin to the committed LF digests (new DEC), or retire them. The CRLF digests are not reproducible from the repository and should not be used.
3. Whether DEC-2026-032's M=1 reinterpretation and PBO switch-off are accepted as recorded, or treated as post-result changes.
4. Whether the A3 run is accepted as a negative finding only (recommended by the evidence), or closed as not admissible.
5. Whether a copy of data/sample_300k.tsv matching hash c06a6284… may be supplied, or the data is accepted as not reproducible.
6. Whether to authorise the history rewrite that ERR-0017 needs (force-push). Not requested; not done.
7. Which Guardian tree is authoritative for PHASE6_PLAN.md references (F-13).

**Is the project ready for delivery?**
- The engineering controls in this PR: ready for review.
- The project as a research release: no. The research-integrity items above are blocked by owner decisions, and no statistical acceptance exists.
- Merge: not recommended until decisions 1–3 are recorded. Merging remains a separate explicit instruction.

## Limits of this audit

- Phase 4 and 4b records were not re-verified against their cited artifacts (E1 in ACCEPTANCE_MATRIX.md).
- DSR and PBO were not recomputed from the trial records. The numbers are as recorded.
- The UI coverage gap (ERR-0016) and the strategy-search-space gap (ERR-0015) were not addressed in this run.
- CI on the evidence commit that adds this folder was not checked by this run; see the run list in VERIFICATION_RESULTS.md.
