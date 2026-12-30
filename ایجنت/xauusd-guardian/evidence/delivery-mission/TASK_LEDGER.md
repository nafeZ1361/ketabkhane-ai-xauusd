# TASK_LEDGER — XAUUSD GUARDIAN delivery mission (single persistent ledger, §19.1)

| شناسه وظیفه | صحنه | توضیحات | اولویت | وضعیت | SHA دقیق | شواهد | داور | کار باقی مانده |
|---|---|---|---|---|---|---|---|---|
| G-000 | 0 | Reconnaissance + Stage 0 evidence bundle | P0 | BLOCKED (CANONICAL_SOURCE_BLOCKED) | active `c667cdb5…`; candidate `409a5fcf…` | `20261230T194045Z/` (manifest) | NOT_VERIFIED (no Trusted Inspector) | Owner decisions §Stage1 |
| G-001 | 1 | Canonical decision + integration plan (read-only) | P0 | BLOCKED | `409a5fcf…` / `ee3e1314…` | CANONICAL_DECISION.md, INTEGRATION_PLAN.md, FILE_PROVENANCE.json | NOT_VERIFIED | Confirm SHA + authorize branch import |
| G-002 | 2 | Architecture as-built (static) | P0 | NOT_VERIFIED | `409a5fcf…` | ARCHITECTURE_AS_BUILT.md, ARCHITECTURE_GAPS.md | NOT_VERIFIED | Exact-HEAD execution after G-001 |
| G-003 | 3 | F1–F8 + F5 matrix (static) | P0 | NOT_VERIFIED | `409a5fcf…`; PR#40 `b7672d9f…` | FIREWALL_REASSESSMENT.md, F5_FAILURE_MATRIX.md, SECURITY_FINDINGS.md | NOT_VERIFIED | Run F5 adversarial suite on frozen candidate |
| G-004 | 4 | Trusted Inspector architecture | P0 | BLOCKED (fail-closed correct) | `409a5fcf…` | INSPECTOR_TRUST_ARCHITECTURE.md, ATTESTATION_TEST_MATRIX.md | NOT_VERIFIED | Implement signed-attestation verifier (Stage 4 design) |
| G-005 | 5 | PR reconciliation #38–#47 | P1 | BLOCKED (pending G-001) | see PR_MATRIX.json | PR_RECONCILIATION.md, INTEGRATION_PLAN.md | NOT_VERIFIED | Cherry-pick plan execution after freeze |
| G-006 | 6–13 | Ledger/data/tz/backtest/ML/capabilities/offline/CI/docs (read-only assessment) | P1/P2 | BLOCKED / NOT_VERIFIED (per-stage) | `409a5fcf…` | STAGE_06…STAGE_13/ bundles | NOT_VERIFIED | Execute on frozen candidate after G-001 decisions |
| G-007 | 14 | D1 final verdict | P0 | BLOCKED | `409a5fcf…` (ref) / `c667cdb5…` (active) | FINAL_D1_REPORT.md, STAGE_14/ | NOT_VERIFIED | Owner decisions + exact-HEAD execution + Inspector + publication |

Status vocabulary per mission §2.4. No task is marked PASS without SHA+command+exit-code+artifact+digest.

## Recheck 2026-12-30T19:57:39Z (run 20261230T195739Z, read-only)
- G-006 (Stages 6–13): re-assessed read-only — Stage 6 BLOCKED, Stage 7 BLOCKED, Stage 8 BLOCKED, Stage 9 NOT_VERIFIED, Stage 10 NOT_VERIFIED, Stage 11 NOT_VERIFIED, Stage 12 BLOCKED, Stage 13 BLOCKED (mirrors 52/52 VERIFIED on candidate; publication BLOCKED_FOR_PUBLICATION). Evidence: run `20261230T195739Z/STAGE_06…STAGE_13/`. Remaining: owner decisions → frozen exact-HEAD execution.
- G-007 (Stage 14): verdict remains BLOCKED. Evidence: `20261230T195739Z/FINAL_D1_REPORT.md` + `STAGE_14/`. Heads unchanged (`409a5fcf…`, `ee3e1314…`); previous manifest 18/18 OK.

## Continuation 2026-12-30T20:00:09Z (run 20261230T200009Z, read-only)
- G-001/G-005 advanced (documentation-level): MODULE_COMPLETENESS_MATRIX.json + OVERLAP_MATRIX.json + INTEGRATION_DECISION.md + PR40_DELTA.md produced under CONTINUATION/. Decisions: #40 REWORK priority-1; #45 BLOCKED (dirty); #46/#47 EXCLUDE; #38/#39/#41/#43/#44 DEFER; typo-path 4 files BLOCKED. Gate 1/5 remain BLOCKED pending owner decisions. Evidence: `20261230T200009Z/CONTINUATION/`.

