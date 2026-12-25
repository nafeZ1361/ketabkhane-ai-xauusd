# Acceptance matrix — PR #44 (audited code SHA b52126ab81247a24fbb0ac7c26a0ca36d716bdf4)

Rule: a gate counts as accepted only with independent evidence. Developer self-approval does not count (D-029). This matrix records what is evidenced; it does not change any phase status.

## A. This PR (repository governance and research controls)

| Criterion | Status | Evidence |
|---|---|---|
| Pins match canonical bytes | NOT MET (2 of 3 registered pins) | `scripts/check_hash_pins.py` (known-state BLOCKED); `HASH_PROVENANCE.json` |
| Canonical gates source defined | NOT MET (owner decision) | DEC-032 vs commit 1dad958 conflict (FINDINGS F-11) |
| Hash-check tool validates the canonical file | MET | `scripts/hash_gates.py` hashes config/gates.yaml; `tests/test_hash_pins.py::HashGatesTests` |
| CI rejects an altered hash | MET (tested) | Unit tests (14); CLI demonstration (1-byte append to config/gates.yaml → exit 1; sidecar set to zeros → exit 1) |
| Drift check covers hashes, sidecars, ledger, deleted files | MET | ci.yml and gov-drift.yml run check_hash_pins.py and check_error_ledger.py (CI run 51825042341, steps success) |
| LF pinned for hashed paths | MET | `.gitattributes`; `git check-attr eol` = lf; no blob changed |
| No silent pin rewrite | MET | `hash_gates.py --write` refused without an existing DEC reference (test + CLI) |
| Historical records preserved | MET | No DEC entry, evidence file or commit rewritten; ancestry verified |
| Test count documents match collection | MET | 165 collected; CURRENT_STATE, 01_STATE and AI_HANDOFF updated; gov-drift claim check uses 165 |
| Ledger chain intact | MET | `scripts/check_error_ledger.py`: PASS (17 records, 10 fixed, 7 open) |

## B. Statistical acceptance (DSR/PBO, A3 grid)

| Criterion | Status | Evidence |
|---|---|---|
| Pre-registration before execution | NOT MET | DEC-031 admission; commit d9d7914 (FINDINGS F-04) |
| DSR ≥ 0.95 | NOT MET | DSR = 0.007103 (`docs/evidence/a3_stats.json`) |
| PBO ≤ 0.20 | NOT EVALUATED (gate switched off after failing) | PBO = 0.728571; DEC-032 |
| Data reproducible | NOT MET | data/sample_300k.tsv absent (F-07) |
| Cost assumptions stated and applied | NOT MET | prereg says no costs (F-08) |
| Out-of-sample period | NOT MET | `oos: DEFERRED_NO_VALID_OOS` |
| STATISTICAL_ACCEPTANCE | **BLOCKED** | RESEARCH_INTEGRITY_DSR_PBO.md |

## C. Phase 5 — Firewall (Guardian branch arena/2dba1a42-…, PHASE5_PLAN.md, D-028)

Status recorded on that branch: PRE-REGISTERED / BLOCKED ON D-008. Kept unchanged.

| Entry gate | Requirement | Status | Evidence |
|---|---|---|---|
| E1 | Phase 4 and 4b acceptance records verified against cited independent evidence | NOT VERIFIED BY THIS AUDIT | Records exist (PROJECT_STATE.md rows 4, 4b; D-024, D-027). Cited artifacts were not re-hashed in this run. |
| E2 | D-008 closed: hermetic Python 3.11, pinned transitive deps, verified hashes, offline reproducible install | NOT MET | D-008 status ACCEPTED_PROVISIONAL; text: "the environment is not hermetic yet" |
| E3 | Owner-approved scope recorded in D-028 | MET (as recorded) | D-028: "Owner explicitly approved preparation and execution of permitted Phase 5 work" |
| E4 | Redaction cannot be disabled by API or config; negative tests | NOT EVIDENCED | No Phase 5 code or tests on the branch (tree listing: no firewall, IPC or kill-switch files) |
| E5 | Nested AGENTS.md scope unambiguous | NOT EVIDENCED | Nested AGENTS.md exists; no scope-clarification record found |

| Gate | Weight | Accepted points | Reason |
|---|---|---|---|
| F1 Typed contracts | 10 | 0 | NOT STARTED (entry gates unmet) |
| F2 Fail-closed policy | 12 | 0 | NOT STARTED |
| F3 Risk revalidation | 12 | 0 | NOT STARTED |
| F4 Worker and IPC | 15 | 0 | NOT STARTED |
| F5 Kill switch | 15 | 0 | NOT STARTED |
| F6 Disabled execution boundary | 15 | 0 | NOT STARTED |
| F7 Redaction and audit | 13 | 0 | NOT STARTED |
| F8 Adversarial verification | 8 | 0 | NOT STARTED |
| **Total** | **100** | **0 / 100** | Phase 5 completion = 0% |

## D. Phase 6 — Backtest (PHASE6_PLAN.md, present on this PR and on the Guardian branch)

Status: NOT STARTED. Its own text says it waits for Phase 5 acceptance. No backtest is validated by this audit.

| Criterion (PHASE6_PLAN.md 1–11) | Status |
|---|---|
| 1 No look-ahead | NOT IMPLEMENTED |
| 2 Forming bars rejected | NOT IMPLEMENTED |
| 3 Determinism | NOT IMPLEMENTED |
| 4 Data integrity fail-closed | NOT IMPLEMENTED |
| 5 Explicit execution and cost assumptions | NOT IMPLEMENTED |
| 6 Risk sizing via accepted Phase 4 contract | NOT IMPLEMENTED (depends on Phase 4 evidence and Phase 5) |
| 7 No trading surface | NOT IMPLEMENTED (requirement; no code exists to check) |
| 8 Metrics consistent with ledger | NOT IMPLEMENTED |
| 9 Regression and mutation tests | NOT IMPLEMENTED |
| 10 Full suite, compileall, SHA-256 sidecars | NOT IMPLEMENTED |
| 11 Independent Inspector PASS | NOT IMPLEMENTED |

Phase 6 accepted: 0 of 11. Phase 6 must not be treated as started.

## E. Phase status summary

| Phase | Status in this audit |
|---|---|
| 5 Firewall | PRE-REGISTERED / BLOCKED (0/100) |
| 6 Backtest | NOT STARTED (0/11) |
| A3 statistical acceptance | BLOCKED |
| This PR (engineering controls) | Ready for review; overall blocked by owner decisions (see FINAL_RELEASE_AUDIT.md) |
