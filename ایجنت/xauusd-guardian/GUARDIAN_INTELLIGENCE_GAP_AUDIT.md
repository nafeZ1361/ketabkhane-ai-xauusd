# Guardian Intelligence Capability Gap Audit

Status: **CODE-AND-DOCUMENT REVIEW — DESIGN FINDINGS ONLY**
Audit baseline: `8ba6a3a631003ec7e7bdba018f3a8f72dc36f117`; offline account-contract follow-up added through `441833fd53ae56d4c796cf2d4798d600c175ffeb`
Branch: `work/guardian-phase12-prep-20261202`
Scope: Guardian subtree plus the repository-level research/ML package. No broker connection, account financial read, order construction, order submission, or execution was performed.

## Executive result

The repository already contains meaningful foundations: read-only market-data adapters, data-quality checks, broker-clock handling, a session calendar, risk sizing, a kill switch/firewall, backtesting, leakage tests, market-regime classification, indicator research, and a trade-feedback prototype.

However, these capabilities are **not yet one integrated, production-governed decision system**. The largest gaps are:
1. no authorized broker account snapshot/history pipeline; an offline synthetic contract now validates Balance, Equity, positions, pending orders, closed deals, cash flows, daily P/L, and intraday drawdown, but it does not read broker data;
2. no historical chart-similarity retrieval and outcome-analysis engine wired into Guardian;
3. no broker-verified Asia/London/New York session model and session-conditioned outcome statistics;
4. research ML and adaptive feedback are separate from Guardian and lack a complete model-promotion/rollback gate;
5. no complete per-decision evidence bundle tying account snapshot, market data, features, similar cases, model versions, costs, risk decision, and eventual outcome together.

These gaps do not justify enabling trading. They justify a controlled, offline-first implementation plan.

## Capability inventory

| Capability | Repository evidence | Audit status | Finding |
|---|---|---|---|
| Account identity and environment | `src/guardian/adapters/mt5_readonly.py` | Implemented, limited | Reads identity fields only; deliberately excludes Balance, Equity, margin, and profit. |
| Balance / Equity / cash-flow history | `scripts/phase12_account_snapshot_contract.py`; `tests/unit/test_phase12_account_snapshot_contract.py`; `src/guardian/adapters/mt5_readonly.py` | Offline synthetic contract implemented; broker integration prohibited / missing | Synthetic-only contract validates account scope, Balance/Equity reconciliation, open and pending exposure, complete deal/cash-flow history, cash-flow-neutral daily P/L, and cash-flow-adjusted intraday drawdown. It returns REVIEW_ONLY or DENY. No broker account financial reads until valid A-04. |
| Capital allocation | `CAPITAL_MANAGEMENT_ARCHITECTURE.md`; `scripts/phase12_capital_management.py` | Partial | Allocation/reservation concept and offline calculator exist. Full durable production ledger and owner-approved policy remain incomplete. |
| Exposure and reconciliation | Phase 12 exposure reconciliation/event-ledger scripts and tests | Partial / offline | Engineering controls exist; live broker reconciliation remains unauthorized and unimplemented. Verify pending orders, partial fills, duplicates, restart recovery, and closed-deal reconciliation before any future adapter. |
| Risk sizing | `src/guardian/domain/risk/sizing.py`; Phase 12 risk contract | Implemented foundation | Decimal sizing and round-down behavior exist. The current sizing function accepts Equity from its caller; it does not fetch or authorize the account value. Production numeric limits remain unapproved. |
| Market data quality | `src/guardian/domain/market/quality.py`; market adapter/service tests | Implemented foundation | OHLC validity, duplicates, ordering, gaps, stale feed, and tick checks exist. Add explicit cross-timeframe consistency and event-time availability checks to the decision contract. |
| Broker clock and symbol economics | `broker_clock.py`, `mt5_market.py`, `mt5_readonly.py` | Implemented foundation | Clock and symbol specifications are read-only. Add strict validation/versioning of tick value, contract size, volume step, stop/freeze levels, and account-currency conversion assumptions at decision time. |
| Session calendar | `src/guardian/domain/market/session.py` | Partial | Current calendar models CME-style gold trading hours in New York time. It does not by itself establish the broker's exact XAUUSD trading schedule or provide Asia/London/New York session-conditioned strategy statistics. |
| Candlestick and indicator analysis | Repository-level `src/xauusd_research/indicators/`; evidence in `docs/evidence/tv_indicators_ml_feedback.md` | Research exists; Guardian integration not established | Several indicators and structure features are documented in the research package. No evidence in the reviewed Guardian tree establishes a governed end-to-end integration into its decision engine. |
| Historical similar-chart retrieval | No dedicated similarity retrieval module found in the reviewed Guardian tree | Missing | Build a time-safe feature store and nearest-neighbour/cluster retrieval with explicit similarity dimensions and minimum sample rules. |
| Market regime classification | Repository-level `src/xauusd_research/ml_engine/regime_tree.py` | Research prototype | Current classifier is a hand-coded threshold decision tree, not a trained/validated ML model. Its confidence values must not be interpreted as calibrated probabilities. |
| ML trade feedback | Repository-level `src/xauusd_research/ml_engine/feedback_loop.py` | Prototype; unsafe for automatic production promotion | It changes in-memory parameters from diagnosis frequencies. These changes must remain research recommendations until an immutable candidate, walk-forward validation, independent review, approval, and rollback process passes. |
| Backtesting and leakage controls | Guardian backtest plus repository-level research edge and `test_stageB_leakage.py` | Foundation exists | Purge/embargo tests exist. Extend coverage to feature timestamps, candle-close availability, overlapping labels, parameter search, multiple testing, and exact reproducibility. |
| Costs and execution realism | Backtest specification includes slippage and commission; market adapter exposes spread | Partial | Integrate spread, commission, slippage, swap/financing, gaps, rejected/partial fills, and conservative fill assumptions into one cost model. |
| News/event risk | No integrated event-calendar guard identified in reviewed Guardian modules | Missing / not evidenced | Add a timestamped, source-attributed economic-event feed with stale-feed denial and configurable blackout rules; never infer event data. |
| Correlation/concentration | Capital design mentions concentration; no complete live exposure implementation established | Partial / missing | Aggregate correlated XAUUSD exposures and shared USD/risk drivers; count open and pending exposure together. |
| Independent safety | Firewall, kill switch, worker supervision, execution-disabled tests | Implemented foundation | Preserve independent fail-closed controls. The analysis/ML engine must never override authorization, risk, or kill-switch denials. |
| Decision evidence and learning memory | Audit trail, feedback ledger, reporting foundations | Partial | Add one immutable decision record linking data snapshot hashes, timestamps, account scope, feature set, retrieved historical cases, model versions, costs, risk limits, final decision, and later outcome. |

