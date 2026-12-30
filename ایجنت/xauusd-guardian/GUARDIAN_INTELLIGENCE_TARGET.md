# Guardian Intelligence Target — Product Goal and Acceptance Direction

Status: **OWNER-DIRECTED PRODUCT GOAL — DESIGN REQUIREMENTS; NOT AN EXECUTION AUTHORIZATION**

This document records the intended long-term goal of XAUUSD Guardian. It is the product target for future gap analysis and phased engineering. It does not claim that every capability is implemented, accepted, profitable, or authorized for account access or trading.

## 1. Product mission

Guardian is a complete, evidence-driven XAUUSD analysis, capital/risk-control, decision-support and (only after separate authorization) DEMO execution system. It must not be merely a chart-pattern predictor. Before any proposed trade, it should explain the evidence, comparable historical cases, uncertainty, costs, account-specific risk and reasons to trade or abstain.

Capital protection and data integrity take precedence over trade frequency or profit. "NO TRADE" is a valid and preferred output whenever evidence or authorization is insufficient.

## 2. Account identity and dynamic capital — mandatory separation

The owner described a DEMO account of approximately **USD 3,000** and a REAL account of approximately **USD 100** as examples/currently reported amounts. These are not permanent balances, approved risk budgets, hard-coded defaults, or authorization to read either account. Account currency has been owner-confirmed as **USD**.

Requirements:

- Identify the active account and environment explicitly before using any account-derived value: DEMO and REAL must be separate identities and separate policy scopes.
- Never infer REAL capital from DEMO capital, or use one account's Balance, Equity, history, open risk, pending orders or policy for the other.
- Balances change with trading, deposits and withdrawals. Do not treat 3,000 USD or 100 USD as fixed reference capital.
- When and only when a valid authenticated authorization permits the read, obtain a fresh, complete snapshot for the active account and decision. Keep Balance and Equity distinct.
- Reconcile open positions, pending orders, closed deals, commissions, swaps, fees, deposits and withdrawals. Cash flows must not be misclassified as trading P/L.
- Guardian allocation is a separate owner-defined policy value; it is not automatically the account Balance or Equity.
- Missing, stale, partial, duplicated, mismatched, unauthenticated or unreconciled account data means DENY new entries.
- Read-only permission, risk-policy approval and order-execution permission are three separate authorities.

Current boundary: formal authenticated A-04 is absent. Therefore account financial reads remain prohibited. The examples above do not grant A-04.

## 3. Capital, exposure and adaptive risk controls

Use the selected hybrid risk design: the effective per-trade monetary ceiling is the lower of the approved equity-relative budget and the separately approved fixed monetary cap. All amounts use the exact account currency; no implicit FX conversion.

The risk engine must account for:

- Planned stop loss plus spread, gap, slippage, commission and swap/financing reserves.
- Existing open-position risk and the risk of every pending order if filled.
- Correlated/concentrated exposure; multiple XAUUSD positions are not automatically independent risks.
- Per-trade, cumulative-window and daily loss ceilings, each separately approved.
- Position/lot ceiling, stop-distance ceiling, maximum concurrent positions, spread ceiling and broker metadata/snapshot freshness.
- Daily realized net trading P/L, floating P/L and cash flows without double-counting carried positions.
- Profits never increase hard loss limits. After gains, preserve gains and do not increase limits; after losses, tighten entry and sizing criteria; at the approved daily stop, deny new entries.
- Missing or invalid inputs always fail closed. No synthetic-test value or historical config becomes a production limit by implication.

All numerical limits remain unset until explicitly approved. The 0.25% figure remains a candidate only.

## 4. Market and broker intelligence

Before evaluating a setup, validate:

- Price, tick and candle timestamps; missing/duplicate/out-of-order bars; data freshness and source integrity.
- Exact broker/server/symbol identity and current symbol economics: contract size, tick size/value, volume min/max/step, stop/freeze levels, trading sessions and execution constraints.
- Current spread, volatility, slippage and transaction-cost conditions.
- Market regime: uptrend, downtrend, range, high volatility or abnormal conditions.
- Multiple timeframes, including alignment/conflict between short- and higher-timeframe structure.
- Candle patterns in context: location, preceding movement, trend, support/resistance, volatility, volume/tick activity and session.
- Asia, London and New York sessions, overlaps, holidays and daylight-saving transitions using verified market/broker time.
- Relevant economic news and event risk. If reliable news/event data is unavailable or conditions exceed approved limits, abstain.

No stale hard-coded broker specification may silently drive sizing or execution.

## 5. Historical similarity and evidence retrieval

Build a historical market-case store and similarity engine. For each current setup:

1. Capture only features available at the decision timestamp.
2. Retrieve comparable historical situations using market regime, volatility, session, timeframe, structure, candle context and other validated features.
3. Report sample count, similarity method, outcomes, adverse/favourable excursion, holding horizon, costs and uncertainty.
4. Separate in-sample, validation, out-of-sample and walk-forward results.
5. Reject weak comparisons, too-small samples, distribution shifts and evidence with leakage.
6. Record the evidence and version of the retrieval method used for each decision.

Visual resemblance alone is not sufficient evidence.

## 6. Machine learning and model governance

