# PHASE 6 — Deterministic Historical Backtest

Status: **ACCEPTED — B1–B11 PASS (D-047, 2026-11-29)**. The frozen scope remains the historical acceptance contract; no additional Phase 6 scope is implied.
Authority: Owner direction in this conversation to continue Guardian through engineering completion; D-029 requires a separate registered plan for each phase. This plan does not infer a score or weight from any earlier phase.

## 1. Mission

Add a deterministic, offline, bar-based research backtest for the already accepted reference strategy `ema_cross_v1` (EMA 20/50, M5). The backtest measures the historical consequences of the existing signal contract under explicit, caller-supplied execution-cost assumptions. It is a research measurement tool, not a broker simulator or trading system.

## 2. Frozen scope

- One reference strategy only: `ema_cross_v1`, M5, exact configured symbol (default project identity `XAUUSD.`).
- Stored historical bars only; exclude every quarantined feed run.
- Pure Python / standard library implementation; `Decimal` for prices, costs, and PnL calculations.
- Deterministic sequential simulation; no network, MT5, account, order, or execution-process access.
- Read-only CLI over the existing Guardian database and reproducible JSON/Markdown report.
- Explicit input provenance: source-bar digest, strategy ID/version, complete backtest specification, code revision, result digest and assumptions.
- No changes to accepted Phase 3 strategy semantics, Phase 4 sizing, Phase 5 firewall, migrations, or existing evidence.

## 3. Frozen simulation contract

1. **Signal timing:** evaluate only closed M5 bars. A signal observed at bar close cannot fill on that same bar; the earliest fill is the next available bar's open.
2. **Position model:** at most one abstract unit position at a time; LONG or SHORT. An opposite signal closes the existing position and reverses at the next available bar open. No pyramiding, partial fills, leverage, lot sizing, or account-equity compounding.
3. **Terminal handling:** any remaining position is closed at the final available bar close and labelled `END_OF_DATA`. A signal on the final bar without a subsequent bar does not open a position.
4. **Fill prices:** MT5 rate OHLC values are treated as BID prices, consistent with the existing adapter. Require an explicit positive `point_size`; ASK = BID + (`spread_points` × `point_size`). LONG entries fill at ASK and LONG exits at BID; SHORT entries fill at BID and SHORT exits at ASK. Apply explicit non-negative `slippage_points` adversely to every fill (added to buys, subtracted from sells). Do not infer or substitute a midpoint price.
5. **Commission:** require an explicit non-negative round-trip commission in price units per abstract unit. No cost parameter may be silently defaulted to zero. Missing or invalid cost inputs block the run.
6. **P&L:** report gross and net P&L in raw price units per abstract unit. Do not label it account-currency profit, percentage return, R-multiple, or expected live result.
7. **Data integrity:** reject empty/insufficient input, wrong symbol/timeframe, non-finite or invalid OHLC, duplicate/out-of-order timestamps, negative spread, and malformed configuration. Never silently sort, repair, interpolate, or fill missing bars.
8. **Determinism:** identical ordered bars, strategy revision, and specification must produce byte-identical canonical result content and SHA-256 digest. Wall-clock generation time is excluded from the digest.
9. **No-lookahead:** prefix/truncation tests must prove that adding future bars cannot change an earlier signal, fill, or completed trade.
10. **Reporting:** include trade count, wins/losses, win rate, gross/net price-unit P&L, per-trade expectancy in price units, profit factor (explicitly undefined when gross losses are zero), and peak-to-trough drawdown in cumulative net price units. State all assumptions and limitations in every report.
11. **CLI/database:** open the database read-only, use parameterized SQL, exclude quarantined runs, and never mutate source bars or signal records.
12. **Safety:** static AST/source checks must prove no `MetaTrader5`, broker order APIs, account financial fields, network clients, or firewall execution imports/calls are introduced.

## 4. Explicit exclusions

- No parameter optimization, walk-forward tuning, ML, portfolio or multi-symbol testing.
- No stop-loss/take-profit model, risk sizing, lot economics, margin, swap, financing, or account-currency conversion.
- No synthetic ticks, intrabar path assumptions, broker order simulation, DEMO/LIVE activation, order construction/submission, or account reads.
- No profitability claim, recommendation, forecast, or guarantee. This phase evaluates one existing reference strategy only.
- No new dependency, schema migration, destructive operation, force-push, history rewrite, or PR merge.

