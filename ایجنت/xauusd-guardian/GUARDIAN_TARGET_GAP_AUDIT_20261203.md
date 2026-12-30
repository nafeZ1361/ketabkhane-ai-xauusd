# Guardian Target Gap Audit — 2026-12-03

Status: **INITIAL STATIC CODE-TO-TARGET AUDIT — NOT AN INDEPENDENT ACCEPTANCE**

Baseline: current Phase 12 PR branch after the Guardian Intelligence Target was recorded.  
Target: `GUARDIAN_INTELLIGENCE_TARGET.md`  
Scope: Guardian runtime, Phase 12 contracts, and repository-level research modules.  
Safety: no broker connection, account financial read, order construction/submission, or execution was performed for this audit.

## Executive result

The repository has useful foundations, but it does not yet meet the complete Guardian Intelligence Target. Existing foundations must not be confused with live capability: several Phase 12 contracts are synthetic/offline only, while ML/indicator research lives outside the Guardian runtime.

The most important gaps are:

1. No authorized broker Balance/Equity/history reader. Current account snapshot and capital calculators accept synthetic fixtures only.
2. DEMO and REAL must remain separate. The current Guardian market path is configured for DEMO; no REAL trading capability is being added.
3. No historical chart-similarity retrieval engine or historical case-outcome query integrated into Guardian.
4. Guardian signal generation currently uses one EMA 20/50 strategy on M5. It does not yet combine context-aware candle patterns and multiple timeframes.
5. The Guardian session calendar models CME-style gold hours in New York time; it does not prove the broker's exact CFD session schedule or session-conditioned strategy statistics.
6. News/event risk is not integrated into Guardian.
7. ML regime and feedback prototypes exist in the separate research package, but are not calibrated, governed production models and are not integrated into Guardian's decision path.
8. Episodic/semantic/procedural learning memory and a unified per-decision evidence bundle are not complete.
9. Guardian's backtest is a deterministic research baseline, not a full account-currency execution simulator with all costs, swap, lot sizing and multi-strategy/session analytics.

## Evidence-based capability matrix