Potential models include XGBoost/LightGBM, Random Forest, clustering/regime discovery, anomaly detection, calibrated probability models and sequence/time-series models, selected only when justified by data and resource constraints.

Requirements:

- Each model has a defined task; no model independently issues an order.
- Combine model outputs with deterministic strategy, risk and safety rules.
- Measure calibration, precision/recall where appropriate, baseline comparisons, sample size, uncertainty and performance by regime/session.
- Detect out-of-distribution inputs, concept drift and model degradation.
- Allow abstention when confidence, data quality or sample support is insufficient.
- Version datasets, features, model artifacts, parameters and evaluation reports.
- No model update enters operational use without reproducible offline evaluation, leakage checks, out-of-sample and walk-forward tests, controlled DEMO evaluation when separately authorized, and independent approval.

## 7. Experience and learning memory

Maintain three governed memory classes:

- **Episodic:** decision and trade events, context, evidence, execution/costs and outcome.
- **Semantic:** validated market facts, regime descriptions, patterns and statistical findings.
- **Procedural:** approved decision rules, risk controls, operational lessons and known failure modes.

For every completed trade or abstention, retain the rationale and outcome needed to evaluate decisions. Maintain an error registry with root cause, severity, affected component, corrective action and regression test. New experience is not automatically a new rule: it must be validated before changing operational behaviour.

## 8. Independent safety and operational protection

A deterministic safety layer must remain independent of ML and strategy components. It must:

- Block entries when account, market, broker, risk, authorization or reconciliation state is unknown or invalid.
- Prevent duplicate submissions and unsafe retries; treat uncertain order state as a stop condition.
- Detect stale prices, abnormal spread/volatility, disconnection and inconsistent broker responses.
- Provide an independently enforced kill switch and require cause resolution before reactivation.
- Keep read-only account access separate from order construction/submission.
- Never add LIVE or CONTEST trading capability. Existing DEMO-only constraints remain in force.

## 9. Performance, testing and audit

Measure more than net profit:

- Net results after all costs, drawdown, profit factor, expectancy, win/loss distribution and tail losses.
- Performance by strategy, pattern, regime, timeframe and session.
- Expected-versus-realized slippage and transaction costs.
- Model calibration, drift, abstention rate and sample coverage.
- Data quality, reconciliation exceptions, risk denials and safety events.

Test normal, boundary, adversarial and failure conditions: network/terminal loss, stale or contradictory data, sudden equity/cash-flow change, spread expansion, price gaps, duplicate orders, unknown order state, pending-order exposure and corrupted history. Use deterministic synthetic fixtures for offline tests; do not connect to real accounts to fabricate test evidence.

Backtests must prevent look-ahead and survivorship leakage, use chronological splits, walk-forward validation and purging/embargo where overlapping labels require it. Preserve immutable, hash-verified evidence and require an independent Inspector on the exact frozen revision.

## 10. Decision report contract

For every evaluated opportunity, Guardian should produce one of:

- **DENY / NO TRADE** — missing permission, bad data, excessive risk, abnormal market, insufficient evidence or model uncertainty.
- **REVIEW_ONLY** — analysis is complete but execution is not authorized.
- **DEMO-ELIGIBLE** — only if every required, separately approved DEMO authorization and independent gate is valid. This status is not available merely because technical tests pass.

The report must state account/environment identity (without exposing sensitive identifiers), data timestamp/freshness, market regime, timeframe/session, setup evidence, historical sample quality, model outputs and calibration, estimated costs, current and proposed exposure, applicable limits, uncertainty, decision and machine-verifiable reasons.

## 11. Delivery order and gates

1. Finish Phase 12 authorization/evidence closure without weakening its gates.
2. Perform a code-to-target gap audit: implemented, partial, missing, unsafe or unverified.
3. Complete account identity/snapshot and capital/risk controls only behind valid authorization; keep synthetic offline tests separate.
4. Complete independent safety, exposure reconciliation, broker economics and transaction-cost controls.
5. Build validated historical data, similarity retrieval, session/multi-timeframe/news context.
6. Add model governance, calibration, regime/drift detection and controlled learning memory.
7. Run chronological backtests, adversarial/failure tests, independent inspection and controlled DEMO validation only after its separate authorization.
8. Consider any later phase only after its predecessor is formally accepted.

Phase 13 / Brain2 and any ML expansion remain gated by formal Phase 12 acceptance. This target does not bypass that gate.

## 12. Current authorization facts

- Account currency: **USD — owner-confirmed**.
- DEMO amount described by owner: approximately **USD 3,000**; dynamic, illustrative/currently reported, not a fixed budget.
- REAL amount described by owner: approximately **USD 100**; dynamic, illustrative/currently reported, not a fixed budget.
- A-04 authenticated account-read authorization: **ABSENT**.
- Fixed per-trade loss, cumulative loss, daily loss, maximum lots, stop distance, reserves and concurrency: **NOT APPROVED / UNSET**.
- 0.25% equity risk: **CANDIDATE ONLY — NOT APPROVED**.
- DEMO execution: **NOT AUTHORIZED**.
- LIVE / CONTEST: **FORBIDDEN**.

This document is the target for future gap analysis and implementation planning, not an approval record or trading instruction.