## Follow-up implementation completed after the audit baseline

The new `scripts/phase12_account_snapshot_contract.py` and its unit tests implement a **synthetic-only** account snapshot contract. It validates account/server/DEMO scope, currency, freshness, history completeness, Balance-to-Equity reconciliation, duplicate IDs, open-position risk, pending-order risk, closed-deal costs, and separately identified deposits/withdrawals.

Daily trading P/L is calculated from day-start Equity, adjusted for deposits, withdrawals, and non-trading equity adjustments. A separate cash-flow-adjusted peak-to-current intraday drawdown is reported. Closed-deal net outcome and current floating P/L remain separate diagnostic measures and are not incorrectly added to derive daily P/L.

This is not an MT5 account reader. All valid results are `REVIEW_ONLY`; malformed, stale, incomplete, mismatched, or inconsistent inputs return `DENY`. A-04 remains NOT GRANTED, and account financial reads remain PROHIBITED.

## Critical design findings

### A. Separate account snapshots from trading permission

When owner authorization is eventually granted, a read-only account snapshot must be collected before every analysis cycle and revalidated immediately before any proposed order. The snapshot contract must include:
- account/environment identity and currency;
- Balance and Equity with source timestamp and freshness;
- open positions and pending orders;
- closed deals and all associated costs;
- deposits and withdrawals as separate cash-flow events;
- reconciliation watermark, completeness, and source provenance.

A missing, stale, contradictory, incomplete, or wrong-account snapshot must return DENY. Reading account values is still prohibited until valid A-04 and any required separate authorization exist. This audit does not grant that permission.

### B. Historical similarity must be time-safe and explainable

Each historical case must be represented using features available at that historical decision time only. Similarity should consider, at minimum:
- multi-timeframe trend and market structure;
- volatility level and volatility regime;
- candle sequence and pattern context;
- session and time-of-day;
- spread/cost conditions;
- distance to support/resistance and recent range;
- relevant event/news state, if a verified source is available.

For each retrieved case, store the match score, feature version, decision timestamp, subsequent price path, maximum favourable/adverse excursion, and net outcome after costs. Do not treat a visual resemblance score as a probability of success. Enforce minimum sample counts and report the distribution and uncertainty, not just the average.

### C. Session model must be broker-verified

Keep exchange calendar logic separate from trading-session labels. Asia, London, New York, overlap, rollover, holidays, early closes, and daylight-saving transitions must be computed from timezone-aware rules. Validate the actual XAUUSD symbol schedule against the configured broker/server and observed market availability. The current CME-style calendar is not sufficient evidence of the Aron Markets MT5 CFD schedule.

