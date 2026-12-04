# FINAL HANDOFF REPORT — XAUUSD Guardian

**Last updated:** 2026-12-04T07:58Z
**Branch:** `work/guardian-phase12-prep-20261202` (PR #26, Draft, open, unmerged)
**Commits from this session:** `900a281` (data intake + engine repair, rebased from `2e32811`),
`83aa47b` (handoff docs, rebased from `1fa1d84`), on top of `d0cd4c6`
**Author of this update:** automation agent. Every claim below is labelled verified, assumption, or
unverified — writing it down here does not promote it.

## 1. Where the project actually stands

| Area | State | Basis |
|---|---|---|
| Phases 1–11 | ACCEPTED (D-055, D-056 and earlier) | `PROJECT_STATE.md`, `DECISIONS_LOG.md` |
| Phase 12 (controlled DEMO execution) | **BLOCKED** | live gate output: `EXECUTION_AUTHORIZATION_MISSING`, `EXECUTION_AUTHORIZATION_UNUSABLE`, `ACCOUNT_DATA_AUTHORIZATION_MISSING`, `OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED`, `RISK_DATA_CONTRACT_MISSING`, `INSPECTOR_PASS_MISSING` |
| Phase 12 tooling | large expansion landed during this session from another actor (D-058 modular risk experiment, hybrid risk validator, account-snapshot contract, event ledger, capital management) | present on the branch; **not audited by this session** |
| Market data | one M1 dataset ingested, structurally validated, **timezone unverified** | this session |
| Backtest engine | three MUST_FIX defects closed; swap and cost attribution still open | this session |
| Live/DEMO trading | **never enabled** | no order path was constructed or executed in any session |

## 2. Verified this session

1. **Dataset identity.** `XAUUSD_M1_201610030100_202610092354.csv`, 214,692,947 bytes, SHA-256
   `e539f77788859c25f6d8b53606f89e7e3531af1c46ff53207d9f0831dc2acb9e`. The copy in `data/raw/` was
   proved byte-identical to the source by computing both hashes independently.
2. **Structural validation of 3,489,359 rows:** 0 parse failures, 0 duplicates, 0 out-of-order rows,
   0 OHLC violations, 0 non-positive prices, 0 negative spreads, 0 weekend bars. Reproducible with
   `scripts/validate_m1.py` (8 tests).
3. **Engine repair, additive:** ATR stop and take profit with intrabar resolution (gap fills at the bar
   open, stop wins ties), M1→M5 clock-aligned resampling with a partial/gap report, M5 alignment
   validation, and an optional contract-size/lots USD layer. With the new fields unset the engine
   reproduces the previous results byte for byte — the 24 legacy tests pass unchanged.
4. **Tests:** full Guardian suite **1062 passed / 0 failed** on the rebased tree (828 at session start);
   `compileall` exit 0; `phase12_manifest.py --check` → `OK`.

## 3. Assumptions (explicitly not verified)

| Assumption | Why it is only an assumption | What would settle it |
|---|---|---|
| Server timezone is Europe/Kyiv (EET/EEST, UTC+2/+3) | the file carries no offset, and its session clock shifts at DST weeks and at 2018-08 | the broker's symbol specification / server settings |
| Contract size is 100 oz per lot | market convention; no repository artefact states it | broker symbol specification |
| 1 point = 0.01 price unit | inferred from the 2-decimal quotes | broker tick size |
| Bar `spread` reflects a tradable spread | median 30 points but max 2,005 | broker spread statistics or tick data |

## 4. Unfinished work, in priority order

1. **Broker specification intake** — blocks every USD figure and every risk experiment.
2. **Commission unit and swap** in the engine, then a per-cost breakdown
   (`spread_cost`, `slippage_cost`, `commission_cost`, `swap_cost`).
3. **Reference backtest** on `data/processed/` — only after 1 and 2, reported as a scenario with its
   data limitations attached.
4. **Modular and combined risk experiments** — the branch now contains an experiment harness from
   another actor; it has not been reviewed here.
5. **Independent Inspector + CI on an exact SHA** — the workflow exists, has never been dispatched from
   this environment, and the gate additionally reports `OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED`.
   Verdict for both: `NOT_RUN`.

## 5. Defects known and deliberately not fixed

| Defect | Why it is still open |
|---|---|
| No swap/financing in the engine | needs the broker's swap rates; inventing them would poison every P&L |
| `commission_per_round_trip` has no declared unit | the unit belongs to the risk contract the owner has not approved |
| Spread and slippage are baked into fill prices; gross already contains them | a per-cost breakdown is a separate, reviewable change |
| `max_drawdown` is closed-trade only | equity-curve drawdown needs an intrabar equity series |
| `scripts/backtest.py` normalises any ISO offset silently | mitigated by never converting per row and by recording the timezone as unverified |

## 6. Safety position

- No MT5 connection, no broker/account access, no order construction or submission, no LIVE or DEMO
  trading was performed in this session or any earlier one.
- No approval record was created or altered; A-08 and A-09 are untouched; A-04 remains NOT GRANTED by
  this session (the owner's own later commits record their decisions, not this session's).
- No test was weakened to obtain a pass. No evidence file was overwritten.
- The 215 MB dataset is **not** committed; only its hash, metadata and validation report are.
- The branch was **rebased, never force-pushed**, when the remote advanced mid-session.

## 7. Session limit and shutdown

The mandate's nominal deadline (2026-12-04T05:33Z, from the observed start 2026-12-03T21:33Z) passed
while the agent was not running. Work stopped at the save/commit/push stage; no new feature work was
started afterwards.

**The workstation was intentionally left running.** A shutdown could not be verified as safe: the
machine hosts a second, dirty checkout this session never inspected, and shutdown is unrecoverable for
anything running outside this task. All session work is committed and pushed; see
`reports/SESSION_HANDOFF.md` §9 for the resume steps.

## 8. Next single action

Read `PROJECT_STATE.md` (the owner's `d0cd4c6` supersedes parts of this report), then obtain and record
the broker symbol specification for `XAUUSD.` — without it, no backtest result from this dataset can be
called evidence.

## 9. Related documents

- `reports/SESSION_HANDOFF.md` — resume instructions and command log
- `reports/DATA_VALIDATION_XAUUSD_M1.md` — dataset findings
- `reports/BACKTEST_ENGINE_AUDIT.md` — engine findings and repair status
- `data/metadata/xauusd_m1_2016_2026.json` — provenance record
- `evidence/phase12/risk-manifest.json`, `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md`, `RISK_MANIFEST_PHASE12.md` — Phase 12 gates

## 10. Update - broker specification (2026-12-04T09:18Z)

Verified from the running DEMO terminal (read-only, `symbol_info` only): contract size 100 oz, tick
value 1.0 USD per tick per lot, point/tick 0.01, digits 2, volume grid 0.01/10/0.01, stops level 10,
swap long -72.523 / short 22.83 with swap_mode 0, server `AronMarkets-Demo`, company Aron Markets Ltd,
account currency USD, terminal build 6230. Every value carries a source, a collection time and a state;
the sampled spread is marked UNVERIFIED because it moved 16 -> 14 points between reads.

Still UNKNOWN and blocking an evidence-grade USD backtest: commission tiers, trading sessions, and the
historical server-time rule. The seam analysis supports an EU server clock (EET/EEST) with a US-anchored
session at 99.806 % agreement over 2,576 trading days, and the live probe measures UTC+2 today, but no
broker document confirms the historical rule, so the timezone stays `PLAUSIBLE_UNVERIFIED` and UTC
conversion stays prohibited.

Phase 12 execution remains BLOCKED, unchanged by this pass. Live gate output lists six blockers:
`EXECUTION_AUTHORIZATION_MISSING`, `EXECUTION_AUTHORIZATION_UNUSABLE`,
`ACCOUNT_DATA_AUTHORIZATION_MISSING`, `OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED`,
`RISK_DATA_CONTRACT_MISSING`, `INSPECTOR_PASS_MISSING`.
Report: `reports/BROKER_SPECIFICATION_REPORT.md`.

## 11. Update - independent dataset (2026-12-04T12:40Z)

A second, independently sourced XAUUSD M1 dataset now exists, taken directly from the running DEMO
terminal rather than from any CSV: 3,234,040 bars, 2017-10-02 -> 2026-12-04 (server clock), SHA-256
`7556a810...34af`, structurally and numerically clean (0 duplicates, 0 ordering faults, 0 OHLC faults,
0 off-tick prices, 0 over-precision rows). Report: `reports/DATASET_ARONMARKETS_M1_REPORT.md`.

Two facts dominate its usability. First, the terminal has no genuine M1 before October 2017 - earlier
years return one daily aggregate per trading day - so the dataset cannot be merged with the older CSV
without inventing twelve months of bars. Second, the spread regime differs sharply (median 9 points
here vs 30 there), so a cost model built on one file cannot be transferred to the other.

Status: collection, provenance and validation **PASS**; use as an evidence-grade backtest input
**BLOCKED** on the unverified server-time rule and the still-unknown commission model. Phase 12
execution is unchanged and remains blocked.

## 12. Update - research database and reference backtest (2026-12-04T15:30Z)

A reproducible research pipeline now exists on top of the independent dataset: TSV -> SQLite (M1 3,234,040
+ M5 647,746) -> reference EMA 20/50 M5 backtest -> fixed 0.01-lot map -> commission sweep -> validation.
Every step has a documented command, and the validation artifact re-checks the source hash, row counts,
strict monotonicity, the reversibility of the UTC conversion, the M5 aggregation and cross-artifact
consistency (all six `true`).

Reference result: 12,716 trades, net 1,697.19 price units (profit factor 1.044, max drawdown 2,318.23);
at the fixed 0.01 lot the price-unit figure converts to USD one-for-one by construction. Commission moves
the net by exactly commission x 12,716 across the swept levels.

Status: **PASS** for the pipeline and artifacts, **BLOCKED for evidence-grade use** on the unverified
historical server-time rule and the unverified DEMO commission schedule. Report:
`reports/RESEARCH_REFERENCE_BACKTEST.md`.

## 13. Update - UTC-preserved rebuild (2026-12-04T17:10Z)

The research dataset has been rebuilt from the raw TSV with the source timestamps stored **exactly as
exported** - no broker offset, no DST conversion - in a new database that leaves the previous one intact
(`xauusd_research_utc_corrected.sqlite3`, 3,234,040 M1 rows, 647,746 M5 rows, DB SHA-256 `2cb882e6...`).

Every acceptance check passes: the raw TSV SHA-256 matches before and after, all 3,234,040 source
timestamps are compared one by one against the database (0 mismatches, 0 extras), both series are strictly
monotonic with unique keys, 500 sampled M5 buckets re-aggregate exactly from their M1 rows, and the
backtest and lot/commission artifacts reconcile (12,716 trades, net 1,697.19 price units, report digest
`fea9e558...`).

What has *not* changed: the broker's historical server clock remains UNVERIFIED, so anything keyed to the
broker day is provisional, and the DEMO commission schedule remains unverified, so the commission sweep
brackets rather than quotes. Phase 12 execution is untouched and still blocked.