| Target capability | Current repository evidence | Status | What is still needed |
|---|---|---|---|
| DEMO/REAL identity isolation | `mt5_readonly.py:account_identity` returns trade mode, server, company and currency; `MarketDataService` expects DEMO | **Partial** | Bind every snapshot, policy, history and risk calculation to an immutable account/environment identity; explicit REAL read scope would need a separate valid authorization. Never mix accounts. |
| Dynamic Balance/Equity | `phase12_account_snapshot_contract.py` | **Offline only** | Dedicated authenticated broker read adapter after valid A-04; freshness, source provenance, exact account binding and independent tests. Current MT5 adapter explicitly does not read financial fields. |
| Deposits, withdrawals and daily P/L | Synthetic account snapshot contract | **Offline contract implemented** | Broker-history ingestion and independent reconciliation after authorization; no cash-flow misclassification or carried-position double counting. |
| Guardian capital allocation | `CAPITAL_MANAGEMENT_ARCHITECTURE.md`; `phase12_capital_management.py` | **Partial / synthetic** | Durable, owner-approved allocation ledger, account-scoped reservation lifecycle, restart recovery and reconciliation. Current calculator uses synthetic Balance and allocation, not broker Equity. |
| Hybrid per-trade risk | `phase12_risk_contract.py`; `PHASE12_HYBRID_RISK_DECISION.md` | **Offline contract implemented** | Formal approved risk record and all numeric limits; independently verified symbol economics and A-04-bound snapshot. Current output is REVIEW_ONLY or DENY, never execution permission. |
| Daily and cumulative loss controls | Phase 12 risk contract and account snapshot contract | **Offline contract implemented** | Owner-approved daily/window limits and accounting window; trusted inputs; tests against cash-flow, floating P/L and day-boundary edge cases. No limits are approved yet. |
| Conservative behaviour after losses | Risk contract's post-loss risk multiplier and minimum signal-confidence checks | **Offline contract implemented** | Approved values, integrated signal-quality evidence and full decision tests. Missing post-loss policy correctly denies. |
| Behaviour after profits | Risk ceiling does not increase because daily P/L is positive; account contract tracks intraday peak-to-current drawdown | **Partial** | Explicit approved gain-protection policy and validation that profits never enlarge hard loss limits; segmented behaviour tests. |
| Open and pending exposure | Synthetic account snapshot, exposure reconciler and event ledger | **Partial / offline** | Trusted broker provenance, pending-order reconciliation, partial-fill/netting semantics, restart continuity and full economic reconciliation. Current exposure reconciler only claims structural matching. |
| Broker symbol economics | Read-only MT5 symbol specs expose tick/contract/volume/stops/freeze fields; Phase 12 risk contract accepts verified symbol evidence | **Foundation implemented** | Independent source provenance, freshness, account-currency semantics and mutation tests for broker specification changes. |
| Market-data quality | Market quality validator, feed service, broker clock and read-only market adapter | **Foundation implemented** | Cross-timeframe consistency, event-time availability, explicit missing-data policy and decision-level snapshot binding. |
| Multi-timeframe analysis | Market adapter supports M1/M5/M15/H1/H4; signal service is fixed to M5 | **Partial** | A multi-timeframe decision contract that synchronizes closed bars and explains higher/lower timeframe agreement or conflict. |
| Candle/structure analysis | EMA 20/50 M5 Guardian strategy; separate research indicator catalog and SMC/indicator prototypes | **Partial / not integrated** | Context-aware candle/pattern engine in Guardian, with location, prior movement, regime, volatility and closed-bar tests. |
| Session analysis | `domain/market/session.py` uses CME-style gold hours and New York DST rules; separate research timezone utilities | **Partial** | Broker-verified XAUUSD CFD schedule, Asia/London/New York/overlap labels, holidays/rollover and session-specific outcome statistics. |
| News/event risk | No integrated Guardian economic calendar/event guard identified | **Missing** | Timestamped source-attributed event feed, stale-feed denial, event-impact policy and blackout tests. |
| Historical similarity retrieval | No dedicated similarity retrieval module in Guardian or research tree | **Missing** | Time-safe feature store, similarity search/cluster retrieval, minimum sample rules, comparable-case outcomes and uncertainty. |
| Market regime | `src/xauusd_research/ml_engine/regime_tree.py` | **Research prototype** | The current classifier is threshold-based, not a trained calibrated model. Validate features, thresholds, probabilities and out-of-sample performance before integration. |
| ML feedback | `src/xauusd_research/ml_engine/feedback_loop.py` | **Research prototype; not production safe** | Remove automatic parameter mutation from any operational path; add immutable model candidates, walk-forward validation, calibration, drift checks, independent promotion and rollback. |
| ML model families | No integrated XGBoost/LightGBM/Random Forest model registry or inference path in Guardian | **Missing / not evidenced** | Select models only after data-quality and baseline evidence; keep all outputs advisory and allow abstention. |
| Experience memory | Guardian audit trail and separate research JSONL feedback ledger | **Partial** | Governed episodic, semantic and procedural memory; immutable source links, retention/privacy policy, root-cause registry and validated learning promotion. |
| Independent safety | Persistent fail-safe kill switch, firewall worker isolation/supervision, execution-denial tests | **Foundation implemented** | Preserve independence from ML; add end-to-end failure tests for stale data, disconnect, duplicate/unknown order state and reactivation gates. No order path is authorized. |
| Cost model | Guardian backtest accepts spread, slippage and commission; Phase 12 risk contract accepts spread/gap/slippage and commission/swap reserve; separate research cost module includes swap | **Partial / split across components** | One verified currency-consistent cost model; mandatory swap/cost provenance; gap and partial-fill stress; integrate all costs into Guardian backtest. |
| Backtest and leakage control | Guardian M5 EMA backtest; research package has chronological/leakage test foundations | **Partial** | Full walk-forward pipeline, purging/embargo where needed, feature timestamp audits, multiple-testing controls and reproducible model comparisons. |
| Performance analytics | Backtest reports win rate, expectancy, profit factor and max drawdown; monitoring/reporting foundations exist | **Partial** | Net account-currency metrics and breakdown by strategy, pattern, regime, timeframe, session and model, once trusted execution data is authorized. |
| Decision evidence | Audit trail, monitoring reports, hashes and Phase 12 evidence manifest | **Partial** | One immutable decision record linking account/market snapshot, feature version, similar cases, model versions, costs, risk decision, uncertainty and eventual outcome. |

