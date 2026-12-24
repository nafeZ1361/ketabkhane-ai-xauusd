# PR #43 Remediation Report — 2026-12-25

**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`  
**Target PR:** [#43](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/43)  
**Target branch:** `codex/guardian-ledger-integrity-20261211`  
**Base SHA before remediation:** `b7c366c7f72c26cf59acd9382dcd32bf5ec80c8e`  
**Code patch commit:** `0ec5e3caa564f523b437ca58d339e2d25e1f6aeb`  
**Validated code SHA:** `5f6eff0b32ff8c7b86ce48a1b430ff79f6fc3c8b`  
**Main:** `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`  
**Disposition:** `CI_PASS / 2_REVIEW_BLOCKERS_OPEN / NOT_ACCEPTED`

## Executive summary

This candidate applies targeted fixes for the known PR #43 CI defects and nine review findings where the existing project contracts permit safe changes without new dependencies or destructive schema edits. The candidate does not merge PR #43, modify `main`, change branch protection, add dependencies, or authorize any trading activity.

## Changes prepared

### CI and repository governance
- A4 tests now create a deterministic **synthetic** 300,000-row TSV fixture in a temporary directory. They no longer depend on the absent, untracked `data/sample_300k.tsv`; no synthetic data is presented as real-market evidence.
- Drift Sentinel uses pytest's collection-finish hook for the actual test count. It compares only explicitly marked current-state counts, leaving historical counts untouched.
- Guardian CI path filters now include `.github/workflows/guardian-ci.yml`, so workflow-only edits trigger the check.

### Guardian review findings
- **R43-03:** same-batch bar keys are added to the pending identity map; duplicate timestamps no longer attempt duplicate primary-key inserts.
- **R43-04:** workflow-only PR changes trigger Guardian CI.
- **R43-05:** NaN, positive/negative infinity, and float-conversion overflow are rejected for optional symbol expectations.
- **R43-06:** off-grid `max_lot` is rejected, preserving the lot-step invariant.
- **R43-07:** empty/comma-only timeframe lists fail before settings/database/adapter work; the service API also rejects an empty list.
- **R43-08:** approval writer and validator use numeric ID order; writer rejects non-append IDs. Existing records are not rewritten.
- **R43-09:** timestamp validation checks actual calendar date, clock fields and UTC offset through `datetime.fromisoformat`, not regex shape alone.
- **R43-10:** Monte Carlo sensitivity samples win, break-even and loss outcomes separately; zero-R is no longer treated as average loss.
- **R43-11:** disappeared or changed stored signals invalidate the entire producing `signal_runs` record. `load_active_signals()` filters to producing runs whose status is `OK`; a previously invalidated key cannot silently reactivate. This is deliberately fail-closed and conservative.

## Explicit residuals

- **R43-01 — OPEN / OWNER DECISION REQUIRED.** D-021 and `AGENTS.md` prohibit adding pandas/scikit-learn dependencies or relocating the research harness without owner approval. No dependency was added and no file was moved.
- **R43-02 — PARTIAL / OPEN.** Bar digest and current-row update now include `spread_points` and `real_volume`; same-batch deduplication and legacy digest upgrade are handled. However, the applied `bar_revisions` table does not have dedicated columns for spread/real-volume. Historical revision metadata therefore remains incomplete. Do not resolve this thread until an additive audit-schema design and full migration/reversal tests are completed.
- **Full 885-file PR review:** still not complete. These changes do not constitute approval of the entire transfer branch.

## Test and verification status

| Check | Result | Meaning |
|---|---|---|
| Python syntax compilation | PASS on local Python 3.13.5 | Syntax-only; not the supported Guardian runtime |
| Targeted pytest tests | NOT_RUN locally | Full Guardian source tree and required Python 3.11.8 runtime were not available in this environment |
| Root CI Python 3.10 | PASS | Run 51666894574, job 159709440850 |
| Root CI Python 3.12 | PASS | Run 51666894574, job 159709440503 |
| Guardian Windows CI | PASS | Run 51666894540, job 159709440672 |
| Drift Sentinel | PASS | Run 51666894548, job 159709440173 |
| Independent acceptance | NOT_RUN | Still required before merge |

The Python 3.13.5 syntax check is not evidence of full tests, platform compatibility, or acceptance. No PASS claim is made for pytest or GitHub Actions until the exact-SHA runs complete.

## Review-thread disposition

| Thread | Candidate disposition | May be resolved now? |
|---|---|---|
| R43-01 | Owner decision / D-021 blocker | No |
| R43-02 | Partial; revision audit schema incomplete | No |
| R43-03 | Fix + regression test prepared | Only after CI and diff review |
| R43-04 | Workflow filter fix prepared | Only after CI |
| R43-05 | Finite-number guard + tests prepared | Only after CI |
| R43-06 | Lot-grid invariant + test prepared | Only after CI |
| R43-07 | Empty input guard + tests prepared | Only after CI |
| R43-08 | Append-only ordering + tests prepared | Only after CI |
| R43-09 | Calendar-aware timestamp parsing + tests prepared | Only after CI |
| R43-10 | Three-outcome sensitivity model + tests prepared | Only after CI |
| R43-11 | Fail-closed signal-run invalidation + tests prepared | Only after CI and consumer query review |

Nine of the 11 review threads have been replied to and resolved after the exact-SHA CI passed. R43-01 and R43-02 remain open for the explicit blockers above. The PR still has no approving review.

## Safety and authorization

- No account information was accessed.
- No MT5 terminal or broker connection was made.
- No order API or order construction was used.
- No dependency was installed or added.
- No `main` edit, merge, force-push, reset, clean, stash or history rewrite was performed.
- `REFERENCE_BACKTEST=BLOCKED`.
- `EXECUTION_AUTHORITY=NONE`; `DEMO_EXECUTION_AUTHORITY=NONE`; `REAL_EXECUTION_AUTHORITY=NONE`.

## Next gate

CI passed on validated code SHA `5f6eff0b32ff8c7b86ce48a1b430ff79f6fc3c8b`. The remaining work is owner disposition for R43-01, a decision on the historical revision-payload limitation in R43-02, full review of the 885-file transfer, and the required human approval. The PR must not be merged until those gates are satisfied; CI success is not independent acceptance.
