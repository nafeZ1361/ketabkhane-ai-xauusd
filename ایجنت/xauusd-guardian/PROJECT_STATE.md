# PROJECT_STATE

## R43-01 PR #43 candidate validation completion — 2026-12-25

- PR #43 source candidate SHA: `a6878e62505c3510b3b244aca6ca48294420a7a8`; latest branch HEAD `5911dd58830ab92770a3f4dbd9a72835d02ae004` adds only this project-state evidence update.
- Dedicated Windows research-harness workflow run `51840651542`: PASS on CPython 3.11.8 x64.
- Evidence artifact `research-harness-validation` (ID `17869529965`) inspected: 16-package lock SHA-256 `7f8a5a437cbf36714dd7f770dc862c3922156bc7a0bee1e6e51d56174f239e47`; offline `--require-hashes` installation succeeded; `pip check` reports no broken requirements; research tests 6/6 passed; compileall passed; pip logs contain no Unicode encoding errors.
- PR #43 root CI on Python 3.10, 3.12, and the canonical test job, plus `drift-check`, all PASS on this candidate.
- `pyproject.toml`, core `requirements.lock`, and `requirements-hashed.lock` remain unchanged. The pandas/scikit-learn dependency scope remains limited to the approved isolated research harness under D-066.
- R43-01 is technically addressed and review thread `PRRT_kwDOVK59lc7Isqt5` is RESOLVED after candidate CI and artifact inspection. This does not accept a reference backtest, alter research gates, or grant execution authority.


## R43-01 isolated research dependency remediation update — 2026-12-25

- Owner approval for `pandas` and `scikit-learn` in the isolated research harness is recorded in D-066; scope does not include Guardian runtime, Phase 3 acceptance, backtest validity, or execution.
- The separate remediation branch completed the exact-lock validation on commit `83a475f85dc0653b6255124f6ca176de8abc0cd5`; workflow run `51820294489` succeeded.
- `requirements-research.lock` contains 16 exact-version Windows CPython 3.11.8 x64 packages with SHA-256 hashes. Recorded lock SHA-256: `7f8a5a437cbf36714dd7f770dc862c3922156bc7a0bee1e6e51d56174f239e47`.
- Validation on the remediation branch included clean offline `--require-hashes` installation from downloaded Windows wheels, `pip check`, both research test modules (6 passed), compileall, and evidence upload.
- The PR #43 source head remains `958bd3ed7a09c064b2d54f51b7a2481e532319e7`; this update records the approved remediation package but does not claim it is validated on PR #43 until the dedicated workflow passes on this candidate.
- Guardian runtime `requirements.lock`, `requirements-hashed.lock`, and `pyproject.toml` are not modified by this remediation.
- Research edge feature extraction uses the pandas `DatetimeIndex.day_of_week` accessor to avoid the deprecated alias.
- Review thread R43-01 must remain open until the exact package and workflow are integrated and pass on PR #43. No merge or trading authorization is implied.