### D. ML must be advisory until independently promoted

Research models may produce candidate signals, regime labels, and uncertainty estimates. They must not change production risk limits or promote themselves. Require:
1. immutable training-data and feature manifests;
2. chronological train/validation/test separation and walk-forward evaluation;
3. leakage and survivorship checks;
4. transaction-cost-aware baselines;
5. calibration and confidence-interval reporting;
6. performance segmented by regime, session, and volatility;
7. drift and degradation monitoring;
8. independent model review and explicit version promotion;
9. shadow/DEMO evaluation under separate authorization;
10. immediate rollback to a known-good model and a safe no-trade state.

The current `AdaptiveFeedbackLoop` should be treated as a research diagnostic prototype. Its automatic parameter mutation must not be connected to production sizing or execution.

### E. Daily loss policy must define its accounting basis

The owner's example of a daily loss ceiling requires a precise contract before coding:
- realized P/L from closed trades;
- unrealized P/L from open trades;
- commissions, swaps, and other costs;
- deposits/withdrawals excluded from trading P/L;
- timezone and daily reset boundary;
- whether a positive day can only tighten future risk (recommended), never enlarge the approved hard loss cap;
- behavior after reaching the cap and treatment of already-open positions.

A daily stop on new entries does not automatically close existing positions. Any position-close behavior is a separate execution permission and safety policy.

## Implementation order

| Order | Work package | Exit evidence |
|---:|---|---|
| 0 | Preserve current authorization boundary and freeze baseline | No account financial reads, no order path, no execution; exact revision recorded |
| 1 | Close the account/capital data contract on synthetic fixtures only | Unit tests for Balance/Equity distinction, cash flows, stale/wrong account, history completeness, reconciliation |
| 2 | Build historical candle feature store and similarity retrieval | Deterministic fixtures; no-lookahead tests; retrieval explanations and outcome distributions |
| 3 | Integrate candle/structure analysis and multi-timeframe context | Closed-candle-only tests, alignment tests, pattern-context tests |
| 4 | Broker-verified session and event calendar | DST, holidays, rollover, broker schedule, stale/missing event feed tests |
| 5 | Consolidated execution-cost and instrument-economics model | Spread/commission/slippage/swap/gap and symbol-spec mutation tests |
| 6 | ML validation, calibration, drift, and model registry | Walk-forward, purge/embargo, calibration, drift, version pinning, rollback tests |
| 7 | Immutable decision journal and performance analytics | Reproducible replay from stored inputs; net-of-cost metrics and segmented reports |
| 8 | Independent adversarial inspection | PASS on exact frozen revision; all critical denial mutations detected |

## Non-negotiable acceptance rules

- Every proposed trade begins with a fresh, correctly scoped account and market snapshot once reads are authorized.
- Account-read authorization and order-execution authorization are separate grants.
- DEMO and LIVE are separate environments; the current project remains DEMO-only and no execution is authorized.
- No numeric risk value is inferred from the current DEMO balance of $3,000 or a possible future REAL balance of $100.
- Owner allocation is not a loss allowance.
- Positive daily P/L never increases an approved hard loss cap.
- Open positions and pending orders count toward aggregate exposure.
- Stop-loss price is not a guaranteed fill price.
- A model cannot override hard risk, data-quality, authorization, or safety guards.
- No self-training or self-promotion into the operational model.
- No-lookahead and deterministic replay are mandatory.
- If evidence is incomplete or conflicting, the correct decision is NO TRADE.

## Authorization boundary (unchanged)

- A-04: NOT GRANTED.
- Account Balance/Equity/profit/margin reads: PROHIBITED until valid authorization.
- Numeric hybrid risk policy and Guardian allocation: NOT APPROVED.
- DEMO execution: NOT AUTHORIZED.
- LIVE and CONTEST: FORBIDDEN.
- Phase 13 remains gated on formal Phase 12 acceptance.


### F. Track daily loss and intraday drawdown as two different controls

The daily policy should not collapse all performance into one net-P/L number. Maintain at least two independent measurements:
- **Day-start loss budget:** net trading P/L since the configured session-day boundary, with deposits and withdrawals excluded and trading costs included.
- **Intraday peak-to-trough drawdown:** decline from the day's high-water equity/P&L point, including authorized floating P/L when available.

Also retain realized and unrealized components separately. A profitable morning followed by a material retracement can still require stricter entries even while net daily P/L remains positive. Positive P/L may tighten or preserve risk; it must never enlarge an approved hard loss ceiling. Define whether a daily stop blocks only new entries or invokes a separately authorized position-management action. The default on reaching a stop is to block new entries and preserve existing positions under their already-authorized protection policy; do not silently close or modify orders.
