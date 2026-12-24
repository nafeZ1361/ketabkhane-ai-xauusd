# TASK_REGISTRY — XAUUSD Guardian
> **Finalization classification (2026-12-09):** every task is classified in
> `reports/FINALIZATION_LEDGER_20261209.md` — 16 COMPLETE, 2 IMPLEMENTATION COMPLETE /
> ACCEPTANCE PENDING, 7 BLOCKED, 1 DUPLICATE (T-021 → canonical T-014). No new tasks are created
> beyond those already registered.

Single authoritative task ledger. Created 2026-12-09 (UTC `2026-12-09T15:57:34Z` /
Asia/Tehran `2026-12-09T19:27:34+03:30`). No second status file exists; do not create one.

Status vocabulary (fixed): `NOT_STARTED / IN_PROGRESS / PASS / FAIL / BLOCKED / NOT_RUN / ACCEPTED`.
`PASS` = the task's own acceptance criteria were met with evidence. `ACCEPTED` additionally requires
an eligible independent inspector (Directive §8) — **no task in this file is ACCEPTED.**
Priority: P0 safety/correctness · P1 reference backtest + required engineering · P2 docs/handoff · P3 optional.

| ID | Component / path | Reason | Depends on | Acceptance criteria | Test / evidence | Risk | Status | Blocker / owner |
|---|---|---|---|---|---|---|---|---|
| T-001 | `reports/RECOVERY_AUDIT_20261209.md` | Recover the real repo state before any change (Directive §1) | — | report exists, hashes verified, HEAD unchanged | `RECOVERY_AUDIT_20261209.md` = `3e1b11ba…faa0` | low | **PASS** | — |
| T-002 | branch/HEAD/PR/worktree leads | Verify every historical lead as a claim, not as truth (§1) | T-001 | each lead re-measured this session | git + REST reads; see `TECHNICAL_AUDIT_20261209.md` §1 | low | **PASS** | — |
| T-003 | `data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv` | Prove the raw feed is the one the claims describe (§5) | — | hash + row count + provenance match | `sha256=7556a810…34af`, rows `3,234,040`, `LINES=3234041` incl. header; first/last bars matched verbatim against the DB (T-025) | low | **PASS** | — |
| T-004 | `data/research/xauusd_research_utc_corrected.sqlite3` | Prove the corrected DB is the claimed artifact | T-003 | hash matches, M1+M5 = 3,881,786, 0 duplicates | `sha256=2cb882e6…f2f6`, M1 3,234,040 + M5 647,746, dupes 0 | medium — **name asserts more than the evidence supports** | **PASS** (existence/integrity) | see T-006 |
| T-005 | `src/guardian/domain/backtest.py` short side | P0 correctness: short SL/TP compared against BID (§4B) | — | short triggers evaluated on ASK = BID + spread, with a regression test that fails without the change | **red/green proven 2026-12-09**: 4 discriminating tests fail on `d80e2a2`, 58 backtest + 1225 unit tests pass on `5afffc2` — `reports/T012_ENGINE_VERIFICATION_20261209.md` | high | **TESTED** | not merged, not inspected; canonical ref undecided (T-012) |
| T-006 | broker server time / DST | Timezone-dependent work is prohibited until proven (§4A, §5) | owner + broker evidence | dated broker evidence for server offset **and** DST rule; no inference from a few observations | `reports/B02_BROKER_EVIDENCE_MATRIX_20261210.md`: 11/16 requirements VERIFIED_NOW from `broker_spec_xauusd.json` (34 fields with per-field provenance, 2026-12-04); EU-DST REJECTED at 79.54 %; commission `UNKNOWN`, sessions `MISSING`, historical applicability `MISSING` | high | **BLOCKED** | owner: three documents only — server timezone/DST with effective dates, session schedule, commission schedule |
| T-007 | reference backtest on the corrected DB | Directive §5 deliverable | T-006, T-009 | reproducible command + versioned config + deterministic hashes + engineering vs strategy verdicts split | **not run** — see T-006; running it now would produce a number whose time axis the project itself refuses to certify | high | **BLOCKED** | T-006 |
| T-008 | cost model (spread/commission/slippage/swap) | Performance claims are invalid without it (§5) | owner + broker | per-lot/per-side commission with effective dates, spread model, slippage, swap | dataset spread p50 = **9** points vs **30** in the older CSV — cost models are not transferable (`conflicts` block) | high | **BLOCKED** | owner: broker commission schedule |
| T-009 | Pine v5 `DIY Custom Strategy Builder [ZP]` | Directive §6 integration input | file must exist | source located, version confirmed (Pine v5) | **absent**: 0 `.pine` files, 0 hits for `DIY Custom Strategy Builder`, `Range Filter`, `Rational Quadratic` in the whole workspace | medium | **BLOCKED** | owner: supply the `.pine` file (exact name requested) |
| T-010 | this registry | One authoritative ledger (§2) | T-001 | single file, no duplicate status docs | this file | low | **PASS** | — |
| T-011 | independent inspection of any candidate | Acceptance gate (§8) | candidate commit | distinct identity, clean env, exact SHA, sealed verdict | **no candidate commit exists**; `GuardianInspector` last used at Phase 4 (`15a210a`) | high | **NOT_RUN** | no eligible inspector engaged |
| T-012 | `fix/atr-short-ask-current-base-20261204` vs `fix/backtest-short-exit-spread-20261204` | Two branches, one defect, identical engine patch (§3) | owner decision | exactly one branch kept, the other marked SUPERSEDED with provenance preserved | `backtest.py` byte-identical; differ by one test only; owner chose `5afffc2` / PR #33 (D-061, 2026-12-09T17:30:57Z) | medium | **PASS** (classification) | merge/close still forbidden; no git action taken |
| T-013 | `main` governance drift | CI red on the default branch since 2026-11-26 | token | drift sentinel green on `main` | 12 consecutive failures, run #34→#45, `c667cdb` | medium | **BLOCKED** | needs authenticated token to read the failing lines |
| T-014 | `PROJECT_STATE.md` | States Phase 5–11 NOT STARTED while 30 PRs exist | T-012/T-013 order | one state file that matches the branch topology | **done 2026-12-09 (D-062)**: phase table rebuilt; every row cites a decision ID plus the tree that holds it; old table retained as history | medium | **PASS** | — |
| T-021 | `PROJECT_STATE.md` phase table | M-004: a stale status file could restart finished phases | T-014 | no phase row without a decision ID and its ref | D-062; table at lines 6–40 of `PROJECT_STATE.md`; 21 forward-cited decisions | medium | **DUPLICATE** | canonical T-014 (finalization ledger) |
| T-022 | `test_backtest.py` long-side symmetry | A2: prove the long stop is evaluated on BID (mirror of the short ASK case) | T-012 (canonical) | test triggers on a BID low that the ASK low never reaches, and fails if the long side is shifted by the spread | **mutation proof**: `low + spread` → `assert 'END_OF_DATA' == 'STOP_LOSS'`, exit 1; bundle = 59 passed / 1226 passed — patch `29999abd…6fff` | low | **PASS** | patch not applied to any branch (review artefact only) |
| T-023 | `test_backtest.py` position accounting | A2: final-candle entry, gapped reversal, commission reconciliation | T-012 (canonical) | three tests, each failing when the corresponding engine defect is reintroduced | **three mutations**: guard removed → `() != (trade,)`; close at signal close → `1 == 2`; commission ×2 → `-10.10 != -10.07`; 62 passed / 1229 passed — patch `4f78ca25…6b04` | low | **PASS** | broker commission model not assumed; broker validation stays blocked (B-02) |
| T-024 | `firewall/risk.py` defence-in-depth | A7: pin the two properties only asserted in prose | T-012 (canonical) | budget backstop exercised; decision proven not to be an authorization | **mutation sweep**: 9/10 guards killed, the budget guard survived (unreachable), so a test was built that forces it; removing it → `assert True is False`, adding `authorized` → field-set mismatch; 67 passed — patch `1f6975ef…f97c` | medium | **PASS** | no risk-policy value invented; G8 stays IN_PROGRESS (B-06) |
| T-025 | `tests/unit/test_dataset_integrity.py` | A3: turn the dataset claims into executable invariants | T-003, T-004 | every invariant asserted against the real DB, read-only, mutation-proven | **9 tests + 2 mutations**: weekend injection → `assert 1 == 0`; OHLC inversion → `assert 1 == 0`; original DB hash unchanged; 1241 passed — patch `0e8b65c6…bc2` | medium | **PASS** | provenance is sampled (6/6 rows), not exhaustive; `content_sha256` derivation unverified; B-02 still open |
| T-026 | `src/guardian/reporting/reproduction.py` + `tests/unit/test_repro_harness.py` | A6: deterministic backtest harness with a manifest that cannot over-claim | T-012 (canonical) | identical inputs → byte-identical artefacts; tamper and assumption-promotion refused | **20 tests + 3 mutations**: run ×3 = `f396ebce…fb6d`; tamper check removed → DID NOT RAISE; `sort_keys` off → hash mismatch; engine commission ×2 → `b6384790…a1a5`; 1261 passed — patches `89de81a5…4695`, `9e701ffa…2154` | medium | **PASS** | reproducibility only — not broker evidence, not acceptance; B-02 open |
| T-027 | `tests/unit/test_t012_coverage_gaps.py` | Close the T-012 coverage gaps that were genuinely missing | T-012 (canonical) | each gap either proven covered or tested with a mutation-killing test | **3 tests, 3 mutations**: `bars_held` 0≠2; inclusive `<=` → exclusive → STOP_LOSS instead of TAKE_PROFIT; signal-spread drop → 101.00≠101.06; 65 targeted / 1264 full passed — patch `5bc4308b…910c` | low | **DUPLICATE** (withdrawn 2026-12-10) | `docs/evidence/T012-GAP-TESTS-20261210.patch` (19afad18…) already covers the same four gaps; this row is void — artifact kept but not claimed |
| T-028 | `ARCHITECTURE.md` | Mandatory architecture documentation (§20.13); none existed for the candidate tree | — | all 17 required topics, every claim grounded in a named file or a computed number | `ARCHITECTURE.md`: 52 modules / 10,655 LOC via AST, package edge graph, MT5 boundary, three self-corrections (account_info, urllib, cycle wording) | medium | **PASS** | describes the canonical `5afffc2`-era tree, not the older worktree (L9) |
| T-015 | `approvals/APPROVAL_RECORD.schema.json` + `scripts/validate_approvals.py` | Directive §7 field set had no enforceable schema | owner (tier-2 evidence) | every protected action bound to a signed, expiring, revocable record | **implementation PASS 2026-12-09**: schema + read-only validator + 12 tests; 6/6 records structurally valid, chain intact, **0/6 carry any tier-2 field** — `reports/T015_APPROVAL_SCHEMA_20261209.md` | high | **PASS** (implementation) | record compliance and authorization evidence remain absent (B-05) |
| T-016 | ML evaluation (`feat/ml-v2-…`, PR #5) | Cannot precede an accepted validation foundation | T-006, T-007 | chronological splits, untouched holdout, baselines, no leakage | branch exists, 13 files; no run performed here | high | **NOT_RUN** | T-006 |
| T-017 | `reports/T012_ENGINE_VERIFICATION_20261209.md` | Prove Defects A/B rather than describe them (§9 Phase 3) | T-005 | red proof on unfixed engine + green on candidate, exact counts | 4 failed / 58 passed / 1225 passed; patch `T012-short-tp-test.patch` `64a824e8…9c0d` | low | **PASS** | — |
| T-018 | `reports/RECOVERY_AUDIT_CURRENT.md` | Single current-state pointer (§6) | T-001 | distinct verified-vs-historical split, supersedes nothing silently | file exists, hashes verified in the session log | low | **PASS** | — |
| T-019 | `MISTAKE_REGISTER.md` | Required governance record (§7) | — | append-only, one entry per realised mistake | M-001…M-003 | low | **PASS** | — |
| T-020 | `tests/unit/test_backtest.py` intrabar ambiguity | §9 gap: a bar containing both stop and target must resolve conservatively | T-012 (canonical) | test proves stop-before-target, and fails if the engine order is reversed | **mutation proof**: target-first ordering → `assert 'TAKE_PROFIT' == 'STOP_LOSS'`, exit 1; canonical + test = 58 passed / 1225 passed — patch `cd50b2da…543f` | low | **PASS** | patch not applied to any branch (review artefact only) |

> Correction note (2026-12-09): the earlier framing that the ASK defect was live "on the shared base"
> was measured against the **remote** ref `d80e2a2` only. The local branch of the same name (`021aff5`)
> is 7 commits ahead and already carries the fix as `c603c9e`. See `reports/T012_ENGINE_VERIFICATION_20261209.md` §1
> and `MISTAKE_REGISTER.md` M-001.

## Completion

Denominator = 28 registered tasks.

| Bucket | Count | Tasks |
|---|---|---|
| PASS | 18 | T-001, T-002, T-003, T-004, T-010, T-012, T-014, T-015, T-017, T-018, T-019, T-020, T-022, T-023, T-024, T-025, T-026, T-028 |
| TESTED | 1 | T-005 |
| BLOCKED | 5 | T-006, T-007, T-008, T-009, T-013 |
| NOT_RUN | 2 | T-011, T-016 |
| NOT_STARTED | 0 | — |
| DUPLICATE | 2 | T-021 (→ T-014), T-027 (→ existing gap-test patch) |
| ACCEPTED | 0 | — |

Separate dimensions (never combined):

| Dimension | Value | Denominator |
|---|---|---|
| Engineering implementation | 1 of 1 code-bearing tasks implemented | T-005, T-007, T-008, T-009 → 1/4 = **25 %** |
| Test verification | 1 of 1 executable candidates tested | T-005 → **100 %** |
| Independent inspection | 0 of 1 | **0 %** |
| Acceptance | 0 of 19 | **0 %** |
| Scientific validation | 0 of 1 | **0 %** |
| Operational readiness | UNKNOWN | no measurable denominator until T-006 |

## Single next action

Owner decision on **T-012** (which of the two identical short-side fixes survives). Everything
downstream (T-014 state reconciliation, T-007 backtest, T-005 closure) is gated behind either that
decision or **T-006** (dated broker DST evidence), and neither can be produced by an agent.

## Coverage addendum — 2026-12-10 (T-005 / T-022 evidence)

The four coverage gaps recorded in the R2 inspection report (`docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261209-R2.md`, §8 condition 3) were checked against the T-012 criteria. All four were genuinely uncovered at `5afffc2`; none duplicated an existing test. They are now closed by four tests delivered as a test-only patch, **not applied to any branch** (no branch, commit, merge or PR action was taken):

| Test | Criterion | Result on `5afffc2` | Result on pre-fix `d80e2a2` | Mutation killed |
|---|---|---|---|---|
| `test_short_stop_records_exit_time_and_bars_held_of_exit_bar` | C5 | PASS | PASS (stop path was already correct) | index → entry_index; timestamp +5 min |
| `test_long_stop_triggers_on_bid_low_not_ask_low` | C6 / T-022 | PASS | PASS (long side already correct) | long `low` → `low + spread` |
| `test_short_target_triggers_at_exact_ask_low_boundary` | C3/C4 | PASS | FAIL | `ask_low <= target` → `<` |
| `test_short_stop_uses_trigger_bar_spread_not_signal_bar_spread` | C3 | PASS | FAIL | trigger `spread` → `ZERO` |

Exact results: baseline suite `45 passed in 3.95s`; patched suite `49 passed in 3.08s`; the four new tests `4 passed, 28 deselected in 1.20s`; the same four on the pre-fix engine `2 failed, 2 passed, 28 deselected in 1.49s`. Five targeted mutations in `src/guardian/domain/backtest.py` were each killed by the intended test; the engine file was restored after every mutation and its SHA-256 is unchanged (`31ecc71b…74cecf`).

Artifacts: report `docs/evidence/T012-GAP-TESTS-20261210.md` — `e5551eec…78dabf3`; patch `docs/evidence/T012-GAP-TESTS-20261210.patch` — `19afad18…5b8458` (applies with `git apply -p1` at the guardian root and reproduces the tested file byte-for-byte, `e20c40ec…4a369a`); mirror copies in `ایجنت/xauusd-guardian/reports/` with identical SHA-256.

No task status changed by this addendum: T-005 remains `TESTED`, T-022 remains `PASS`, T-012 remains `PASS (classification)`, and no new task id was created. The next action is the owner's authorization to apply the patch on `fix/atr-short-ask-current-base-20261204` and re-run the suite there; G2 stays `IN_PROGRESS` and G9 stays `BLOCKED` until an independent inspection closes them.