## Execution (read-only perimeter) 2026-12-30T20:03:07Z (run 20261230T200307Z)
- PR40 patch line-analysis, broker-spec content review, CI exact commands, migration inventory → `20261230T200307Z/EXECUTION_READONLY/`. Stage 7 BLOCKED refined (dated artifacts exist; instantaneous +2h only, sessions MQL5-only). Gates unchanged BLOCKED.

## Full execution turn 2026-12-30T20:06:20Z (run 20261230T200620Z/FULL_EXECUTION)
- Candidate targeted pytest (9 files) exit 0; worker collection ERROR exit 2 = DEF-EXEC-01 (PROCESS_INFORMATION Windows-guarded, launcher imports unconditionally); candidate compileall exit 0; mainline copy unittest 120 ran errors=2 exit 1. All in /tmp scratch; repo untouched. Stages 0–14 dispositioned in FINDINGS.md; D1 remains BLOCKED pending owner canonical decisions + Windows/3.11.8 exact-head + Trusted Inspector + publication.

## Owner-confirmed execution 2026-12-30T20:08:01Z (run 20261230T200801Z/OWNER_CONFIRMED)
- Owner «تایید میکنم» recorded: canonical SHA 409a5fcf… confirmed. PR40 3-file delta applied+tested in scratch (exit2 collection ERROR = DEF-EXEC-01); prototype stub patch proposed (def_exec_01_proposed.patch) → 10-file suite exit 0. Typo disposition delegated w/o option. Freeze-branch/push impossible in fixed session branch; Windows exact-head + Inspector + publication still BLOCKED.

## Same-repo replacement 2026-12-30T20:12:06Z (run 20261230T201206Z/REPO_REPLACEMENT)
- Owner typo response «اصلاح عا را روی عمون مخزن جایگزین کن» → correct-path Guardian subtree (409a5fcf…, 472 files) materialized in working tree; typo path excluded. PR40 proven already-integrated (no wholesale load). DEF-EXEC-01 stub applied. Repo targeted tests exit 0. NOT committed/pushed yet.

## Repo run 2026-12-30T20:14:22Z (run 20261230T201422Z/REPO_RUN)
- Guardian project executed on repo working tree: full pytest suite exit 0 (1265 passed/2 skipped/0 failed), compileall exit 0, phase12_gate exit 2 BLOCKED (6 blockers), preflight exit 1 (terminal_exe FAIL on Linux, no MT5). Not committed/pushed.

## Registration 20261230T201629Z (run 20261230T201629Z/POST_PUSH)
- Commit1 9cf650f35c3de1811b7f75710986b33d8040d9c8 (659 files) pushed to arena/0facbec5-ketabkhane-ai-xauusd; ls-remote + API recovery verified exact match. This verification bundle follows in commit2. D1 remains BLOCKED (Windows exact-head, Trusted Inspector, canonical-line PR).

## PR created 20261230T201955Z (run 20261230T201955Z/POST_PR)
- PR #48 arena/0facbec5 → main (review only, owner-confirmed; no merge). Head ea33782 checks: run 52832051735 both jobs FAILED at "Run test suite" (root workflow/mainline); logs EOF. D1 BLOCKED remains.