## Important implementation observations

### Account and capital

- The MT5 adapter's `account_identity()` reads only identity fields. Its module documentation explicitly excludes Balance, Equity, margin and profit.
- `phase12_account_snapshot_contract.py` is synthetic-only and returns REVIEW_ONLY or DENY. It does not connect to MT5.
- `phase12_capital_management.py` is synthetic-only and currently calculates a budget from synthetic Balance and owner allocation. It does not implement a production broker snapshot or full Equity-based allocation ledger.
- The owner-confirmed currency is USD. The owner-described DEMO (~USD 3,000) and REAL (~USD 100) are dynamic examples only, not fixed balances, allocations or loss budgets.
- The current A-04 proposal is limited to the requested DEMO read-only snapshot. Any REAL account read would need its own explicit authenticated scope and approval. No REAL trading path is in scope.

### Risk and daily protection

The Phase 12 offline risk contract already contains fields and checks for the hybrid equity-relative/fixed monetary cap, max lots, stop distance, gap/slippage/spread, transaction-cost reserve, daily loss stop, cumulative window loss, concurrency, and stricter post-loss risk/signal-confidence requirements. It includes open plus pending reserved risk in projected exposure. These are useful engineering foundations, but the values and owner authorizations remain unapproved. The validator returns REVIEW_ONLY or DENY.

### Strategy and market intelligence

- Guardian's production signal service accepts M5 only and delegates to `ema_cross_v1` (EMA 20/50).
- The market adapter can collect M1/M5/M15/H1/H4, but multi-timeframe fusion is not yet a Guardian decision capability.
- Research indicators, regime classification, meta-labeling and feedback exist outside the Guardian runtime. They must not be treated as integrated or production validated.
- The research regime classifier is a deterministic threshold tree. Its confidence numbers are not calibrated probabilities.
- The feedback loop mutates in-memory parameters from error frequencies; it must remain a research-only diagnostic until a governed promotion system exists.

### Safety and execution

The persistent kill switch and restricted worker/firewall are real safety foundations. Current Phase 12 and repository boundaries still prohibit account financial reads without valid A-04 and prohibit DEMO order execution until every separate authorization and independent gate is satisfied. No technical PASS may be interpreted as permission to trade.

## Priority work sequence

1. **Finish Phase 12 correctly:** resolve the current manifest/sidecar drift, obtain fresh exact-head CI and both independent Inspector PASS results, and rerun trusted attestation for the final candidate if the trusted workflow supports a new candidate dispatch. Do not claim acceptance from earlier SHA evidence.
2. **Close authorization and numeric policy:** authenticated A-04; separately approved USD fixed per-trade, cumulative and daily limits; confirm/reject 0.25%; allocation, lot/stop/cost/concurrency/freshness limits. Do not invent values.
3. **Implement and test the complete account snapshot and capital allocation path only after valid A-04**, preserving DEMO/REAL isolation and read-only boundaries.
4. **Complete broker-provenance exposure reconciliation and unified risk/cost calculations** before any execution integration.
5. **Build Guardian multi-timeframe, candle-context, broker-verified session and news/event intelligence.**
6. **Build historical case storage and similarity retrieval** with no-lookahead tests and outcome distributions.
7. **Govern ML and learning memory:** calibration, uncertainty, drift, model registry, immutable candidate evaluation, independent promotion and rollback.
8. **Expand backtesting, performance analytics and failure testing**, then require independent inspection of each frozen delivery.

Phase 13 / Brain2 and ML operational integration remain gated on formal Phase 12 acceptance. This audit is a static engineering review, not an acceptance decision or permission to access an account.


## A-04 scope-alignment defect found and corrected during this audit

The first code review found that `Mt5ReadOnlyAdapter.account_identity()` returned the account's `leverage` field even though the A-04 proposal explicitly excludes leverage settings. The field was not needed by account identity validation.

Correction on the current work branch:
- Removed the leverage field from the account-identity output.
- Added a regression test with guarded properties that raise if leverage, Balance, Equity, margin or profit are accessed.
- The identity contract now returns only trade mode, server, company and currency.

This is a source change, not merely a documentation finding. It still requires the fresh exact-head Guardian CI, Phase 11 Inspector, Phase 12 Inspector and readiness evidence runs to pass. It does not grant A-04 or enable account financial reads.
