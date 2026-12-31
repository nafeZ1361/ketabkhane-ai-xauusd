# PROJECT_STATE

Last updated: 2026-12-31 (PR #48 exact HEAD `461750fc02676a17cf24ae36f31adf20746d2621`: Windows/Python 3.11.8 Guardian CI 1,277/0/0/0 on runs `53003459170` and `53003465225`; root matrix Python 3.10/3.12 120/120 each on `53003465365`. PR #41 Inspector hardening commits `107e320` and `d0ff352`; root CI `53006805746` both jobs SUCCESS. New F5 pre-truncate regression fails against exact candidate as expected; F5 and D1 remain BLOCKED. D-075 exact-head CI and independent review, broker timezone/data provenance, signed Inspector attestation, A-04 and numeric risk policy remain blocked; `EXECUTION_AUTHORITY = NONE`.)


## Current candidate delivery snapshot — 2026-12-31 (PR #48)

**Authority:** this section records the current candidate evidence and supersedes older summary statements below where they conflict. Historical phase acceptances remain historical and do not automatically accept a later candidate.

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Guardian path: `ایجنت/xauusd-guardian/`
- Candidate PR: [#48](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/48), OPEN, NOT MERGED; base `main` = `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`.
- Candidate branch: `arena/0facbec5-ketabkhane-ai-xauusd`
- Source snapshot tested below: `fca4e44074dcbcb149e7b91499eb14a96655a007`
- Tree SHA at that source snapshot: `953480f3a286956096227c8321f8a17036412e3c`

### Exact-head verification

- Windows Guardian CI push run **53002235802**, job **164111035980**, exact source SHA above: **1,277 tests; 0 failed; 0 errors; 0 skipped; compileall PASS**. CPython **3.11.8 x64**, Windows runner.
- Windows Guardian CI pull-request run **53002246083**, job **164111070075**, exact source SHA above: **1,277 tests; 0 failed; 0 errors; 0 skipped; compileall PASS**. CPython **3.11.8 x64**, Windows runner.
- PR-linked Python matrix run **53002246006**: Python 3.10 job **164111069605** and Python 3.12 job **164111070176** each reported **120 passed, 0 failures, 0 errors**, quality gate PASS. These are additional compatibility checks, not a replacement for the required Python 3.11.8 target.
- CI proves the tested code snapshot and checks only. It does not prove independent inspection, phase acceptance, scientific validity, profitability, broker-data correctness, or trading authorization.

### New exact-head verification and F5 adversarial regression — 2026-12-31

- Current PR #48 HEAD: `461750fc02676a17cf24ae36f31adf20746d2621`; exact-head Windows Guardian CI push run `53003459170`, job `164115170288`, and PR run `53003465225`, job `164115190220`: CPython 3.11.8 x64, **1,277 passed, 0 failed, 0 errors, 0 skipped**, compileall PASS. Root matrix run `53003465365`: Python 3.10 job `164115191027` and Python 3.12 job `164115191496`, each **120 passed**, quality gate PASS.
- PR #41 root Inspector files were changed only after explicit owner approval. Commits: `107e32005738885c86e518ae41e09b63cbe1882c` and `d0ff352690f933df07fa78b85c5b81427cc7c9ca`. PR #41 CI run `53006805746`: Python 3.10 and 3.12 checks SUCCESS; numeric summaries not independently retrieved. Copilot review was requested; no review verdict is claimed.
- The new pre-truncate test was run locally against exact `kill_switch.py` bytes from PR #48 HEAD. Nine behavioral cases PASS; `existing_clear_marker_invalidation_failure_fresh_store` FAILS by design, reproducing the F5 defect: after marker invalidation fails before truncation and canonical ACTIVE fallback also fails, a fresh store trusts the unchanged valid CLEAR marker.
- Harness checks: Python syntax PASS; workflow YAML parse PASS; evidence-bundle positive fixture PASS; tampered candidate-source digest correctly rejected. These local checks do not substitute for execution of the custom GitHub workflow.
- PR #41 remains Draft/open/unmerged. Its custom Inspector workflow is dispatchable only from protected `main`; no merge to `main` was authorized or performed, so no exact-candidate Inspector run or signed attestation exists. The workflow's restricted-user design is not yet proven to provide network isolation or enforceable resource limits.
- Detailed evidence: `reports/PR41_INSPECTOR_REMEDIATION_2026-12-31.md` (SHA-256 `e0dc69ba36d506c01fb1b7eb0327e7d401178daeecb82a313216e55f0819690a`).

### New exact-head verification and F5 adversarial regression — 2026-12-31

- Current PR #48 HEAD: `461750fc02676a17cf24ae36f31adf20746d2621`; exact-head Windows Guardian CI push run `53003459170`, job `164115170288`, and PR run `53003465225`, job `164115190220`: CPython 3.11.8 x64, **1,277 passed, 0 failed, 0 errors, 0 skipped**, compileall PASS. Root matrix run `53003465365`: Python 3.10 job `164115191027` and Python 3.12 job `164115191496`, each **120 passed**, quality gate PASS.
- PR #41 root Inspector files were changed only after explicit owner approval. Commits: `107e32005738885c86e518ae41e09b63cbe1882c` and `d0ff352690f933df07fa78b85c5b81427cc7c9ca`. PR #41 CI run `53006805746`: Python 3.10 and 3.12 checks SUCCESS; numeric summaries not independently retrieved. Copilot review was requested; no review verdict is claimed.
- The new pre-truncate test was run locally against exact `kill_switch.py` bytes from PR #48 HEAD. Nine behavioral cases PASS; `existing_clear_marker_invalidation_failure_fresh_store` FAILS by design, reproducing the F5 defect: after marker invalidation fails before truncation and canonical ACTIVE fallback also fails, a fresh store trusts the unchanged valid CLEAR marker.
- Harness checks: Python syntax PASS; workflow YAML parse PASS; evidence-bundle positive fixture PASS; tampered candidate-source digest correctly rejected. These local checks do not substitute for execution of the custom GitHub workflow.
- PR #41 remains Draft/open/unmerged. Its custom Inspector workflow is dispatchable only from protected `main`; no merge to `main` was authorized or performed, so no exact-candidate Inspector run or signed attestation exists. The workflow's restricted-user design is not yet proven to provide network isolation or enforceable resource limits.
- Detailed evidence: `reports/PR41_INSPECTOR_REMEDIATION_2026-12-31.md` (SHA-256 `e0dc69ba36d506c01fb1b7eb0327e7d401178daeecb82a313216e55f0819690a`).

### Current acceptance disposition

- **D1: BLOCKED. This candidate is not engineering-complete.**
- **F5 current-candidate override:** historical Phase 5/F5 acceptance recorded below applies only to its frozen historical target. The current candidate has a reproduced uncovered failure-before-truncate scenario: a valid matching CLEAR marker and canonical record remain unchanged when marker invalidation and canonical ACTIVE fallback both fail; the current process latches ACTIVE, but a fresh store reads CLEAR. Finding and scratch reproduction: `reports/F5_TOTAL_STORAGE_FAILURE_FOLLOWUP_2026-12-31.md`; report SHA-256 `9cce9dfed65914d27a7cd6852fd14f22c33d1e68ea841167060824304ebc9d30`. F5 is **FAIL / D1 BLOCKER for this candidate** until an independently enforced startup/authorization boundary or genuinely independent durable failure domain is designed, implemented and adversarially verified. A second file in the same failed storage domain is insufficient.
- **Trusted Inspector:** `scripts/phase12_gate.py::inspector_pass()` remains intentionally fail-closed. PR #41 now has restricted-identity probe execution, exact-source digest binding, cleanup-gated artifact publication, and the new pre-truncate regression. However, the custom workflow has not run from protected `main`, no signed exact-candidate attestation exists, the local gate does not consume signed provenance, and network/resource isolation is not yet established. No Trusted Inspector PASS is claimed. Keep `INSPECTOR_PASS_MISSING` blocked.
- **Broker time/data:** timezone/DST and historical-data provenance gaps remain unresolved; do not use affected data for reference-backtest claims until independently evidenced.
- **Owner-controlled gates:** A-04 account financial-data access is NOT GRANTED; numeric hybrid risk policy is NOT APPROVED; DEMO execution is NOT AUTHORIZED; LIVE remains FORBIDDEN.
- **Safety:** `EXECUTION_AUTHORITY = NONE`. No MT5 connection, broker login, account financial read, order construction/submission, DEMO or LIVE execution was performed for this snapshot.
- PR #48 remains OPEN and NOT MERGED. No change to `main` was made.

**Closure order:** (1) establish an independent F5 startup/consumer fail-stop mechanism and test storage failure before truncate, total fallback failure, crash/restart and concurrent readers; (2) implement Trusted Inspector isolation and signed-provenance verification without executing candidate code in the trusted controller; (3) rerun exact-head tests and independent inspection on the final frozen candidate; (4) close broker time/data provenance and docs consistency. A-04, numeric risk approval and DEMO authorization are separate owner-controlled gates and must not be inferred from D1 engineering work.

---

## Phase status

| Phase | Status | Note |
|---|---|---|
| 0 Reconnaissance | DONE | 2026-11-03, `READY_WITH_BLOCKERS` |
| 0.5 Reconciliation | DONE | `PHASE_0_5_RESOLUTION.md` (workspace root), 4 blockers mapped |
| 1 Foundation | **ACCEPTED — D-055 (2026-12-02)** | Owner accepted the independent F7/F8 final audit: 7/7 checks PASS, 93 tests, no MUST-FIX. W1-W3 remain explicitly accepted residual risks; no implementation changes made. |
| 2 Market data | **HISTORICAL ACCEPTANCE (A-08); CURRENT DST EDGE CASE BLOCKED (D-075)** | Historical acceptance remains tied to its original evidence. D-075 demonstrates that single server-wall timestamps in the repeated EU fall-back hour are ambiguous and spring-forward gap times are nonexistent; conversion now fails closed pending a sequence-aware resolver and renewed broker/data provenance validation. |
| 3 Analysis/strategy | **ACCEPTED (2026-11-20, D-022)** | S1–S7 PASS. S7 closed by an inspector run executed entirely under the `GuardianInspector` token (standard, non-admin, member of `Users` only; every write-class right explicitly denied on the frozen snapshot — all six access probes DENIED, read/list OK; ACL inheritance check 146 objects / 0 problems): junit **302 / 0 / 0** (46 migration cases, 2 pragma cases), `journal_mode=wal` + `synchronous=2` (FULL, D-020), storage probes all green (`revert_migration` refuses with ledger `[1,2,3]`; W3 `main.`-qualified; TEMP-homonym fail-closed; provenance refusal), snapshot manifest reproduced by the inspector before/after. `INSPECTED_REVISION = 1d489dde + c4bb33565fbec4af549f8d7788c7bdf080f34f1ece5f6c39198075ade823ac83` (120 files). Verdict `PASS` with disclosed residuals (D-022). See `artifacts/phase3-closure-20261120T1255Z.md` and `artifacts/inspector-run-20261120T124202/`. F2/F3 ADVISORY |
| 4 Risk | **ACCEPTED (2026-11-21, D-024)** | `PHASE4_PLAN.md`; `guardian/domain/risk/sizing.py` + 29 tests. S7 closed by an inspector run under the `GuardianInspector` token (write-denied snapshot; six/six probes DENIED; ACL check 247 objects / 0 problems) on commit `15a210a` (snapshot manifest `e939719f…56ca1`, 124 files; worktree == commit): junit **331 / 0 / 0** (46 migration + 2 pragma + 29 risk cases), `wal`+`synchronous=2`, storage probes green, independent black-box contract probe 31/31 (S1–S5 + cap), syntax gate green. Verdict `PASS` with disclosed residuals (R1/R2 in D-024). See `artifacts/phase4-inspection-20261121T1720Z.md` and `artifacts/inspector-run-20261121T164943/` |
| 4b Monte Carlo | **ACCEPTED (2026-11-21, D-027; D-026 S11 PASS)** | `MONTE_CARLO.md`; `domain/risk/montecarlo.py` + `scripts/montecarlo.py` + 30 tests; suite **361/0/0**; independent S11 PASS on commit `701a4dd`; snapshot SHA-256 `0eadf45e…`; Inspector evidence SHA-256 `7735b6a5…`; registration: `DECISIONS_LOG.md` D-027. |
| 5 Firewall | **F1 ACCEPTED — 10/10; F2 ACCEPTED — 12/12; F3 ACCEPTED — 12/12; F4 ACCEPTED — 15/15; F5 ACCEPTED — 15/15; F6 ACCEPTED — 15/15; F7 ACCEPTED — 13/13; F8 ACCEPTED — 8/8; Phase 5: 100/100** | D-034 / D-035 / D-036 / D-037 / D-039 / D-041 / D-042 / D-043 / D-044 / D-045. F5 exact target `de122c6da462b8b92cc29b768d8d99a297ac188d`; independent workflow `46278025391`, focused 13, full 527, compileall 0, static 0, mutation detected, harness `e5c9f39ddf3fd5b3dc736c997987bbd0c79f3033`, artifact `15316978067`. F6 exact target `7d90cfdf31e15677d922918a2c5d3a34b2af945f`; workflow `46279035100`, focused 9, full 544, compileall 0, static 0, mutation detected, harness `83d12a57eb4b7a637a6395b8eb53d1fdfa00f1f8`, artifact `15317119070`. F7 exact target `8288e95813d4812907f630df3e813de39901745b`; workflow `46280017465`, focused redaction 11 + audit 9, full 549, compileall 0, static 0, both mutations detected, harness `c0a2a6ca71fa7e9463ced183e44443e31bf36c1e`, artifact `15317543341`. F8 exact target `f098952ed0de97127d2ab7d502599049033f03ae`; workflow `46282000073` SUCCESS (Freeze `141406094904`, Inspector `141406183161`), focused 183, full 549, compileall 0, adversarial 0, static 0, policy and audit mutants detected, harness `b6028bc8ea12b388fb7d305cee2b6bcd53f9ad01`, evidence artifact `15318457893` SHA-256 `43d75990b17d17b9933d9f112a3f2f3d56ad7c302ad1791295a9db86116f878c`. Phase 5 complete. PR #14 and PR #13 remain Draft/open/unmerged; PR #12, PR #11 and PR #8 unchanged. No DEMO execution, MT5 order, account financial reads, or LIVE action. |
| 6 Backtest | **HISTORICAL ACCEPTANCE ONLY; CURRENT CANDIDATE REMEDIATION IN PROGRESS** | D-046 / D-047 apply only to historical target `1f9db03cb157445d4567ed6fbd1ca2a40985bda0`. D-071 fixes entry-candle stop/target omission and exit-index accounting; D-072 prioritizes opening gaps over later intrabar range touches. Local focused tests 31/31 and compileall exit 0. Exact-source-head `297166a...` Guardian CI run `52841059372` PASS on Windows/Python 3.11.8; numeric full-suite count NOT_VERIFIED; independent review pending. |
| 7 Monitoring | **ACCEPTED — D-049; independent Inspector PASS** | Exact target `66509a1861744230e8b3034c3fcafea6119d8fc7`; workflow `46291735254`; focused 57, full 625, compileall 0, static 0, stale-heartbeat and audit-integrity mutations detected; 271-file manifest `f84f1324f285c7b9bff33a173157f2008b2bce28e343fd5747b3fecf18e8547e` stable; evidence artifact `15322497022` SHA-256 `f1f9a08f83e484d197bcb020eaa48744a96ea5586b2b916bf99aad1ae9d93766`. PR #17 Draft/open/unmerged; no merge or trading capability added. |
| 8 Integration | **ACCEPTED (D-052, 2026-12-02)** | Exact accepted source snapshot `517e644e431da4e8489a437665f3393576285465`; push Inspector #86 (`46891426762`) and PR Inspector #87 (`46891431849`) PASS; focused 22/22, full 647/647, compileall 0, static findings 0, 292-file source unchanged, read-only write probe denied. PR #18 remains Draft/open/unmerged. |
| 9 Independent audit | **AUDIT_COMPLETE_WITH_FINDINGS (D-053, 2026-12-02)** | Exact Phase 8 snapshot `517e644e431da4e8489a437665f3393576285465`; Inspector run `46899217027` SUCCESS; 9 MUST-FIX documentation/state findings and 1 ADVISORY; no source remediation by auditor. PR #23 Draft/open/unmerged. |
| 10 Remediation | **ACCEPTED — D-054 (2026-12-02)** | Nine D-053 MUST-FIX findings remediated; independent Phase 10 Inspector, full CI, and artifact/hash verification passed. The Phase 1 advisory remains open. PR #24 Draft/open/unmerged. |
| 11 DEMO readiness | **ACCEPTED — D-056 (2026-12-02)** | Phase 11 acceptance is recorded after D-055 owner acceptance plus fresh independent Inspector/CI verification on the post-D-055 candidate. Independent Inspector run 46922086061 passed; CI/readiness evidence passed. DEMO remains disabled; no order activity. |
| 12 DEMO execution validation | **TECHNICAL PASS — OWNER AUTHORIZATION / MARKET-DATA RANKING BLOCKED** | Candidate `266e4e45e4ac95c622249085346e10b84822edcc`: Guardian CI `47200848349` PASS; CI Test & Evidence Gate `47200848341` PASS (Python 3.10/3.12, 120/120 each); Phase 11 readiness `47200848350` PASS; Phase 11 Inspector `47200848348` PASS; Phase 12 Inspector `47200848344` PASS (364/0/0/0, independence established, manifest and mutation probes PASS). D-058 adds isolated ATR-SMA stop replay exporting gross/cost/net R; existing reference backtest unchanged. Repository has no validated historical XAUUSD dataset, so no market-based risk ranking is claimed. Current-head Trusted Attestation has not been rerun. A-04 absent; numeric risk policy unapproved; DEMO disabled; no account read or execution. New product target: `GUARDIAN_INTELLIGENCE_TARGET.md`. |

## Phase 11 acceptance — explicit status, safety boundary, and evidence

- **Status:** Phase 11 DEMO readiness is **ACCEPTED — D-056 (2026-12-02)**, following D-055 owner acceptance and the independent Inspector/CI evidence recorded above.
- **Independent evidence:** Phase 11 Independent Inspector run `46922086061` passed on the accepted Phase 11 candidate; the associated CI and readiness evidence passed.
- **Safety boundary:** DEMO remains **disabled**. Phase 11 acceptance does not authorize DEMO execution, LIVE execution, or order submission. No MT5 order was submitted or modified; no account balance/equity was read as part of this acceptance.
- **Current Phase 12 boundary:** Phase 12 remains **TECHNICAL PASS — OWNER AUTHORIZATION BLOCKED**. A-04 is NOT GRANTED, the hybrid numeric risk policy is NOT APPROVED, and the historical A-09 record is unusable as current execution authorization. No account-equity read or DEMO execution is permitted.
- **Interpretation:** This acceptance is a readiness/governance status only; it is not a trading permission, profitability claim, or authorization to access account financial data.

## Approvals held

- A-01 workspace creation — APPROVED (2026-11-04)
- A-02 venv + pinned dependencies — APPROVED (2026-11-04)
- A-03 local git repository — APPROVED (2026-11-04)
- A-06 implement D-003 identity resolver + reporting fixes — APPROVED (2026-11-04, `approvals/A-06.json`)
- A-07 Phase 2 implementation — **SUPERSEDED BY A-08 as evidence**; retained unchanged as history
- A-08 Phase 2 scope confirmation and acceptance — **GRANTED** (2026-11-05, `approvals/A-08.json`, `record_sha256=d7126270…`)

## Open approvals

- (none for Phase 2 — A-08 granted; A-04/A-05 below remain closed)- A-04 account equity access — NOT GRANTED (minimum-field proposal exists; no approval record)
- A-05 DEMO-level order checks / DEMO execution — NOT GRANTED (historical)
- A-09 post-completion Phase 12 autonomous DEMO validation — RECORD EXISTS but is **UNUSABLE as current execution authorization** because it predates the required approval-record schema; the Phase 12 gate correctly denies execution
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


## D-029 completion path — 2026-11-22

- Engineering work continues through Phase 11; live execution is not required for engineering completion.
- Phase 5 remains blocked only until its entry gates are evidenced, with D-008 the immediate blocker.
- Phases 6–11 require separate pre-registered plans before implementation; no weights are assigned until those plans are approved.
- Post-completion Live Verification is deferred to an owner-run validation. The owner will return raw evidence for a separate PASS/FAIL/BLOCKED/REMEDIATION verdict.
- Safety unchanged: DEMO disabled pending A-05 + explicit authorization; A-04 absent; no LIVE mode/order submission; no destructive operations or unrelated-project changes.


## D-008 — offline dependency closure (candidate carried forward, 2026-11-22)

| Item | Result |
|---|---|
| Source | Candidate package from commit `234e73ea2586e393deb401a289681cbd9bcf6165` |
| Isolation / closure | Python 3.11.8 hermetic venv; eight pinned distributions; hashed lock and wheel manifest added |
| Engineering evidence | Source report records offline install with unreachable index, clean `pip check`, 361 tests passed, and `compileall` exit 0 |
| Residual | Read-only attribute is not an ACL boundary; wheelhouse binaries are external to Git |
| Integration status | **CANDIDATE — fresh independent inspection of this integrated snapshot required; no inherited PASS** |

## D-008 independent inspection and administrative follow-ups (2026-11-23)

- Inspected code snapshot: `integration/d008-offline-closure-20261122` at `cc106b557586e3e4cd867897c642ae7dc7d3fd16`.
- Independent Inspector verdict: **PASS**. Report SHA-256: `029d9e9546514b4c058786c950abb542ef117a1361ae8fbe4f5318714b17079c`.
- Mirrored agent-log files: byte-identical; both SHA-256 `3ead974ca6109d9754e3c3fe3195f801fb60950036c475d0fc3534abdc2c474a`.
- D-1: **APPLIED / INDEPENDENTLY VERIFIED** on the PR #8 verification worktree: Windows ReadOnly bit set on WHEELHOUSE.sha256 and requirements-hashed.lock; hashes unchanged and write-open denied. This is an operational attribute only, not ACL protection.
- D-2: **OWNER ACCEPTED — NON-BLOCKING FOLLOW-UP** (2026-11-23). No ACL modification authorized or performed. Future snapshots must be created under an Owner-only root/path with restrictive inheritance and independently verified effective access.
- D-3: **VERIFIED / UNUSED / PRESERVED**. External lock SHA-256 `404f36ed4512d1ac97c4b5d4a64f3bff152b07a3e3754224e734c28670126b8c`, mismatching the committed lock SHA-256 `ed42dbdc2c65bb1393c1313e9ffdc897badb615d41e41e337ab8109db1b81970`. It remains unchanged.
- D-4: Inspector supplied full suite result **374 / 0 / 0** and builder verification evidence; the prior developer omission is disclosed, not hidden.
- Administrative D-008 status: **ACCEPTED WITH DISCLOSED D-2/D-4 RESIDUALS; AP-7 INDEPENDENT INSPECTION SATISFIED**. AP-7 PASS on exact PR #8 head `177cf62...` (report `47a9e1f6...`; Inspector SID `...-1004`, logon ID `S-1-5-5-0-1350151026`, session 25; 377/0/0; manifest `34ac...` before=after). D-4 remains **OPEN/ADVISORY** and non-blocking; D-2 old-root exposure remains owner-accepted; no ACL remediation is claimed. Phase 5 entry remains subject to the separate formal gates; current preflight evidence is the outstanding gate-2 component.
- The current work branch received the AP-7 independent inspection on exact head `177cf62...` (PASS; report `47a9e1f6...`). This acceptance record is documentation-only.

## Phase 5 entry remediation on work branch (2026-11-23)

- Work branch: `work/guardian-phase5-entry-20261123`
- Latest CI-verified commit: `20de160a487247b86e3414108bf064ac113191d8`
- Redaction fix: `src/guardian/observability/logging_setup.py` now scrubs arbitrarily nested dict/list/tuple values, financial fields (including `margin*`), credential-like keys and embedded strings; formatter redacts structured `run_id` as well as the message.
- Regression tests added/expanded in `tests/unit/test_logging_redaction.py`; Windows GitHub Actions run `45175590370` completed SUCCESS. Pytest progress: 377/377; compileall step completed successfully.
- Nested `AGENTS.md` authority/precedence clarified: repository-root baseline applies repository-wide; nested Guardian instructions add stricter subtree rules; stricter rule wins on conflict.
- **AP-7 acceptance:** independent read-only Inspector PASS on the frozen work-branch snapshot at `177cf62...` (SID `...-1004`; logon ID `S-1-5-5-0-1350151026`; session 25; report `47a9e1f6...`; 377/0/0; manifest `34ac...` before=after). Redaction/config/API/nested-data and AGENTS scope verified. D-4 remains OPEN/ADVISORY. **Phase 5 entry remains BLOCKED on current preflight evidence**; no F1-F8 work started.
- No MT5 order code, DEMO activation, new dependency, account-field access, or LIVE functionality was added.


## AP-7 acceptance and Phase 5 entry evaluation (2026-11-23)

| Gate (PHASE5_PLAN.md) | Status | Evidence |
|---|---|---|
| 1. Phase 4/4b acceptance records | **MET** | D-024 report `539a38e7...f51b` and raw evidence `b51fda69...e4f5`/`855f2cb2...5041` verified; D-027 primary `7735b6a5...8c28` and JUnit `91bb5ab6...986a` verified. Records committed; raw artifacts local/gitignored, traced by hash. |
| 2. D-008 closure (hermetic, hashes, offline, suite, preflight) | **PARTIAL / BLOCKING** | AP-7 verifies Python 3.11.8 hermetic, 8 pinned wheels, offline install, `pip check`, `builder --verify`, **377/0/0**, `compileall`. **Preflight evidence for the current target is absent**; only Phase 2-era preflight JSONs exist. |
| 3. D-028 owner-approved scope/weights | **MET** | D-028 frozen F1-F8 = 100; plan is `PHASE5_PLAN.md`. |
| 4. Redaction cannot be disabled; negative tests | **MET** | AP-7 content checks: formatter/API no off-switch, config forced true; redaction tests pass in 377/0/0. |
| 5. Nested AGENTS scope/authority | **MET** | AP-7 content check passes; nested authority/precedence is explicit. |

- CI at `177cf62...`: runs `45214875542`, `45214875514`, `45214859520` all SUCCESS; check-runs `test`, `test (3.10)`, `test (3.12)`, `test` all success. CI is corroborating; the AP-7 local suite is authoritative.
**Phase 5 verdict: `PHASE5_ENTRY_BLOCKED`** on missing current preflight evidence. F1-F8 remain NOT STARTED (0/100). No merge, Phase 5 implementation, DEMO activation, order construction/submission or trading.

## Phase 5 F1 acceptance — D-034 (2026-11-26)

F1 accepted **10/10** on target `1cee6409d6bdf0355e80e7e93ba83e3d49efd1e5`. Workflow run `45893671363` passed both freeze and Inspector jobs. Focused 66/66, full suite 443/443, compileall 0; identity/ACL probes 5/5; wheelhouse 8/8; black-box 11/11; static findings 0; mutation detected; frozen manifest 253/253 unchanged; evidence sidecar 25/25 hashes matched. Pinned harness `9d0d8ed0bee62d7947a45cfab3c4b8c1aa03bec5`. Hosted-runner limitations remain as documented under D-033. Phase 5 is **10/100**; F2-F8 remain NOT STARTED. PR #8 is unchanged, Draft and unmerged. No order or trading action occurred.


## Phase 5 F3 start — 2026-11-27

- F1 **ACCEPTED 10/10**; F2 **ACCEPTED 12/12**; Phase 5 remains **22/100**.
- F3 branch created from accepted F2 branch HEAD `841ab0c3b03bbfb3258603aee95774919db69429`: `work/guardian-phase5-f3-risk-20261127`.
- F3 acceptance contract pre-registered in `PHASE5_F3_RISK_PLAN.md`; D-038 recorded before implementation.
- F3 implementation and independent inspection are **NOT YET VERIFIED**; no F3 points awarded.
- F3–F8 remain open. PR #8 remains Draft/unmerged. No account reads, MT5, orders, DEMO activation or LIVE path.


## Phase 5 F3 closure — 2026-11-27 (D-039)

- F3 **ACCEPTED 12/12**; Phase 5 total **34/100** (F1 10 + F2 12 + F3 12).
- Independent workflow `45898985819` inspected exact source target `3f02fc28cc8dfb3685d75e037588493cbbf998c6`; focused 35/0/0, full 506/0/0, compileall 0, black-box 10/10, static findings 0, mutation detected, frozen 259-file manifest stable.
- F4–F8 remain NOT STARTED. PR #8 remains Draft/unmerged. No account reads, MT5, order construction/submission, DEMO activation or LIVE path.


## Phase 5 F4 implementation start — 2026-11-27

- F1 **10/10 ACCEPTED**; F2 **12/12 ACCEPTED**; F3 **12/12 ACCEPTED**; Phase 5 total **34/100**.
- F4 is **IMPLEMENTED / INDEPENDENT INSPECTION PENDING — 0/15** on `work/guardian-phase5-f4-worker-20261127`.
- F4 base: accepted F3 HEAD `9a4113be8a5b16ebd141c2b429f40f6946c0688f`.
- Controls implemented: restricted Windows worker token, anchored launcher, authenticated replay-resistant localhost IPC, token verification, handshake and lifecycle fail-closed controls.
- First F4 review finding was corrected: UAC elevation type is not treated as proof of restriction; `TokenHasRestrictions` is now the restriction predicate.
- Draft PR #10 is for CI/inspection only and remains unmerged. PR #8 remains Draft/unmerged.
- No account reads, MT5, orders, DEMO activation or LIVE path.


## Phase 5 F4 closure — 2026-11-27 (D-041)

- F4 **ACCEPTED 15/15**; Phase 5 total **49/100** (F1 10 + F2 12 + F3 12 + F4 15).
- Inspected source: exact commit `4e43e360351b5886720825234941cb454d6374ff` on `work/guardian-phase5-f4-worker-20261127`.
- Independent workflow `46058148029` **SUCCESS**: `Freeze exact F4 source` job `140705579991`, `Independent F4 inspection` job `140705685452`; inspector identity `GuardianF4Inspector`, separate from the runner account and removed after the run.
- Harness pinned to `ce48e5994970d133f38633b171ce1b2037445a57` on `work/guardian-f4-inspector-python-acl-20261127`; the Inspector never used the inspected branch as its own harness.
- Checks: focused F4 **12/0/0**, full suite **518/0/0**, `compileall` 0, black-box **6/6**, mutation **detected**, static findings **0**, frozen **266-file** manifest stable, source archive SHA-256 `a165d43985712b360f9a975434d6c492f65a6814fdcd70511545ec74b2aa180c`.
- DEMO-only boundary intact: no order construction/submission, no MT5 connection, no account financial reads, no LIVE mode, no credentials.
- No merge: PR #10 remains Draft/open/unmerged; PR #8 unchanged.
- F5–F8 remain NOT STARTED.


## Phase 8 verification evidence recorded — 2026-12-02 (D-051)

- Phase 8 technical gates passed on the prior frozen snapshot: Inspector #70 on branch HEAD `dda96a341dc508e44b1f4aa96889e1a5c6b01e22` and Inspector #71 on synthetic PR merge candidate `1a267f44f6f7c93c6da246eaede15dd7a4f64c04`.
- Both runs: focused 22/22, full 647/647, compileall 0, static findings 0, read-only write probe denied, 292 source files, stable source manifest. CI Python 3.10, Python 3.12 and guardian-ci passed on the branch HEAD.
- Artifact and result JSON SHA-256 values are recorded in `PHASE8_PLAN.md`; recomputation matched GitHub metadata.
- **Current state:** technical gates passed on the previous snapshot; documentation now records D-051, so the new HEAD requires fresh CI and independent Inspector verification. Phase 8 is not yet formally ACCEPTED. PR #18 remains Draft/open/unmerged. Phase 9 remains gated.
- No MT5/broker access, account financial reads, order construction/submission, DEMO activation or LIVE path was enabled.



## Phase 8 final acceptance — D-052 (2026-12-02)

**Phase 8: ACCEPTED.** All ten frozen acceptance criteria passed.

- Exact Phase 8 branch snapshot: `cf3119a79e0ed64de763371290d0569c31abc19e`; independent push Inspector run #81 passed (22/22 focused, 647/647 full suite, compileall 0, static findings 0, 292 source files, stable manifest, all-source read-only write probe denied, distinct non-admin Inspector identity).
- Exact GitHub synthetic PR merge candidate: `89bd1b67bbd05882efc5cde3985bdc9e4b489310`; independent PR Inspector run #82 passed with the same results. CI Test & Evidence Gate passed on Python 3.10 and 3.12 (120/120 each); guardian-ci passed.
- Both Inspector artifact ZIP digests matched GitHub metadata; all seven embedded manifest entries and result JSON sidecars were independently recomputed and passed. Source manifest SHA-256: `38752cb4fe00d390c0bc4fd673605c2708f7f4e73f96550d9c4043fd319cddca`.
- The acceptance evidence and exact run references are recorded in PR #18, D-052. This decision does not authorize merge or Phase 9.
- Safety boundary remains unchanged: no MT5/broker access, account financial reads, order construction/submission, DEMO/LIVE activation or trading permission. `RESEARCH_READY` is research orchestration only.


Historical Phase 11 readiness note (superseded by D-056): candidate 903b955b432a0eb34d9f0276d3287134352ac968 passed technical inspection; Phase 11 was subsequently accepted under D-056. Phase 12 has since started; see the current Phase 12 row above.


## Phase 1 owner acceptance — D-055 (2026-12-02)

Phase 1 is **ACCEPTED** based on `reports/AUDIT-PHASE1-F7F8.md`: all seven checks PASS, F7/F8 closed, 93 tests passed, and no MUST-FIX findings. The owner explicitly confirmed acceptance in the ChatGPT conversation. The three WORTH CONSIDERING residuals W1-W3 remain disclosed and accepted; they were not represented as fixed. The separate schema-version observation remains disclosed and unchanged. No runtime, test, dependency, approval, or trading-capability change was made by this decision. DEMO remains disabled.


## Guardian intelligence target recorded — 2026-12-03

- Added `GUARDIAN_INTELLIGENCE_TARGET.md` as the product-goal authority for account separation and dynamic capital, hybrid/daily/cumulative risk, market and broker intelligence, historical similarity, ML governance, experience memory, independent safety, performance evaluation and delivery gates.
- Owner-confirmed account currency: **USD**. Owner-described DEMO (~$3,000) and REAL (~$100) amounts are dynamic examples only, not fixed balances, allocations or risk budgets.
- DEMO and REAL must have isolated identities, snapshots, histories, policies and risk calculations. Never transfer capital or exposure data between them.
- Updated the Phase 12 A-04 and numerical-policy proposals to reflect USD and the dynamic account rule. Fixed per-trade/cumulative/daily loss limits and 0.25% confirmation remain unapproved.
- Trusted Attestation passed on candidate `a4ad1cd...` in run `47185810544`; artifact digest is recorded in the Phase 12 row above.
- This documentation change does not authorize account reads, DEMO execution, LIVE/CONTEST activity, PR merge or Phase 13. PR #26 remains Draft/open/unmerged pending fresh exact-head checks and formal owner authorization.


## Guardian target-to-code audit — 2026-12-03

- Product target: `GUARDIAN_INTELLIGENCE_TARGET.md`.
- Initial static implementation gap audit: `GUARDIAN_TARGET_GAP_AUDIT_20261203.md`.
- The audit distinguishes existing foundations from live/authorized capability. Account snapshot and capital calculators are synthetic-only; the current Guardian signal path is EMA 20/50 on M5; research indicators/regime/feedback are not governed Guardian production models; historical similarity retrieval, integrated news risk and full episodic/semantic/procedural memory are missing or not evidenced.
- Phase 12 risk contract already contains offline checks for hybrid per-trade limits, daily/window loss, open plus pending exposure, concurrency, cost reserves and conservative post-loss behaviour. Numeric values and owner authorizations remain unapproved.
- Account currency is USD — owner-confirmed. DEMO (~USD 3,000) and REAL (~USD 100) remain dynamic owner-described examples, not fixed balances, allocations or risk budgets. No cross-account data use is permitted.
- Trusted Attestation run `47185810544` passed on earlier candidate `a4ad1cd...`; it is not evidence for the updated documentation candidate.
- Current code-to-target audit branch has fresh CI/Inspector workflows pending on its latest frozen SHA. No acceptance or execution permission is inferred from this static audit.
- Phase 13 / Brain2 remains gated on formal Phase 12 acceptance. A-04 remains absent; numeric risk policy remains unapproved; account financial reads and DEMO execution remain disabled.


## A-04 scope-alignment correction — 2026-12-03

- Static review found `Mt5ReadOnlyAdapter.account_identity()` exposed `leverage`, although the A-04 proposal excludes leverage settings.
- Removed leverage from the identity output; the identity contract now returns only trade mode, server, company and currency.
- Added a regression test that fails if the adapter accesses leverage, Balance, Equity, margin or profit.
- This is a source change and requires fresh exact-head CI and independent Inspector results. It does not grant A-04 or authorize any account financial read.


## Guardian completion evidence recovery — 2026-12-11

- Recovery target: `work/guardian-indicator-port-phase11-accepted-20261210`, base HEAD `ab1eb58204500bd103d63e062fd1671d495469a5`. The initial Pine indicator-function port remains a draft and is not integrated into the production signal/backtest path. The source inbox is present on this branch.
- The AutoClaw workflow `uwfrun-17f83099` could not be resumed from this execution context; the replacement workflow was reported paused for insufficient credits. The original 19-step manifest/journal was not present in the Git tree and is not independently available here. Do not mark those steps complete from narrative status alone.
- Recovery artifacts added: execution ledger, DEMO execution-blocker checklist, offline runbook, deterministic tracked-file manifest builder and its unit tests, plus a reviewed/unapplied QQE Mod short-side source patch candidate.
- Manifest-builder synthetic-repository tests: 4 passed; patch dry-run against the downloaded source snapshot: `git apply --check` exit 0. These are local synthetic checks, not Guardian full-suite, CI, or independent Inspector evidence.
- AutoClaw-reported baseline tests (root 120, Guardian 1124, indicator subset 8) remain reported-only until raw outputs or exact CI evidence are attached.
- Current exact-head CI and independent Inspector remain required. Actual-branch manifest reproduction and mirrored-log hash verification remain required after the recovery commit.
- A-04 remains NOT GRANTED; numeric hybrid risk policy remains NOT APPROVED; DEMO execution remains NOT AUTHORIZED; LIVE remains FORBIDDEN. No MT5, account, order or trading operation was performed in this recovery.

## Release Manifest verification — 2026-12-12

- Target branch `work/guardian-indicator-port-phase11-accepted-20261210` at `c6cfe80e00b5f36e887d8042fd6cd2865dadde3d` (fixes `488495b`, `c6cfe80`). Guardian CI run `48849726143` is green but covers that commit only.
- Re-verified locally on Windows 10 / git 2.50.1 / Python 3.11.8 / pytest 9.2.0: focused manifest tests 8/8, full suite 1132/1132, `compileall` exit 0; the pre-fix script reproduced the NUL-split defect (exit 2).
- Added four regression tests: missing tracked file, unexpected tracked file, empty tracked set, non-ASCII path under an ASCII console. Evidence: `evidence/release_manifest_verification_20261212T112427Z.md`.
- Symlink refusal is NOT_RUN locally: the session lacks the Windows privilege to create symlinks.
- Guardian CI run `48973738886` PASSED on `d36a3a6` (Tests and Compile steps green). An independent Inspector remains REQUIRED; no acceptance is claimed. Safety boundary unchanged: no MT5, account, order, DEMO or LIVE operation.

## Indicator port audit — 2026-12-12

- Audited the draft slice (`candles.py`, `custom_builder_core.py`, `builder_signals.py`) against both Pine sources. Report: `docs/indicator-port/AUDIT_2026-12-12.md`.
- Confirmed source defects preserved: QQE leading branch uses `isqqeabove` on both sides (builder 4091–4092); signed candle bodies (candles_legacy 19/22/52); expiry tooltip contradicts the same-bar conjunction (113 vs 4212–4269).
- Lookahead risk: `request.security(..., lookahead_on)` at builder line 829; pivots require right-side confirmation (1367–1368, 3206–3207). Not ported.
- Added two parity tests (signed body, alternate-mode initial state): focused 10/10, full suite 1134/1134, `compileall` exit 0.
- The 40+ unported families remain explicitly out of scope; no production signal/backtest integration. Independent Inspector still required.


## Indicator range-filter parity follow-up — D-059 (2026-12-12)

- Status: **CI PASS on exact candidate `a9de1e9045cf1b84620e676aa9ba9ad40779399e` (run `49013730653`); independent Inspector and exact Python 3.11.8 local run pending. No acceptance claimed.**
- Base snapshot: `2adbd6c4f3cbc58976b510b825ec5c32be7743b2` on `work/guardian-indicator-port-phase11-accepted-20261210`.
- Exposed the source `smooth` switch in the pure research `range_filter` helper. Default `True` preserves prior call behavior; `False` selects raw range values.
- Added a deterministic regression fixture for both paths and their expected bands.
- GitHub Actions run `49013730653` passed on the exact candidate: test step and compile step succeeded. Runner log identifies Windows `windows-latest` and Python 3.11.9 x64 (the workflow requests `3.11`); exact Python 3.11.8 was not run. The job log omitted pytest's numeric summary, so no exact test count is claimed.
- Evidence: `evidence/range_filter_smoothing_ci_20261212.md`.
- No production SignalService/backtest integration. The 40+ unported Pine families, no-lookahead proof for higher-timeframe/pivot families, and independent Inspector remain open.
- Phase 12 authorization boundaries are unchanged: A-04 NOT GRANTED, numeric risk policy NOT APPROVED, DEMO disabled, LIVE forbidden. No account or MT5 operation.


## Indicator audit consistency correction — 2026-12-12

- Corrected the stale §5 statement that `range_filter` still lacked the `smooth` switch. D-059 already implemented and tested this option; the audit now marks that divergence resolved and retains only the actual expiry-counter and simultaneous-signal differences.
- Clarified that the expiry-counter source defect remains intentionally distinct from the Python exact-run implementation; no compatibility emulation was introduced.
- Audit file Git blob: `b29a88921597d14084aaf0924f9fed9e4c54ab91`.
- Documentation-only correction. No Python source, strategy, risk, account, MT5, DEMO or LIVE code changed. No tests were run for this text-only correction; the previously recorded D-059 CI evidence remains tied to its exact candidate SHA and is not represented as a run on this documentation commit.


## D-059 regression coverage hardening — 2026-12-12

- The existing D-059 test pinned the smoothed filter values and the raw filter/bands, but did not pin the smoothed upper/lower bands or explicitly assert that the default argument equals `smooth=True`.
- Added assertions for smoothed upper band `[2, 10, 6, 10]`, smoothed lower band `[0, 0, 0, -2]`, and default-call equivalence to the explicit smoothed path. Raw filter and both raw bands remain pinned.
- Test file Git blob: `262d19b59dd1a70bbdc888dd72cc41da79a4ae78`.
- No production code, signal logic, risk, account, MT5, DEMO or LIVE behavior changed.
- Local Python 3.11.8 tests were not run in this remote-only session. Exact-head CI is pending; no PASS or acceptance is claimed.


## D-059 regression coverage hardening — CI result (2026-12-12)

- Exact tested commit: `28de7dc5befcb80cbb8768c4cc7a9241d22314a0`; Guardian CI run `49015476429`, job `150764461322`.
- Tests: SUCCESS; pytest progress reached 100%. The retained job log does not expose a numeric final summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, Python 3.11.9 x64. This is not the owner-required local Python 3.11.8 run.
- The strengthened D-059 test now pins the smoothed filter and both smoothed bands, the default-`smooth` equivalence, and the raw filter and both raw bands.
- No production code or trading capability changed. Independent Inspector and Python 3.11.8 local verification remain pending; no acceptance is claimed.
- Evidence: `evidence/d059_range_filter_test_hardening_ci_20261212.md`.


## Range-filter Type 2 and average-filter regression coverage — 2026-12-12

- Added deterministic assertions for the Pine Type 2 transition path, including the independent upper/lower transition checks against the prior filter value.
- Added deterministic assertions for the optional average-filter path, which conditionally EMA-smooths the filter and bands only when the underlying filter changes.
- The expected vectors were first executed against the exact helper source snapshot and then pinned in the test. This is a helper-level regression fixture, not an external TradingView runtime differential test.
- Test file Git blob: `5d23f6db2190f48d4d8686fa3d7587ae238d3455`.
- Local Guardian pytest was not run in this remote-only session. Exact-head CI is pending; no PASS or acceptance is claimed.
- No production code, signal wiring, risk, account, MT5, DEMO or LIVE behavior changed.


## Range-filter Type 2 and average-filter tests — CI result (2026-12-12)

- Exact tested commit: `b024809a3eabb97a093b44d05de71c7af79fcf84`; Guardian CI run `49015890359`, job `150765787881`.
- Tests: SUCCESS; pytest progress reached 100%. The retained job log has no numeric final summary, so no exact count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, Python 3.11.9 x64. Exact Python 3.11.8 local run remains pending.
- Added deterministic coverage for Type 2 filter transitions and optional average-filter conditional EMA across the filter and both bands.
- These are helper-level regression tests, not TradingView/Pine runtime differential validation. Independent Inspector and full port acceptance remain pending.
- Evidence: `evidence/range_filter_branch_tests_ci_20261212.md`.

## Range-filter prefix-invariance regression — 2026-12-12

- Added a deterministic prefix-invariance test across Type 1/Type 2, smooth/raw range selection, and optional average-filter modes.
- For every non-empty strict prefix of the six-bar fixture, the helper's filter and both bands must equal the corresponding prefix of the full-series result exactly.
- This is a helper-level causality regression for the implemented slice only. It is not a global no-lookahead proof for higher-timeframe, pivot, or unported Pine families.
- Test-only change. No production code, signal wiring, risk, account, MT5, DEMO or LIVE behavior changed.
- Exact-head CI is pending; no result or acceptance is claimed.

## Range-filter prefix-invariance regression — exact-head CI result — 2026-12-12

- Exact tested commit: `a9dede95ae5d7bc5a08eae7fadedd52366a0768c`.
- Guardian CI run `49016225949`, job `150766881718`: SUCCESS.
- Tests step SUCCESS; pytest progress reached 100%. The retained job log has no numeric final summary, so no test count is asserted.
- Compile step SUCCESS: `python -m compileall -q src scripts tests`.
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64. This is not the owner-required local Python `3.11.8` run.
- The prefix-invariance test covers Type 1/Type 2, smooth/raw, average-filter off/on, and every strict non-empty prefix.
- Scope remains helper-level causality only. It does not prove no-lookahead for unported higher-timeframe/pivot families or production integration.
- Independent Inspector and owner-local Python 3.11.8 verification remain pending. No acceptance claimed.
- Evidence URL: https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/49016225949


## Donchian Trend Ribbon helper port — 2026-12-12

- Source: INDICATORS_INBOX/diy_custom_strategy_builder_zp_v1.pine, dchannel(len) lines 1485–1492, default period line 1488, leading selection lines 4032–4034.
- Added src/guardian/domain/indicators/donchian.py: strict close breakout against the previous period's highest high / lowest low, persistent trend carry, and zero warm-up state.
- Added focused tests for warm-up, breakout/reversal, equality boundary, previous-window semantics, prefix independence, and invalid inputs.
- This is an isolated research helper. No SignalService/backtest/MT5/account/order integration.
- Expected-value tests are not TradingView runtime differential evidence. Local tests were not run in this remote-only session; exact-head CI and independent Inspector remain pending.


## Donchian Trend Ribbon helper — exact-head CI result (2026-12-12)

- Exact tested commit: `c87dcdcc0ada81f371d04b948b0973a989295e70`; Guardian CI run `49016892886`, job `150769032962`.
- Tests: SUCCESS; pytest progress reached 100%. The retained log has no numeric final summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, Python 3.11.9 x64. Exact Python 3.11.8 local run remains pending.
- The pure Donchian helper tests cover warm-up, strict previous-window breakout, state carry/reversal, prefix invariance, and invalid input handling.
- Scope remains research-only. This is not a TradingView/Pine runtime differential test, not production SignalService/backtest integration, and not independent Inspector acceptance.
- Evidence: `evidence/donchian_helper_ci_20261212.md`.


## EMA seed/warm-up parity audit — NOT VERIFIED (2026-12-12)

- The generic helper ema() currently uses an SMA seed after n values; the Pine v6 source ma_function dispatches to ta.ema at lines 82–90.
- The existing unit test pins Python helper behavior only and is not Pine v6 parity evidence.
- No implementation change was made because the exact Pine v6 seed/warm-up convention has not been established from a trusted fixture.
- Do not use the generic ema() helper for EMA Cross or claim EMA-family parity until a trusted v6 reference fixture resolves the initialization behavior.


## Rate of Change (ROC) helper port — 2026-12-12

- Source: DIY Builder Pine v6 lines 1865–1875; default lookback 9, minimum 1; formula 100 * (source - source[n]) / source[n]; Long > 0, Short < 0.
- Added src/guardian/domain/indicators/roc.py with explicit percentage calculation, warm-up None, zero-denominator None, and strict signal arrays.
- Added focused tests for arithmetic, zero ROC, zero denominator, prefix invariance, and invalid input.
- Research helper only; no SignalService/backtest/MT5/account/order integration.
- Local tests were not run in this remote-only session. Exact-head CI and independent Inspector remain pending.


## Rate of Change (ROC) helper — exact-head CI result (2026-12-12)

- Exact tested commit: `32cd5c7564f1c00093afae9cc4bad0aa81fd2953`; Guardian CI run `49017385155`, job `150770614824`.
- Workflow and job: SUCCESS. Dependency installation, full pytest step, and compile step all succeeded.
- Pytest output reached 100%. The retained log does not include the numeric final summary; no exact test count is claimed.
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64. This is not the owner-required local Python `3.11.8` verification.
- ROC tests cover percent arithmetic, strict positive/negative signals, zero-change neutrality, warm-up, zero denominator fail-closed handling, prefix invariance, and invalid inputs.
- Scope remains a pure research helper. No Pine runtime differential, production SignalService/backtest integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/roc_helper_ci_20261212.md`.


## CCI helper port — 2026-12-12

- Source: DIY Builder Pine v6 CCI block; `ta.sma` plus `ta.dev`, default length 20, upper/lower bands +100/-100.
- Added `src/guardian/domain/indicators/cci.py`: rolling SMA, mean absolute deviation, 0.015 scaling, strict threshold signals, and unavailable warm-up/zero-deviation values.
- Added focused tests for formula values, threshold strictness, long/short direction, zero deviation, prefix invariance, and invalid inputs.
- Research helper only. The optional plotted CCI smoothing line is not part of the source's CCI signal predicates and is not included.
- No Pine runtime differential, production integration, or independent Inspector acceptance claimed; local Python 3.11.8 tests not run in this remote-only session.


## CCI helper — exact-head Guardian CI result (2026-12-12)

- Exact tested commit: `95f35990813971c313b1ea8ee1928cee637fa1d4`; Guardian CI run `49018830178`, job `150775295951`.
- Tests: SUCCESS. The retained PowerShell log does not expose a numeric pytest summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- The CCI test fixture now compares strict threshold behavior against the exact computed boundary, avoiding false failures from binary floating-point representation.
- This is helper-level regression evidence only. No TradingView/Pine runtime differential, owner-local Python 3.11.8 run, production integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/cci_helper_ci_20261212.md`.


## Chaikin Money Flow (CMF) helper port — isolated research primitive (2026-12-12)

- Source: DIY Builder Pine v6 lines 1897–1909; default length 20, min 1; accumulation/distribution multiplier and rolling sum ratio; strict positive/negative signals; leading selection lines 4109–4110.
- Added src/guardian/domain/indicators/chaikin.py with rolling money-flow/volume ratio, None warm-up/zero-volume handling, and strict directional signals.
- Added five focused test functions covering formula, thresholds, zero range/volume, prefix invariance, and invalid OHLCV.
- Pure research helper only. Caller supplies closed OHLCV bars; no SignalService/backtest/MT5/account/order integration. Exact-head CI and independent Inspector pending.


## Awesome Oscillator / Accelerator Oscillator helper port — 2026-12-12

- Source: DIY Builder Pine v6 mode selector line 228 and AO/AC block lines 2277–2307.
- Added `src/guardian/domain/indicators/awesome_oscillator.py`: fixed AO SMA(hl2,5)-SMA(hl2,34), configurable AC residual, and exact three source mode predicates.
- Tests cover AO warm-up and default periods, AC warm-up and configurable periods, all three modes, prefix invariance, and invalid input.
- The source labels two modes as cross modes but implements strict level/momentum predicates; the port preserves the actual predicates. Source `diff` and `reverse` do not affect these signals and are not implemented.
- Research helper only. No Pine runtime differential, production integration, or independent Inspector acceptance; local Python 3.11.8 tests not run.


## Awesome Oscillator / AC helper — exact-head Guardian CI result (2026-12-12)

- Exact tested commit: `4c1247722585beb741efe6e5e10501f28b09aef5`; Guardian CI run `49019600984`, job `150777795321`.
- Tests: SUCCESS. The retained PowerShell log does not expose a numeric pytest summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- Coverage includes fixed AO 5/34 warm-up, configurable AC fast/slow periods, all three Pine source modes, prefix invariance, and invalid input handling.
- This is helper-level regression evidence only. No TradingView/Pine runtime differential, owner-local Python 3.11.8 run, production integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/ao_ac_helper_ci_20261212.md`.


## Chaikin Money Flow helper — exact-head Guardian CI result (2026-12-12)

- Exact tested commit: `96d07475bb2ecf7e6ed9860e3b5a8f8dd831ab93`; Guardian CI run `49019422144`, job `150777237280`.
- Tests: SUCCESS. The retained PowerShell log contains no numeric pytest summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- Coverage includes rolling money-flow/volume calculation, positive/negative/zero signals, zero-range and zero-volume handling, prefix invariance, and input validation.
- This is helper-level regression evidence only. No TradingView/Pine runtime differential, owner-local Python 3.11.8 run, production integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/chaikin_helper_ci_20261212.md`.


## Stochastic helper port — 2026-12-12

- Source: DIY Builder Pine v6 mode selector line 257 and calculation block lines 2761–2790.
- Added `src/guardian/domain/indicators/stochastic.py`: rolling stochastic %K, Pine-style NA-skipping SMA K/D smoothing, and exact three source mode predicates.
- Tests cover warm-up, K/D formula, NA-skipping SMA behavior, CrossOver, CrossOver in OB/OS levels, %K above/below %D, zero-range fail-closed handling, prefix invariance, and invalid inputs.
- Pine `request.security` requests the chart's current timeframe; helper accepts caller-supplied closed bars at that timeframe and performs no extra MTF conversion.
- Research helper only. No Pine runtime differential, production integration, or independent Inspector acceptance; local Python 3.11.8 tests not run.


## Stochastic helper — exact-head Guardian CI result (2026-12-12)

- Exact tested commit: `d2dc5784350d37bfda8db1c6d8e1bbbc7f9ea396`; Guardian CI run `49020450295`, job `150780570923`.
- Tests: SUCCESS. The retained PowerShell log does not expose a numeric pytest summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- Coverage includes K/D warm-up and smoothing, Pine-style NA-skipping SMA, all three source modes, zero-range behavior, prefix invariance, and invalid input handling.
- This is helper-level regression evidence only. No TradingView/Pine runtime differential, owner-local Python 3.11.8 run, production integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/stochastic_helper_ci_20261212.md`.


## Choppiness Index helper port — 2026-12-12

- Source: DIY Builder Pine v6 threshold input line 247 and calculation lines 2200–2210.
- Added `src/guardian/domain/indicators/choppiness.py`: rolling true-range sum, high/low range, base-10 logarithmic index, and strict shared `ci_index < ci_limit` filter.
- Tests cover formula values, strict threshold equality, same filter for long/short, warm-up, period-one/zero-range fail-closed behavior, prefix invariance, and invalid inputs.
- Source uses the same CI filter for both long and short confirmation paths; it is not a directional signal.
- Research helper only. No Pine runtime differential, production integration, or independent Inspector acceptance; local Python 3.11.8 tests not run.


## Choppiness Index helper — exact-head Guardian CI result (2026-12-12)

- Exact tested commit: `b347603a043da515e8d7ef8ca75f7ed2e30654fb`; Guardian CI run `49020851267`, job `150781875204`.
- Tests: SUCCESS. The retained PowerShell log does not expose a numeric pytest summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- Initial run `49020787514` exposed a fixture arithmetic error: true range includes close-to-next-bar gaps, so the expected CI value was corrected from zero to approximately 11.3928402445. The production formula was unchanged.
- Coverage includes formula values, strict threshold equality, shared long/short filter semantics, warm-up, period-one/zero-range fail-closed behavior, prefix invariance, and invalid input handling.
- This is helper-level regression evidence only. No TradingView/Pine runtime differential, owner-local Python 3.11.8 run, production integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/choppiness_helper_ci_20261212.md`.


## Volatility Oscillator helper port — 2026-12-12

- Source: DIY Builder Pine v6 block lines 2097–2110; default length 100.
- Added `src/guardian/domain/indicators/volatility_oscillator.py`: spike = close - open, population standard deviation (ta.stdev default biased=true), and strict long/short threshold comparisons.
- Tests cover warm-up, population standard deviation, long/short direction, zero-variance source behavior, prefix invariance, and invalid inputs.
- Source predicates are threshold comparisons, not cross events. Current bar is included in the standard-deviation window.
- Research helper only. No Pine runtime differential, production integration, or independent Inspector acceptance; local Python 3.11.8 tests not run.


## Stochastic source-contract and memory follow-up (2026-12-12)

- Pine inputs constrain overbought to integer 50–90 and oversold to integer 10–50; helper validation now enforces those bounds.
- Replaced unbounded NA-observation history with a deque holding at most `period` values; NA-skipping SMA semantics are preserved with O(period) auxiliary memory.
- Signal formulas and mode predicates are unchanged. Corrected exact-head CI SUCCESS on commit `dc3a29e99d9d26108b13a8702229ce2a74cc4501` (run `49021318871`); Windows CPython 3.11.9 x64, Tests and Compile PASS.


## Volatility Oscillator helper — exact-head Guardian CI result (2026-12-12)

- Exact tested commit: `dd12b0dc472286ca485384f80af891bdac052b3d`; Guardian CI run `49021144186`, job `150782805485`.
- Tests: SUCCESS. The retained PowerShell log does not expose a numeric pytest summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- Coverage includes candle-body calculation, population standard deviation with current bar included, strict long/short thresholds, zero-variance behavior, prefix invariance, and invalid input handling.
- This is helper-level regression evidence only. No TradingView/Pine runtime differential, owner-local Python 3.11.8 run, production integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/volatility_oscillator_ci_20261212.md`.


## Stochastic source-contract/memory hardening — exact-head CI result (2026-12-12)

- Exact tested commit: `dc3a29e99d9d26108b13a8702229ce2a74cc4501`; Guardian CI run `49021318871`, job `150783377239`.
- Tests: SUCCESS; Compile: SUCCESS.
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- Hardening: overbought is integer 50–90, oversold is integer 10–50, matching the Pine input bounds; NA-skipping SMA now uses a bounded deque with O(period) auxiliary memory.
- No signal formula or mode predicate changed.
- This is helper-level regression evidence only. No TradingView/Pine runtime differential, owner-local Python 3.11.8 run, production integration, or independent Inspector acceptance is claimed.
- Evidence: `evidence/stochastic_hardening_ci_20261212.md`.


## DPO helper port — 2026-12-12

- Source: DIY Builder Pine v6 DPO block lines 2114–2129; default length 10, centered false.
- Added `src/guardian/domain/indicators/dpo.py`: centered and uncentered source formulas, strict positive/negative predicates, and closed-bar history indexing.
- Tests cover both modes, warm-up, direction, prefix invariance, and invalid inputs.
- Important NOT VERIFIED item: Pine's `period / 2 + 1` is used as a history index; Python uses `period // 2 + 1`. Exact Pine coercion must be confirmed by a trusted Pine runtime fixture before claiming parity.
- Research helper only. No Pine runtime differential, production integration, or independent Inspector acceptance; local Python 3.11.8 tests not run.


## DPO helper — exact-head Guardian CI result (2026-12-12)

- Exact tested commit: `f80cac7dc09cf0d4cd859bcda635ffa199b62271`; Guardian CI run `49021574367`, job `150784219737`.
- Tests: SUCCESS; Compile: SUCCESS.
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- Coverage includes centered and uncentered formulas, warm-up, positive/negative signal predicates, prefix invariance, and input validation.
- Important qualification: CI verifies the Python helper and tests only. The conversion of Pine's `period / 2 + 1` expression into a history offset remains **NOT VERIFIED** against Pine runtime; do not claim exact DPO parity until a trusted fixture confirms it.
- Evidence: `evidence/dpo_helper_ci_20261212.md`.


## ML v2 / Second Brain independent status review — 2026-12-12

- Recorded review: `docs/ml-v2/REVIEW_2026-12-12.md`.
- ML v2 branch `feat/ml-v2-geometry-features-dnn` HEAD `5bb82d7d155b2efb5ef489f8ba9934ba9e8b6ba2`, PR #5 remains open non-Draft, unmerged, dirty merge state, no reviews; both recorded CI checks fail at test collection because NumPy is missing.
- Confirmed review findings include unpurged DNN internal validation, path-only synthetic data hash fallback, unverified joblib artifact loading, test-set-derived majority comparator, silent DNN fallback reason, empty-input inference crash, incorrect disagreement confidence formula, and non-idempotent feedback adaptation.
- ML v2 remains a separate research prototype and is not connected to Guardian `integration.py` or `SignalService`.
- Second Brain PR #6 remains open Draft and unmerged. Schema v0.1 is DESIGN ONLY / NOT LOCKED; owner command `قفل Schema v0.1` is required. Layer 1 remains NOT STARTED / OWNER-GATED.
- No code, branch, PR, risk setting, or trading permission was changed by this review.


## Full Guardian branch CI snapshot — 2026-12-12

- Exact tested branch snapshot: `9d9193dddf449cd2112ec3d3e9ef420177491aa4` on `work/guardian-indicator-port-phase11-accepted-20261210`.
- Guardian CI run `49022182000`, job `150786192091`: overall SUCCESS.
- Tests: SUCCESS; pytest progress reached 100%. The retained PowerShell log contains no numeric pytest summary, so no exact test count is claimed.
- Compile: SUCCESS (`python -m compileall -q src scripts tests`).
- Runtime: Windows `windows-latest`, CPython `3.11.9` x64.
- This snapshot includes the nine isolated indicator helper modules and the ML v2 / Second Brain status review.
- This is not the owner-required local Python 3.11.8 run, Pine runtime differential, independent Inspector acceptance, production SignalService/backtest integration, or strategy acceptance.
- Evidence: `evidence/guardian_full_ci_20261212.md`.


## D-060 — Market revision payload integrity (2026-12-29)

- Status: **IMPLEMENTATION CANDIDATE / CI PASS / INDEPENDENT INSPECTOR PENDING**. No phase acceptance is claimed.
- Candidate branch: `delivery/guardian-audit-20261229`; exact tested implementation commit: `2aa8a11f4c2c4861c8e614ba1f09965f65ff3e48`.
- Added additive migration `0005_bar_revision_payloads.sql`; historical migration files 0001–0004 remain unchanged.
- `MarketStore.upsert_bars` now records full revision payloads, rejects duplicate identities passed directly to the store (the collector deduplicates source batches upstream), recognizes only exact legacy-payload matches for digest upgrade, and rolls back bar/revision/payload writes together.
- Regression tests added for spread-only and real-volume-only changes, duplicate-batch rejection/rollback, legacy digest upgrade, and rollback on payload-sidecar failure. Migration test covers legacy rows as `LEGACY_UNKNOWN` and the inert reverse script.
- Guardian CI run `52580369903` completed **SUCCESS** on the exact commit above (Windows `windows-latest`, CPython 3.11.8; 1,261 tests passed, 0 failed, 0 skipped; compileall passed). Evidence: `evidence/d060_storage_ci_20261229.md` and SHA-256 sidecar. The implementation remains an engineering candidate pending independent Inspector review; this CI result is not phase acceptance.
- No broker, MT5, account, signal, risk-policy, firewall, DEMO or LIVE capability changed. No merge to `main` occurred.

## D-064 — Kill-switch marker-loss hardening (2026-12-29)

- Status: **IMPLEMENTATION CANDIDATE / CI PASS / INDEPENDENT F5 INSPECTOR PENDING**.
- Exact tested commit: `0e8cc753cde8b79cb4af76d968d346a270e5f7b8`.
- On a missing sidecar marker, canonical ACTIVE remains denying; canonical CLEAR is now treated as invalid/ACTIVE.
- Added a fresh-store regression that deletes the CLEAR marker after recovery and verifies the state fails closed after restart.
- Guardian CI run `52581419418`: SUCCESS; Windows CPython 3.11.8; 1,262 passed, 0 failed, 0 skipped; compileall passed. Evidence: `evidence/d064_killswitch_marker_loss_ci_20261229.md` and SHA-256 sidecar.
- This is not independent F5 Inspector acceptance. Total persistence failure remains an explicit limitation; no global guarantee is claimed.

## D-066 — Persisted kill-switch provenance at the integration boundary (2026-12-29)

- Status: **IMPLEMENTATION CANDIDATE / CI PASS / PHASE 8 RE-ACCEPTANCE PENDING**.
- Exact tested commit: `fb2f11d1b4460685a58c90eaef4d3163279d7695`.
- Replaced caller-supplied `KillSwitchState` with a `KillSwitchStore` input; `run_integration` reads persistent state on entry and rechecks it after backtest computation.
- Bumped `INTEGRATION_SCHEMA_VERSION` from 1 to 2 and added regressions for forged CLEAR state, activation after request construction, and activation during backtest.
- Guardian CI run `52582537594`: SUCCESS; Windows CPython 3.11.8; 1,265 passed, 0 failed, 0 skipped; compileall passed. Evidence: `evidence/d066_persisted_killswitch_integration_ci_20261229.md` and SHA-256 sidecar.
- This is not a distributed execution lock, Phase 8 re-acceptance, F5 Inspector PASS, or trading authorization.

## D-067 — Kill-switch deny-reason precedence (2026-12-29)

- Status: **IMPLEMENTATION CANDIDATE / CI PASS**.
- Integration now reports `KILL_SWITCH_ACTIVE` before evaluating stale expected-generation metadata; CLEAR states still require exact generation match.
- Verified in CI run `52582537594` on commit `fb2f11d1b4460685a58c90eaef4d3163279d7695`.

## D-069 — PR #41 Trusted Inspector trust boundary (2026-12-29)

- Status: **BLOCKED / NOT AN INDEPENDENT INSPECTOR PASS**.
- PR #41 is an open draft based on `main` (`34c87fc49bd56063f47c22e4af555cade6a848fd`); its two observed test checks fail in the root A2.5 suite because `data/sample_300k.tsv` is absent (118 passed, 2 failed in each Python 3.10/3.12 job). These are not Inspector results.
- The custom `workflow_dispatch` Inspector workflow has no recorded run/artifact for the exact Guardian delivery SHA.
- The trusted script imports candidate `kill_switch.py` into the same Python process; separate checkout directories do not provide OS identity/ACL isolation. Candidate code can tamper with the inspector process and writable runner paths.
- Remediation report: `reports/INSPECTOR_TRUST_BOUNDARY_FOLLOWUP_2026-12-29.md` plus SHA-256 sidecar.
- Root-level `.github` edits are outside the nested Guardian scope and were not made. Explicit owner approval is required before changing the two PR41 root-level files. No merge to `main` occurred.


## D-070 — Combined Kill Switch activation-failure remediation (2026-12-29)

- Status: **IMPLEMENTATION CANDIDATE / GUARDIAN CI PASS / INDEPENDENT F5 INSPECTOR PENDING**.
- Exact tested commit: `957bfca734d3bcd3573c9a02695972d4ea9667fe`.
- The activation path invalidates and flushes an existing CLEAR marker before attempting ACTIVE marker replacement. A combined-failure regression verifies a fresh Store reads ACTIVE after marker replacement and canonical fallback both fail.
- Phase 8 regression verifies an ACTIVE persisted switch blocks before `run_backtest`.
- Guardian CI run `52603263785`, job `162774360675`: SUCCESS; Windows Server 2025, CPython 3.11.8 x64; Tests and Compile steps SUCCESS.
- Numeric full-suite test count: **NOT_VERIFIED** because the workflow log did not retain the pytest summary and no artifact was emitted. Focused 25/25 is reported as an isolated-package run, not independent acceptance.
- Total durable-write failure remains a fundamental persistence limitation. F5 independent Inspector and Phase 8 re-acceptance remain pending.
- No MT5/account/order/DEMO/LIVE operation or authority change.