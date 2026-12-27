# 01 — Repository Forensic Audit

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- Branch: `arena/5ff2f2d8-ketabkhane-ai-xauusd`
- Starting commit: `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`
- Verdict: `PASS_WITH_BLOCKERS`
- PR: https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/46

## Inventory and architecture

The active implementation on this branch is the root `src/xauusd_research/` package, not a newly created parallel project. `validation/`, `scripts/`, `tests/`, `config/`, and `docs/` are the supporting research/governance layers. `legacy/source/` is quarantined and was not executed or edited. The nested `ایجنت/xauusd-guardian/` directory originally contained only `PHASE6_PLAN.md`; this delivery adds evidence there, not a second implementation.

Dependency graph: `schema/timezones -> validation -> strategies -> backtest/stream -> report/CLI -> UI`; `costs` is an input to both engines. `ml_engine`, `indicators`, `meta_labeling`, and `fracdiff` are advisory research components. `validation/splits` and `validation/ledger` are independent validation infrastructure. No MT5/broker client is active.

Open PR #44 was inspected read-only. Its head (`ac171e3cd6712ec4eb03e335630f6de3094b65a8`) contains newer work not present in this branch. It was not merged, checked out, or overwritten.

## Findings and disposition

| ID | Severity | Finding / reproduction | Disposition |
|---|---|---|---|
| F-01 | High | Clean checkout errors because A4 tests require absent `data/sample_300k.tsv` and write tracked ledger state. Baseline: 120 tests, 2 errors. | FIXED: committed fixture + temporary ledger; regression tests pass. |
| F-02 | High | Short rows were dropped, long rows accepted, duplicate normalized headers and NaN/Infinity could pass. | FIXED: fail-closed schema and finite validation; adversarial tests pass. |
| F-03 | High | Supertrend warm-up and FracDiff window depended on future/total data. Prefix tests failed before the fix. | FIXED: causal warm-up/window; prefix stability tests pass. |
| F-04 | Medium | Rounded trade PnL and equity could diverge; reports could emit non-standard Infinity. | FIXED: shared rounded PnL and strict JSON; parity/JSON tests pass. |
| F-05 | Critical | Ledger accepted a tampered chain and concurrent writers corrupted `prev_hash` links. | FIXED on Linux: verification + OS lock; tamper, thread, and multiprocess tests pass. Windows lock path NOT_RUN. |
| F-06 | High | UI lacked Host/content-type enforcement, HTML escaping, strict trend types, and run bounds. | FIXED: focused HTTP/unit adversarial tests pass. |
| F-07 | Medium | Coverage omitted subpackages. | FIXED: recursive inventory; honest coverage is 86.55%, not the former inflated value. |
| F-08 | High | `validation/gates.sha256` and preregistration sidecar do not match their data files. | BLOCKED: owner DEC and controlled re-pin required; no historical pin was changed. |
| F-09 | High | Guardian/Phase 6 implementation and Phase 5 acceptance are absent from this snapshot. | BLOCKED: owner must supply/identify the accepted snapshot; no safety PASS claimed. |
| F-10 | High | Real XAUUSD dataset, provenance, and authoritative broker timezone evidence are absent. | BLOCKED: `TIMEZONE_STATE=UNVERIFIED`, `REFERENCE_BACKTEST=BLOCKED`. |
| F-11 | High | Full trained ML pipeline and independent OOS evidence are absent. | BLOCKED/PARTIAL: causal fixes delivered; no model acceptance claimed. |
| F-12 | High | Final delivery-SHA CI and Windows matrix have not completed. | BLOCKED: exact final SHA/run must be recorded after the evidence commit. |
| F-13 | Medium | Quality/CI evidence could ignore skips; the old quickstart reported zero trades as “ZERO errors”; direct no-install unittest/UI commands lacked the `src` path. | FIXED LOCALLY in `3058c17`: skip-free gates, honest synthetic quickstart, and corrected invocation guidance. Final-SHA CI remains separate. |

## Verification artifacts

`verification/results.json` and the adjacent logs contain exact commands and exit codes for the implementation commit. Historical evidence, preregistration content, error ledgers, and SHA-256 records were not rewritten.