## 5. Required deliverables

- Pure backtest domain contract/engine and explicit specification validation.
- Read-only CLI and canonical JSON/Markdown report.
- Unit, regression, property-style prefix/no-lookahead, cost, timing, reversal, end-of-data, data-integrity, determinism, and safety-boundary tests.
- Reproducible synthetic fixtures; no private/live account data.
- Raw test/compile/static-scan outputs, source and evidence SHA-256 sidecars.
- Updated `DECISIONS_LOG.md` and `PROJECT_STATE.md`.
- Independent read-only Inspector report against an exact frozen snapshot.

## 6. Acceptance gates (all mandatory)

- B1 — contract validation and fail-closed input matrix.
- B2 — closed-bar timing and next-bar-only fills.
- B3 — long/short accounting and adverse spread/slippage/commission calculations.
- B4 — reversal, final-bar signal, and end-of-data closure semantics.
- B5 — prefix/truncation no-lookahead proof.
- B6 — deterministic canonical report and recomputable SHA-256.
- B7 — read-only database access and quarantined-run exclusion.
- B8 — no prohibited broker/account/network/execution surface (AST/source scan).
- B9 — focused tests, full Guardian suite, and compileall pass with exact commands and exit codes.
- B10 — raw evidence and hashes are complete and independently reproducible.
- B11 — genuinely independent read-only Inspector PASS on the exact frozen snapshot. Developer self-review, same-identity review, or unverified claims do not count.

No acceptance is claimed until every gate is independently verified. A blocked or failed gate remains open; it is not waived by documentation.

## 7. Downstream interface

Phase 7 monitoring may consume only the backtest's validated, redacted run metadata and status; it must not turn a historical result into a live signal. Phase 8 integration remains blocked until Phase 7 acceptance. The Monte Carlo engine remains separate: this backtest does not manufacture R-multiples or invoke Monte Carlo without a separately defined, valid risk/stop model.

## 8. Safety invariant

Phase 6 is strictly offline and read-only with respect to market-data storage. It does not authorize DEMO or LIVE activity, account financial reads, credentials, order construction/submission, or any change to the Phase 5 firewall boundary.

## 9. Acceptance record — D-047 (2026-11-29)

**Status: ACCEPTED — all Phase 6 gates B1–B11 PASS.**

- Exact frozen target: `1f9db03cb157445d4567ed6fbd1ca2a40985bda0`.
- Independent workflow: `46286994967` SUCCESS; Freeze job `141421790464`; Independent Inspector job `141421887187` SUCCESS.
- Pinned Inspector harness: `659a622d7aacbaec6d4aec6a12ea87e6cbc6b1bb`; distinct non-admin identity; read boundary PASS; write boundary DENIED.
- Focused backtest tests: **24/0/0**; full Guardian suite: **573/0/0**; compileall exit **0**.
- Static forbidden execution findings: **0**.
- Mutation control: next-bar timing mutant detected (expected test exit **1**).
- Frozen source manifest: **260 files**, before/after SHA-256 `4d2019c31b64967ace22337163a77c45cab585272d17124db18ddf33caa65702`; source unchanged.
- Evidence artifact: `15320174199`; GitHub artifact digest `sha256:48d75edab89d70aa9904f50b90cae703a6cbb23b2d46b17868184d90df6b9423`.
- Inspector result JSON SHA-256: `b664b2f77cbb2697758f3edb96eb17bd63365724ddede8d466db17576c1a0467`; evidence sidecar SHA-256: `7057bef8720f722716f0053dd3a57f51623b5f8b524378892ef6469d73934905`.
- Phase 6 is accepted as an offline historical research harness only. No profitability claim, account-currency result, R-multiple, risk sizing, DEMO/LIVE activation, MT5 access, order construction/submission, or account financial read is authorized.
- PR #16 remains Draft/open/unmerged. Phase 7 is now unblocked under its existing pre-registered plan; later phases remain gated by their own dependency and independent acceptance rules.
