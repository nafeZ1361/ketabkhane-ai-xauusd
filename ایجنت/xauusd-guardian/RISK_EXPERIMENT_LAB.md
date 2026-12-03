# Modular Risk Experiment Lab — Phase 12

Status: **OFFLINE EXPERIMENT HARNESS — NOT OWNER-APPROVED — NOT AN EXECUTION AUTHORIZATION**

## Purpose

Compare four independent risk controls before combining them:

1. Equity-relative per-trade risk.
2. Fixed monetary per-trade loss ceiling.
3. Aggregate open-risk ceiling.
4. Defensive risk reduction for volatility, weak signals, drawdown, and losing streaks.

The 0.25% equity risk is the baseline comparison only. No tested value becomes active or approved through this lab.

## Current implementation boundary

The harness in `src/guardian/domain/risk/experiment.py` is pure deterministic arithmetic. It accepts completed per-trade outcomes expressed as R multiples, where R is the initial planned stop-risk amount. It has no market-data loader, account adapter, MT5 import, filesystem/network access, order interface, or execution authority.

The current EMA reference backtest exits on an opposite signal or end-of-data and does not define a stop-risk unit for each trade. Its price-unit P/L therefore cannot be treated as valid R-multiple input. A stop-defined, cost-aware backtest/export contract and validated historical dataset are prerequisites before any performance ranking. Synthetic unit fixtures test arithmetic only; they cannot identify the best risk percentage.

## Experimental matrix

### Module A — Equity percentage

Compare: 0.10%, 0.15%, 0.25%, 0.35%, 0.50%, 1.00%.

### Module B — Fixed monetary cap

Sweep a declared set of synthetic USD caps after the owner has selected the test capital basis. Keep these values explicitly experimental; do not promote an example amount to policy.

### Module C — Aggregate risk

Compare aggregate reserved-risk ceilings using all already-open/pending risk plus the candidate trade. A candidate is skipped if adding it would exceed the aggregate ceiling. Reservations are supplied as a per-decision input and must later be backed by a validated event ledger.

### Module D — Defensive reduction

Apply only downward multipliers for high volatility, weak signal confidence, drawdown, and loss streak. The defensive layer cannot raise the base percentage or either hard cap. Unknown/missing market state must be handled by the upstream fail-closed gate, not guessed here.

## Cost and adverse execution treatment

Each completed outcome supplies gross R and an explicit cost reserve in R. Gap/slippage beyond the original stop may be represented by an outcome below -1R. The experiment must stress base costs and adverse cost multipliers using evidence-based spread, commission, swap, and slippage assumptions. Do not double-count costs already included in the exported R result.

## Metrics

Report net return, maximum drawdown, profit factor, cash expectancy per accepted trade, wins/losses, rejected trades, maximum consecutive losses, and the 50%-of-initial-equity ruin boundary. The ruin boundary is a path-level flag, not a probability estimate. Probability of ruin requires a separate, pre-registered Monte Carlo/bootstrap study with a declared sample count, seed, resampling method, and confidence interval.

## Pre-registered rejection gates

A scenario is rejected if it breaches any owner-approved drawdown/loss ceiling, produces a 50% initial-equity ruin event, violates per-trade or aggregate caps, or relies on incomplete/stale/cost-free inputs. Until numeric owner limits exist, the lab reports metrics and comparative trade-offs but does not label a candidate policy PASS.

## Data and validation gates before ranking

- Historical bars and broker metadata must be source-verified, timestamp-complete, symbol/timeframe-consistent, and free of look-ahead.
- The strategy backtest must define stop placement and risk per trade before computing R.
- Include spread, commission, swap where applicable, and conservative slippage/gap stress without double-counting.
- Use chronological train / validation / untouched out-of-sample partitions; never optimize on the final holdout.
- Run walk-forward and regime-separated tests, plus Monte Carlo moving-block bootstrap for path dependence.
- Compare each module alone, all pairwise combinations where meaningful, then the full combined policy.
- Keep experiment config, input digest, code revision, seed, metrics, and rejection reasons reproducible.

## Eight-hour live window

The 8-hour window is reserved for low-load Shadow validation only after all required authorizations and technical gates exist. Shadow means market analysis and risk decisions without account-field reads and without order submission. It is not a statistically meaningful profitability sample. Stop the run on stale data, integrity failure, resource pressure, or unexpected access.

## Current status and prohibitions

- Synthetic arithmetic tests only; no real historical risk ranking yet.
- 0.25% remains a comparison baseline, not an approved active value.
- A-04 remains ungranted; account financial reads remain prohibited.
- DEMO execution remains unauthorized; no orders may be submitted.
- LIVE and CONTEST remain forbidden.
- Phase 13 remains blocked until Phase 12 is independently accepted.


## Experimental stop-defined backtest (added after the initial lab)

A separate offline engine, `src/guardian/domain/backtest_stops.py`, now provides an experimental EMA-cross replay with an ATR-SMA stop. It emits each completed trade as gross R, cost R, and net R so the modular risk lab can consume the same outcomes. The reference `backtest.py` remains unchanged.

The stop model is explicitly experimental:
- ATR is a simple rolling mean of true range over closed bars (not Wilder smoothing).
- The stop distance is ATR multiplied by a configurable test multiplier.
- Long stops trigger on BID lows; short stops trigger on ASK highs reconstructed from BID OHLC plus the recorded bar spread.
- Gap-through-stop exits use the worse bar open; intrabar stops use the stop level.
- Spread, two-sided slippage and round-trip commission are accounted separately.
- P/L is per one abstract price-unit position. It is not account-currency P/L, lot sizing, or evidence of expected profitability.
- OHLC bars cannot reveal the true tick path when both stop and other events occur inside one bar. Results must therefore be treated as a conservative research approximation, not broker-fill truth.

The repository currently contains synthetic test fixtures, not a validated historical XAUUSD dataset. Consequently, no candidate risk percentage can yet be ranked from market evidence. A validated, timestamped historical export with spread and cost provenance remains a hard prerequisite.