## Root fix 20261230T202642Z (run 20261230T202642Z/ROOT_FIX)
- tests/test_a4_pipeline.py: synthetic deterministic data (PR#9 port), commit 6ff6b9e. Local pytest 120 passed, quality PASS 95.77%. GitHub run 52833294385 both jobs pass on PR #48; mergeState BLOCKED (reviews/owner merge authorization). D1 still BLOCKED (Windows Guardian exact-head + Inspector).

## Guardian-CI transfer 20261230T203015Z (run 20261230T203015Z/GUARDIAN_CI)
- guardian-ci.yml copied verbatim from candidate 409a5fcf (commit 4964dd0). On PR #48 head: guardian-ci runs 52833690013+52833677661 SUCCESS (windows-latest, Python 3.11.8, install+pytest+compileall steps all success); root CI 52833690092 success. PR mergeState BLOCKED by reviews/merge authorization only. Inspector harness not yet copied. D1 BLOCKED remains.

## Backtest remediation 2026-12-31 (D-071)
- G-006 / Stage 9: **IN_PROGRESS**. On PR #48 pre-remediation HEAD \`b9272dd3d8f6496ccd1a8dfae189fce67d52464f\`, reproduced two defects: entry-candle stop/target checks were skipped despite next-bar-open entry; opposite-signal/end-of-data exits recorded the entry index as the exit index.
- Remediation commit: \`ce19d27ac9fa8f93689203e8dfc7c272626882b4\` on \`arena/0facbec5-ketabkhane-ai-xauusd\`; five regression tests added.
- Evidence: \`evidence/d071_backtest_entry_bar_duration_20261231.md\`; patch SHA-256 \`b50ef87ad562bd518f3a6cd683f7f9b5c17b8d022a8056b514df657d607215f1\`.
- Scratch verification: CPython 3.13.5/Linux, focused test file **29 passed** (exit 0), compileall exit 0. Exact-head Windows/Python 3.11.8 CI, full suite, and independent review remain pending. D1 remains BLOCKED.

## Backtest gap-order remediation 2026-12-31 (D-072)
- G-006 / Stage 9: **IN_PROGRESS**. Independent review found that a take-profit opening gap could be incorrectly overridden by a later stop touch in the same candle because the resolver inspected the full stop-side range first.
- Remediation: resolve opening-gap stop first, opening-gap target second, then remaining OHLC range with conservative stop-first handling for ambiguous same-candle stop/target touches.
- Two regression tests added for long and short opening gaps through target followed by later stop-side range touches.
- Evidence: \`evidence/d072_backtest_gap_priority_20261231.md\`; patch SHA-256 \`fe9761a4ac6ed4a56c530bf5b519433ecd0fd66fbc81d148f5c1cc9a0282bbc6\`.
- Scratch verification: CPython 3.13.5/Linux, focused tests **31 passed** (exit 0), compileall exit 0. Exact-head Windows/Python 3.11.8 CI and independent review remain pending. D1 remains BLOCKED.

## D-072 PR merge-ref CI follow-up 2026-12-31 (D-073)
- PR #48 source head: \`297166a1f3c0772a20e914e820ea40740e262490\`; tested merge ref: \`1f0ce1a49856804e56afa1eabbc91b17cac15221\`.
- Guardian CI run \`52841068435\`, job \`163574572277\`: PASS, Windows Server 2025 / Python 3.11.8 x64; Tests and Compile steps success. Numeric Guardian test count NOT_VERIFIED because the retained log only emitted progress output.
- Root CI run \`52841068518\`: Python 3.10 and 3.12 each 120 passed / 0 failed / 0 errors; these are root project tests, not Guardian tests.
- Evidence: \`evidence/d073_d072_pr_merge_ci_20261231.md\`. Exact branch push run \`52841059372\` was still IN_PROGRESS; independent Inspector remains NOT_VERIFIED. D1 BLOCKED.

## D-072 exact-source-head Guardian CI follow-up 2026-12-31 (D-074)
- Exact source commit: \`297166a1f3c0772a20e914e820ea40740e262490\`.
- Guardian CI push run \`52841059372\`, job \`163574543084\`: SUCCESS on Windows Server 2025 / CPython 3.11.8 x64; Tests and Compile steps success.
- Numeric pytest summary is absent from the retained log; full-suite count NOT_VERIFIED.
- Evidence: \`evidence/d074_d072_exact_head_windows_ci_20261231.md\`. Independent Inspector remains NOT_VERIFIED; D1 remains BLOCKED.

## Broker clock DST ambiguity remediation 2026-12-31 (D-075)
- G-009 / timezone provenance: **IN_PROGRESS / BLOCKED for historical conversion completeness**. Synthetic reproduction showed the prior single-timestamp resolver silently mapped the first 03:30 occurrence at fall-back one hour late and accepted a nonexistent 03:30 server time during spring-forward.
- Remediation: enumerate winter/summer UTC candidates; accept exactly one, raise \`AmbiguousServerTimeError\` for two and \`NonexistentServerTimeError\` for zero. No sequence inference or broker model selection is claimed.
- Evidence: \`evidence/d075_broker_clock_dst_ambiguity_20261231.md\`; patch SHA-256 \`6dfaa62523d4fc7ce889dbc9ee65dd4c36e8e67258dbdea1fcd2ddf2c041c3fb\`.
- Scratch verification: CPython 3.13.5/Linux; broker clock + server time rules + time sync tests **34 passed**, compileall exit 0. Exact-head Windows/Python 3.11.8 CI and independent review pending. Timezone/data provenance and D1 remain BLOCKED.