Last updated: 2026-12-25 (PR #43 branch reconciliation; D-064/D-065). The phase table below is historical and branch-specific; it is not acceptance of PR #43 or main.

## Current branch and PR #43 reconciliation — 2026-12-25

- Repository: nafeZ1361/ketabkhane-ai-xauusd.
- Main baseline at this review: c667cdb5ed3ad2707a6205bb2c672c93f409c00e.
- PR #43 source branch: codex/guardian-ledger-integrity-20261211.
- Reviewed code-validation SHA: 5cce12770bfc7e04e170e83ff79214e04f9c1e5f. Follow-up commits for this review package are documentation/evidence/log updates only; no application-code change is included after this code-validation SHA.
- PR #43 at the reviewed snapshot: OPEN, unmerged, mergeable_state=BLOCKED; 888 files changed, 54 commits, +129,341 / -74; 0 approving reviews. main was not changed.
- Exact-SHA CI: Guardian Windows CI run 51670937417 PASS (Python 3.11.9, 402 tests and compileall); root CI run 51670937392 PASS (Python 3.10.22 and 3.12.16, 133 tests each, 94.95% coverage); Drift Sentinel run 51670937423 PASS.
- R43-02 is technically remediated and its review thread is resolved. Migration 0004 creates bar_revision_payloads; new revision payloads store spread_points and real_volume as CAPTURED. Existing legacy revision values that were never stored remain explicitly LEGACY_UNKNOWN with NULL values; they are not reconstructed or guessed.
- R43-01 remains OPEN / OWNER DECISION REQUIRED under D-021. No pandas/scikit-learn dependency was added and the research harness was not relocated.
- Scope boundary: PR #43 is not a Guardian-only change set. It includes root research files (src/xauusd_research, root scripts/tests/validation) and root audit/docs. Guardian AGENTS.md says the root research system is a separate project and Guardian changes must not alter it. No root research code was changed in this review. Treat the current PR as BLOCKED for merge until the owner decides whether to split/re-scope it.
- Public disclosure review: local Windows user-profile paths occur in 52 diff hunks across 25 files. Existing historical evidence was not rewritten. Owner review is required before public merge.
- Diff review: all 888 file paths were inventoried and all available diff hunks received automated safety/privacy pattern scans. Targeted manual review covered the Guardian remediation, migration system, MT5 adapter boundaries, and selected historical audit verdicts. The 390 historical docs/audit files were not individually semantically re-reviewed. Therefore full independent acceptance remains INDEPENDENCE_NOT_ESTABLISHED.
- Review threads: 10 RESOLVED, 1 OPEN (R43-01). The separate Codex review completed on SHA 5cce127 and reported no major issues; R43-01 remains the only unresolved finding. This bot review is not the eligible independent-inspector attestation required by AI_WORK_PROTOCOL.md §9.
- Historical phase rows below refer to the branch/ref recorded in D-062 (including work/guardian-dataset-aromarkets-20261204 at d80e2a2), not this PR #43 branch. Do not inherit their PASS/ACCEPTED labels onto this candidate.
- Project-level gates remain unchanged: ACCEPTANCE_GATES.md records 0/10 ACCEPTED; G9 independent inspection remains BLOCKED. REFERENCE_BACKTEST=BLOCKED; EXECUTION_AUTHORITY=NONE; DEMO_EXECUTION_AUTHORITY=NONE; REAL_EXECUTION_AUTHORITY=NONE.

## Adjacent live-data readiness — PR #42

- PR #42 remains OPEN / BLOCKED at 86d7f021acb01b5de13e04f616a0d23b7eedc7d8 and contains only broker-diagnostics-windows.zip.
- Its Python 3.10 and 3.12 CI jobs each report 118 passed / 2 failed. Both failures are the A4 tests requiring data/sample_300k.tsv, which is absent from that PR snapshot. This is a synthetic fixture/CI setup failure, not evidence about live market data.
- No Windows 10 / user Python 3.11.8 diagnostic execution or actual MT5 session was performed. Broker server/timezone/DST, latest tick, symbol availability, and market-data freshness remain NOT_VERIFIED. LIVE_DATA_READINESS=BLOCKED; REFERENCE_BACKTEST=BLOCKED.


## Phase status — verified 2026-12-09 (D-062)

Every row cites a decision ID and states **where that decision actually exists**. The decision is
authoritative, but most of them live on an **unmerged branch**, not in the checked-out tree and not
on `main`. A phase is not "accepted in this checkout" merely because its decision exists.

| Phase | Status | Decision | Present in the checked-out tree? |
|---|---|---|---|
| 0 Reconnaissance | DONE (2026-11-03) | — | yes |
| 0.5 Reconciliation | DONE | `PHASE_0_5_RESOLUTION.md` | yes |
| 1 Foundation | **ACCEPTED** (owner, 2026-12-02) | D-055 | **no** — remote only |
| 2 Market data | **ACCEPTED** (2026-11-05) | A-08 | yes |
| 3 Analysis / strategy | **ACCEPTED** (2026-11-20) | D-022 | yes |
| 4 Risk sizing | **ACCEPTED** (2026-11-21) | D-024 | yes |
| 4b Monte Carlo | IMPLEMENTED, S11 not obtained | D-026 | yes |
| 5 Firewall F1–F8 | **ACCEPTED** (2026-11-26 → 11-29) | D-034, D-037, D-039, D-041, D-042, D-043, D-044, D-045 | **no** — remote only |
| 6 Backtest | **ACCEPTED** (2026-11-29) | D-046 → D-047 | **no** — remote only |
| 7 Monitoring | **ACCEPTED** (2026-11-29) | D-048 → D-049 | **no** — remote only |
| 8 Integration | **ACCEPTED** (2026-12-02) | D-050 → D-051 → D-052 | **no** — remote only |
| 9 Independent audit | audit performed (2026-12-02) | D-053 | **no** — remote only |
| 10 Remediation | **ACCEPTED** (2026-12-02) | D-054 | **no** — remote only |
| 11 DEMO readiness | **engineering readiness ACCEPTED** (2026-12-02); execution remains disabled | D-056 | **no** — remote only |
| 12 Boundary / gate hardening | designed and hardened (2026-12-02) | D-057 | **no** — remote only |
| Research infrastructure | research-only; approves no strategy, cost or execution policy | D-058, D-059, D-060 | **no** — remote only |

**Where those decisions live:** `origin/work/guardian-dataset-aromarkets-20261204` (tip `d80e2a2`)
and its descendants. The local `DECISIONS_LOG.md` ends at **D-026**; the remote log ends at **D-060**.
Merging any of it requires owner approval and has not happened: `origin/main` is still `c667cdb`
(2026-11-22) and red.

**What this means for a fresh agent:** the checked-out tree is a Phase-4-era snapshot with 30 open PRs
layered on top. Do not read this file's older table as current, and do not read "NOT STARTED" as
"not done anywhere".

## Phase status (historical record — superseded 2026-12-09)

| Phase | Status | Note |
|---|---|---|
| 0 Reconnaissance | DONE | 2026-11-03, `READY_WITH_BLOCKERS` |
| 0.5 Reconciliation | DONE | `PHASE_0_5_RESOLUTION.md` (workspace root), 4 blockers mapped |
| 1 Foundation | **PASS** (provisional, awaiting human sign-off) | structure, config, contracts, logging, storage, migrations, tests, identity resolver; three independent audit passes, no must-fix open |
| 2 Market data | **ACCEPTED** | Phase 2 accepted under A-08 (2026-11-05); see `reports/PHASE2-REMEDIATION-REPORT.md` and approval chain A-01→A-08 |
| 3 Analysis/strategy | **ACCEPTED (2026-11-20, D-022)** | S1–S7 PASS. S7 closed by an inspector run executed entirely under the `GuardianInspector` token (standard, non-admin, member of `Users` only; every write-class right explicitly denied on the frozen snapshot — all six access probes DENIED, read/list OK; ACL inheritance check 146 objects / 0 problems): junit **302 / 0 / 0** (46 migration cases, 2 pragma cases), `journal_mode=wal` + `synchronous=2` (FULL, D-020), storage probes all green (`revert_migration` refuses with ledger `[1,2,3]`; W3 `main.`-qualified; TEMP-homonym fail-closed; provenance refusal), snapshot manifest reproduced by the inspector before/after. `INSPECTED_REVISION = 1d489dde + c4bb33565fbec4af549f8d7788c7bdf080f34f1ece5f6c39198075ade823ac83` (120 files). Verdict `PASS` with disclosed residuals (D-022). See `artifacts/phase3-closure-20261120T1255Z.md` and `artifacts/inspector-run-20261120T124202/`. F2/F3 ADVISORY |
| 4 Risk | **ACCEPTED (2026-11-21, D-024)** | `PHASE4_PLAN.md`; `guardian/domain/risk/sizing.py` + 29 tests. S7 closed by an inspector run under the `GuardianInspector` token (write-denied snapshot; six/six probes DENIED; ACL check 247 objects / 0 problems) on commit `15a210a` (snapshot manifest `e939719f…56ca1`, 124 files; worktree == commit): junit **331 / 0 / 0** (46 migration + 2 pragma + 29 risk cases), `wal`+`synchronous=2`, storage probes green, independent black-box contract probe 31/31 (S1–S5 + cap), syntax gate green. Verdict `PASS` with disclosed residuals (R1/R2 in D-024). See `artifacts/phase4-inspection-20261121T1720Z.md` and `artifacts/inspector-run-20261121T164943/` |
| 4b Monte Carlo | **IMPLEMENTED — acceptance pending (D-026)** | `MONTE_CARLO.md`; `domain/risk/montecarlo.py` + `scripts/montecarlo.py` + 30 tests; suite **361**; CLI digest `01bc1045…`; S11 independent PASS **not obtained** |
| 5 Firewall | NOT STARTED | |
| 6 Backtest | NOT STARTED | |
| 7 Monitoring | NOT STARTED | |
| 8 Integration | NOT STARTED | |
| 9 Independent audit | NOT STARTED | |
| 10 Remediation | NOT STARTED | |
| 11 DEMO readiness | NOT STARTED | order submission not authorized |

## D-008 — offline dependency closure (2026-11-22)

| Item | Result |
|---|---|
| Isolation | `.venv` و `C:\GuardianD008\venv-d008`: Python 3.11.8، `include-system-site-packages = false`، `sys.prefix != sys.base_prefix` |
| Closure | ۸ توزیع دقیق (MetaTrader5, numpy, pytest, pluggy, iniconfig, packaging, colorama, Pygments) |
| Wheelhouse | `C:\GuardianD008\wheelhouse` (۸ wheel، read-only) + `WHEELHOUSE.sha256` و `requirements-hashed.lock` در ریشهٔ پروژه |
| Offline proof | نصب با `PIP_NO_INDEX=1` + `PIP_INDEX_URL=http://127.0.0.1:1/simple` از wheelها و `--require-hashes` |
| Verify | `pip check` پاک؛ نسخه‌ها دقیق؛ سوییت **361 passed**؛ `compileall` exit 0 |
| Status | **CLOSED-CANDIDATE** — منتظر بازرسی مستقل؛ PASS اعلام نمی‌شود |

## Approvals held

- A-01 workspace creation — APPROVED (2026-11-04)
- A-02 venv + pinned dependencies — APPROVED (2026-11-04)
- A-03 local git repository — APPROVED (2026-11-04)
- A-06 implement D-003 identity resolver + reporting fixes — APPROVED (2026-11-04, `approvals/A-06.json`)
- A-07 Phase 2 implementation — **SUPERSEDED BY A-08 as evidence**; retained unchanged as history
- A-08 Phase 2 scope confirmation and acceptance — **GRANTED** (2026-11-05, `approvals/A-08.json`, `record_sha256=d7126270…`)

## Open approvals

- (none for Phase 2 — A-08 granted; A-04/A-05 below remain closed)- A-04 balance/equity access — NOT REQUESTED (synthetic fixtures only)
- A-05 DEMO-level order checks / DEMO execution — NOT REQUESTED
- D-003 symbol policy amendment `spot_metal_usd_v2` — **PENDING**

## Blockers

| ID | State |
|---|---|
| B1 isolated venv | RESOLVED (A-02) |
| B2 gold symbol resolution | **RESOLVED** — policy `xauusd_identity_v3` returns `VERIFIED` on `XAUUSD.` (preflight 2026-11-04 17:24Z) |
| B3 terminal path / APPDATA | RESOLVED (explicit `path=`, verified path match, works with APPDATA absent) |
| B4 FOK + stop distance | PARTIAL (filling_mode=1 FOK, stops_level=10 confirmed live; `order_check` needs A-05) |

## Phase 1 evidence (2026-11-04)

| Item | Result |
|---|---|
| Tests | `93 passed`, exit 0 — `evidence/pytest-20261104T192237Z.txt` |
| Preflight | `verdict: PASS`, exit 0 — `evidence/preflight-20261104T192250Z.json` (9 checks, `checks_sha256` recomputed and matched) |
| Symbol | `VERIFIED XAUUSD.` — exact identity corroborated by six metadata fields |
| Spread sample | `[16, 16, 16]` points — varies 10 → 20 → 19 → 18 → 19 → 16 within one day: U5 confirmed |
| Interpreter | `.venv` → 3.11.8, `MT5 5.0.6231`, `pytest 9.2.0` |

### Earlier gate run (v1, superseded)

`verdict: BLOCKED`, exit 2 — the strict policy correctly refused to choose between four symbols tied at score 6. Kept as `evidence/preflight-20261104T163752Z.json`: it is the proof that the gate blocks rather than guesses.

### Defects found during Phase 1 and corrected

1. `preflight.py` imported `MetaTrader5` directly — caught by the AST boundary test.
2. Boundary test used a substring check and a `Path`/`str` comparison bug — replaced with a precise AST check.
3. Adapter compared `terminal_info().path` against the exe path, but MT5 reports the **install directory** → false mismatch. Caught by preflight.
4. `test_live_expected_mode_is_rejected` asserted a regex the message never contains.
5. Audit finding 1 — ranked tuples rendered name/score swapped (D-009).
6. Audit F1 — `RESOLVED` alias made every legacy scoring policy permissive (regression, fixed in D-010).
7. Audit F2 — alias list accepted bare `XAUUSD`; now pinned + `required_symbol_name` enforced.
8. Audit F3/F4 — account refusal now BLOCKED/2; policy registry single-sourced, `ValueError` no longer masked.
9. Post-audit — `expected_company` was parsed but never enforced; now checked in the account gate. `reject_on_mismatch` is now required to be `true` (fail-closed is not configurable) instead of being silently ignored.

### F7/F8 final review — CLOSED (2026-11-04)

Independent reviewer pass: `reports/AUDIT-PHASE1-F7F8.md`. Seven checks, **all PASS**, **no must-fix**.

| # | Check | Evidence |
|---|---|---|
| 1 | Changed code inspected line by line | `build_resolver_service` maps all 9 profile fields; single production construction site |
| 2 | F7 closed | blank `""` / `"   "` → `ConfigError`; wrong company → `CONNECTION_FAILED`, `account_gate_failed=True`; correct company passes |
| 3 | F8 closed | targeted tests pass; in-memory mutation of the wiring makes the test fail (`assert False is True`) |
| 4 | Full suite | `93 passed in 1.46s`, exit 0 (boundaries 5, config 23, logging 6, reporting 4, storage 6, identity 15, investigation 10, service 15, symbols 9) |
| 5 | Safety boundary unchanged | no order APIs in `src/` + `scripts/`; `MetaTrader5` confined to adapters; strict=AMBIGUOUS/ok=False, amended=RESOLVED/ok=False, identity=VERIFIED |
| 6 | Tree + evidence integrity | mtime delta equals the declared file set; `checks_sha256` `8bcc116f…` recomputed = stored |
| 7 | Acceptance | no blocker |

**Accepted residuals (recorded, not fixed — the audited tree is frozen):**
- **W1** `scripts/preflight.py` itself has no automated test; deleting its `build_resolver_service` call would keep the suite green. Runtime is correct today.
- **W2** `expected_company: str | None = None` means a future second construction site could skip the gate by omission. Unreachable from config today (loader rejects blanks).
- **W3** the two new tests are config→service wiring tests, not end-to-end gate tests. Wording corrected in this file and `CHANGELOG.md` after the audit.
- Evidence manifests still write `schema_version: 1` while `contracts.SCHEMA_VERSION` is 2 (format versioning lag, no safety impact).

## Phase 2 evidence (2026-11-04/05)

| Item | Result |
|---|---|
| Tests | `161 passed`, exit 0 — `evidence/pytest-20261104T220820Z.txt` |
| Live run | M1 3000 bars **0 gaps**, M5 3000 bars **0 gaps**, H1 3000 bars 4 gaps × 4 h — `evidence/collect-20261104T220820Z.txt` |
| Clock | broker = server time, UTC+2/+3 (EU DST); M1 stops ~21:55Z, resumes 23:00Z — model confirmed |
| Storage | 6000 bars ≈ 4.5 MB; 2 GB tick quota untouched |

### Defects found during Phase 2

1. Bar times treated as UTC — a fake 61-bar gap at the daily halt was the symptom. Fixed with a modelled broker clock.
2. A single measured offset mis-shifted pre-DST history (extra hour before 2026-10-25). Fixed by the EU DST model.
3. **Audit F1** — tick windows were passed to MT5 in UTC while the terminal expects server time (2 h shift, wrong ticks). Fixed + regression test.
4. **Audit F2** — gap runs merged across market closures, so a Friday→Sunday hole reported as a gap. Fixed: run flushes at every closure.

### Open items

- **F1 verification blocker (2026-11-04 22:28Z).** The tick-window clock fix and the server-relative freshness check are implemented and unit-tested, but the live re-verification ran during the daily halt (22:00–23:00Z), so no fresh ticks existed to measure the server clock. Every run therefore reports `DEGRADED: clock_unverified:no_fresh_ticks`. This is correct behaviour, not a failure — but it means F1 cannot be claimed verified today. Re-run the smoke between 23:00Z and 21:00Z the next day.
- Clock verification is inherently unavailable during the daily halt: timestamps still use the deterministic model, the run is flagged.
- **`PHASE2-CLOCK-RECHECK-1` attempt 1 (2026-11-21T17:10Z): BLOCKED — market closed (Saturday).** The smoke ran, the DEMO terminal connected, and it returned 5 historical M1 bars with 0 gaps; with no fresh ticks the run correctly reported `DEGRADED: clock_unverified:no_fresh_ticks` — no PASS claimed or simulated. Evidence: `evidence/phase2-clock-recheck-20261121T171004Z.txt` (`2b298b75…cb21` + sidecar). Re-run in a live session between the Sunday open (23:00Z) and the next 21:00Z halt; the ticket stays OPEN.
- H1 shows 4 × 4-bar holes in ~3000 bars — holiday/session artifacts, flagged rather than hidden.

## Known unknowns

U1 skill import UI flow · U2 custom MCP registration · U3 permission mode · U4 balance/equity (not authorized) · U5 spread/stop behaviour (spread observed 18 → 10 points across two days) · U6 swap/free-margin rules.

## Environment baseline

Windows 10 Pro 19045 x64 · i5-3337U · 8 GB RAM (~1.2 GB free) · C: 19.2 GB free, D: 123.9 GB free
Python 3.11.8 x64 (approved) · MT5 `C:\Program Files\Aron Markets MT5\terminal64.exe` build 6230 · DEMO / `AronMarkets-Demo` / USD / 1:400 · symbol `XAUUSD.`

## Phase 2 remediation (2026-11-05)

| Finding | State |
|---|---|
| A1 tick age | **PASS** — signed age, `|age| ≤ 5`, invalid stamps rejected; live `age = −2 s` accepted 5/5 |
| A3 / A4 tests | **PASS** — names match assertions; stamps computed per call |
| A6 offset setter | **PASS** — removed; the DST model is the only conversion authority (D-013) |
| A7 governance | **BLOCKED** — `approvals/A-07.json` is unverifiable; no record written |
| Historical ticks | **PASS (quarantined)** — replay `3087c765…` equals the original digest `799bc8c7…`; 7 840 rows unchanged, run `e01f4fe7…` quarantined pending human review |
| A2 window conversion | **PASS** — fixed after a live probe; request = `utc + offset`, first tick 0 s from the window start |

Suite `198 passed`, exit 0. Full record: `reports/PHASE2-REMEDIATION-REPORT.md`.

## Phase 3 / S7 evidence (2026-11-15)

| Item | Result |
|---|---|
| HEAD inspected | `e56b3a6` — tree `8ad3949e…`, worktree clean, **279 passed**, `compileall` exit 0 |
| Round-4 verdict | round-3 must-fix M1/M2/M3 **closed by execution**; two new defects found (N1 evidence manifest, N2 identifier parsing) |
| Fixes | `db.py` `_bare_identifier` + `_SCHEMA_PREFIX`; 3 regression tests; `MANIFEST.sha256` regenerated (11/11 verify) |
| Post-fix suite | **282 passed**, exit 0; `compileall` exit 0 |
| Adversarial probes | **15/15**, exit 0 — legacy DB, `TEMP`, `ATTACH`, hostile down-script, drift, quoted/bracketed/backticked identifiers |
| Evidence | `evidence/phase3-S7-20261115T171715Z.txt`, `evidence/phase3-S7R5-20261115T174829Z.txt`, `evidence/phase3-S7R7-20261115T184319Z.txt` (each with `.sha256`) |
| Reports | `HANDOFF/artifacts/REPORT-S7-ROUND4.md`, `REPORT-S7-ROUND5.md` (independent, BLOCK), `REPORT-S7-ROUND5-REMEDIATION.md` |
| S7 status | S7 **PASS** (independent round 8). Phase 3 remains **OPEN** pending an independent inspection of the option-3 change (destructive reverse removed) |
| Commit | none — changes are uncommitted, no push performed |

## Verification pass (2026-11-19)

| Item | Result |
|---|---|
| HEAD | `1d489dde` (this workspace; the project has no separate git history) |
| Suite | `300 passed`, exit 0 — `evidence/gate-verify-20261119T194038Z.txt` |
| compileall | exit 0 — same evidence file |
| Collection defect | fixed: two research modules (`test_stageB_leakage.py`, `test_research_features.py`) aborted collection at HEAD; scoped out via `tests/conftest.py` `collect_ignore`, both files untouched (D-019) |
| Option-3 inspection | `REPORT-OPT3-INSPECTION.md` → **PASS**, 0 must-fix; W1/W2/W3 non-blocking |
| W1 | resolved: `REPORT-F1-OPTION3.md` exists (4,395 bytes) |
| W2 | fixed 2026-11-19 in five places (D-019); no behaviour change |
| W3 | **fixed 2026-11-19**: emitted SQL now uses `DELETE FROM main.<table>`; evidence `evidence/phase3-w3-20261119T203654Z.txt` (advisory, not gated) |
| Unsupported claim | the handoff header cites `REPORT-CONFIRMATION-2.md`; no such file exists in this tree |
| Owner decision pending | relocate the two research test modules out of this project |

## Remediation pass (2026-11-20)

| Item | Result |
|---|---|
| Baseline HEAD | `1d489dde` — the project has no separate git history; acceptance pins the worktree snapshot, not HEAD |
| F-1 durability | **REVERTED** — `PRAGMA synchronous = NORMAL` removed from `connect()`; connections use SQLite's default FULL (2). Decision D-020. Tests: `test_wal_and_default_synchronous`, `test_synchronous_contract_holds_for_every_new_connection` |
| Record conflict | `HANDOFF/artifacts/PHASE3-FINAL-HANDOFF.md` closure claim **withdrawn**; the cited `REPORT-CONFIRMATION-2.md` is not in this repository (only outside it, `C:\\GS7\\review-final\\`), so it is not claimed as evidence |
| BOM claim | **corrected, not restored** — `tests/unit/test_migration_reversal.py` starts `22 22 22` (no BOM); the HEAD blob starts `EF BB BF`; D-019 corrected by D-020 |
| Research modules | **NOT_RUN / out_of_scope** — `PHASE3_PLAN.md` §1 excludes ML frameworks and §8 excludes profitability work; both files test `scripts/research_edge.py` (pandas+numpy+sklearn) and are not Phase 3 deliverables (D-021). `collect_ignore` is collection scope, not PASS. Execution would need an owner-approved external venv or the D-019 relocation |
| Suite | `302 passed`, exit 0 (after the F-1 revert and its two tests) |
| Phase 3 status | **NOT closed** — a fresh independent inspection of the current snapshot is still required |
| BOM correction | `evidence/phase3-bom-correction-20261119T212414Z.txt` (`99762d78…5388`) supersedes the false “BOM restored” claims; originals untouched |
| Inspection package | `artifacts/phase3-inspection-package.md` (workspace root, outside this snapshot) — prepared, not executed |

## Phase 2 clock recheck — PHASE2-CLOCK-RECHECK-1 (2026-11-20)

| Item | Result |
|---|---|
| Run | 2026-11-20T13:36:32Z–13:36:34Z, market open, read-only adapter |
| Model offset | `7200 s` (UTC+2, post-DST) |
| Measured offset | `7200 s`, MAD `0` over `10` samples |
| Verdict | **PASS** — fresh ticks existed and the measured broker offset equals the model; `clock_unverified:no_fresh_ticks` did not recur |
| Safety | No balance/equity/margin/profit read; no order API; adapter detached |
| Evidence | `evidence/phase2-clock-recheck-20261120T133632Z.txt` (`920cfef6…2588`) |

## Phase 4 — risk sizing (2026-11-21)

| Item | Result |
|---|---|
| Authorisation | owner mission "FINISH & PUBLISH"; scope frozen in D-023 **before** code |
| Module | `src/guardian/domain/risk/sizing.py` — `RiskError`, `RiskSpec`, `position_size` |
| Tests | `tests/unit/test_risk_sizing.py` — 29 cases (risk-bound grid, step/cap, monotonicity, fail-closed matrix, AST safety scan) |
| Suite | **331 passed**, exit 0; `compileall` exit 0 |
| Safety | no MT5/account/order surface; migrations `0001`–`0003` untouched; DEMO-only unchanged |
| Acceptance | **OPEN** — S7 independent PASS not obtained; Phase 4 is implemented, not accepted |

## Phase 3 closure (2026-11-20, D-022)

| Item | Result |
|---|---|
| Verdict | **`PASS` — Phase 3 ACCEPTED** |
| Inspector | `GuardianInspector` token: standard account, `Users` only, not in `Administrators`; write-class rights explicitly denied on the snapshot (six/six probes DENIED, read/list OK); §6.2 inheritance check: 146 objects, 0 problems |
| INSPECTED_REVISION | `1d489dde + c4bb33565fbec4af549f8d7788c7bdf080f34f1ece5f6c39198075ade823ac83` (120 files; manifest reproduced by the inspector before/after and independently on the live tree) |
| Suite | junit `302 / 0 / 0`, exit 0 |
| Migration tests | 46 cases (same junit run) |
| Durability | `journal_mode=wal`, `synchronous=2` (FULL; D-020) |
| Storage probes | all green: `revert_migration` refuses; W3 `main.` qualification; TEMP-homonym fail-closed; provenance refusal |
| Machine-readable | `RESULT_JSON …"all_green":true` — `artifacts/inspector-run-20261120T124202/inspector-evidence-v2-20261120T124202.txt` (`031e2a06…7a76`) |
| Doc fixes | 4/4 under owner authorization — `evidence/phase3-docfix-20261120T1045Z.txt` (`2eb2a3a0…9093` + sidecar) |
| D-019 | **DEFERRED (formal, owner decision)** — research modules stay `out_of_scope` / `NOT_RUN`; not Phase 3 acceptance criteria |
| Phase 2 clock | split out as ticket `PHASE2-CLOCK-RECHECK-1` (re-run smoke between 23:00Z–21:00Z) — not a Phase 3 condition |
| Disclosure | harness-provenance residual recorded in D-022: harness pinned by hashes, W3 shield mutation-proven (breaking the line fails suite test + probe), raw logs archived with hashes |
| Git | no commit/push; acceptance pinned by the manifest hash above, not by a commit id |

## Phase 4 closure (2026-11-21, D-024)

| Item | Result |
|---|---|
| Verdict | **`PASS` — Phase 4 ACCEPTED** |
| Inspector | `GuardianInspector` token: standard, `Users` only, not in `Administrators`; six/six write-class probes DENIED on the snapshot; §6.2: 247 objects, 0 problems |
| Commit | `15a210a05c16744b9f114b13a86a76871b77b27c` (HEAD; parent `87084eb`) |
| Snapshot | `git archive` of the commit → manifest `e939719fb6c3aed5fa98291cc844d9f50948116eb082702d92e0e8c0d8956ca1` (124 files); inspector reproduced before/after; `git diff` vs commit empty |
| Suite | junit `331 / 0 / 0`, exit 0 (46 migration + 2 pragma + 29 risk cases) |
| Contract probes | independent black-box probe from `PHASE4_PLAN.md` §2 / D-023: 31/31 PASS (S1–S5 incl. cap clamp; full fail-closed matrix) |
| Durability | `journal_mode=wal`, `synchronous=2` (FULL; D-020) |
| Pinned hashes | `sizing.py fdebd07c…ea1f3`; `test_risk_sizing.py 0f335f5a…0153e53`; `db.py 177c3330…5c20` (untouched) |
| Machine-readable | `RESULT_JSON …"all_green":true` — `artifacts/inspector-run-20261121T164943/inspector-evidence-v3-20261121T164943.txt` (`855f2cb2…5041`) |
| Report | `artifacts/phase4-inspection-20261121T1720Z.md` (delivered) |
| D-019 | remains **DEFERRED** (untouched by this decision) |
| R1/R2 | disclosed: harness provenance + two first-run scan false positives corrected and re-run; both evidence sets preserved |
| Git | no commit/push by the inspector; HEAD is the accepted commit; registration docs are uncommitted worktree changes |

---

## T-012 canonical reference — 2026-12-09 (D-061)

> The phase table above is **known-stale** (tracked as T-014): it reports Phase 5–11 as NOT STARTED
> while 30 open PRs and 73 remote heads carry that work. Read this section as the current T-012 state.

| Item | Value |
|---|---|
| Canonical reference | `5afffc2` — `fix/atr-short-ask-current-base-20261204`, PR #33 |
| Superseded | `d8cda47` — `fix/backtest-short-exit-spread-20261204`, PR #30 (provenance preserved, not closed) |
| Engine code | byte-identical in both candidates (`git diff --stat` empty) |
| Only difference | one test: `test_short_stop_gap_uses_ask_open_and_adverse_slippage` |
| Defects addressed | short SL/TP evaluated on BID instead of ASK; exit recorded at `entry_index` |
| Engine state | **TESTED** — 57 passed (backtest trio) / 1224 passed (unit) on Python 3.11.8, pytest 9.2.0 |
| Inspection | **NOT_RUN** — no eligible independent inspector |
| Accepted / merged | **no** / **no** |
| Owner decision | recorded `2026-12-09T17:30:57Z` · chat provenance, not a signed approval |

Additional refinement from this session: a second discriminating test
(`test_short_intrabar_ambiguity_resolves_to_stop_before_target`) was written and proven by mutation —
reordering the engine's target/stop checks makes it fail (`assert 'TAKE_PROFIT' == 'STOP_LOSS'`).
Patch: `reports/patches/T012-intrabar-ambiguity-test.patch`
(`sha256 cd50b2daa9db404de0d0e80477cca8d02a52984d27f38e0fbab860441f23543f`). It is **not** applied to any
branch; it exists as a reviewable patch only.

## PR #43 remediation candidate — 2026-12-25

Candidate changes are being prepared against the exact PR #43 source branch, not `main`. The
workstream addresses the reproduced A4 fixture failure, Drift Sentinel test-count parsing, Guardian
CI workflow path filtering, and code findings R43-03..R43-11. R43-01 remains blocked by D-021 /
AGENTS.md owner-approval requirements. R43-02 is only partially addressed because the immutable
applied `bar_revisions` schema does not persist spread/real-volume values; do not resolve that thread
until an additive audit-schema design and migration/reversal tests are complete.

The remediation code passed exact-SHA GitHub Actions: root Python 3.10 and 3.12, Guardian Windows CI,
and Drift Sentinel. Nine review threads (R43-03..R43-11) were resolved with evidence replies. R43-01
remains blocked by D-021 owner approval; R43-02 remains partial because historical revision rows do
not retain spread/real-volume payload columns. PR #43 remains OPEN / REVIEW_REQUIRED / BLOCKED;
independent acceptance and a required human approval are still missing. Reference backtest remains
BLOCKED and execution authority remains NONE.


## PR #43 current metadata recheck — 2026-12-25

- Latest PR head after evidence-only commit: `c9a532851a813990a3549bb41da1bce070a66dd4`; code-validation SHA: `e478052b01439a7576006a78c1742e497ca9f70c` on `codex/guardian-ledger-integrity-20261211`; base `main` at `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`.
- GitHub PR metadata: OPEN, not merged, 893 changed files, 61 commits. All five current individual PR checks are successful: Guardian CI run 51673175517; root test/evidence run 51673175433 (Python 3.10 and 3.12); Drift Sentinel run 51673175408.
- Review threads: 10 resolved; R43-01 remains the only open, non-outdated thread. D-021/AGENTS.md still require an explicit owner decision on the research harness boundary. No pandas/scikit-learn dependency was added; no relocation was performed; research tests remain NOT_RUN/out_of_scope.
- Green CI is not merge acceptance. Mixed Guardian/root-research scope, local-path disclosure, historical-doc semantic review, eligible independent inspection, and required human approval remain open. main unchanged; PR not merged; REFERENCE_BACKTEST=BLOCKED; all execution authorities NONE.
