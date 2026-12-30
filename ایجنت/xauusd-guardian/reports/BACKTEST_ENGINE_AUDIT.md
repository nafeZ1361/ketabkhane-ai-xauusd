# Backtest engine audit and repair status

**Scope:** `src/guardian/domain/backtest.py`, `scripts/backtest.py`
**Method:** read-only audit by an independent inspection pass (2026-12-03), each finding reproduced
or pinned by a test before any code changed.
**Baseline for this work:** commit `e958143` (Phase 12 v2 hardening).

## 1. Findings, ranked

| # | Severity | Location | Finding | Status |
|---|---|---|---|---|
| 1 | MUST_FIX | `domain/backtest.py` position loop | No stop-loss and no take-profit path: a position only closed on an opposite signal or end of data, so a single trade could carry unbounded loss. `risk/sizing.py` requires `stop_points` but the engine never called it. | **FIXED** (ATR stop/target, opt-in per spec) |
| 2 | MUST_FIX | `domain/backtest.py` fill logic | Fills used only `open`/`close`; `high`/`low` were validated and never read, so no intrabar stop fill and no gap handling existed. | **FIXED** (bar-range resolution, gap fills at bar open, stop wins ties) |
| 3 | MUST_FIX | `domain/backtest.py` input validation | Only strict time increase was checked: no 5-minute bucket alignment, no spacing check, so bars starting at `:02` were accepted. | **FIXED for the pipeline** (`validate_m5_alignment`, and the resampler emits aligned buckets) |
| 4 | ADVISORY | `domain/backtest.py` | No M1 ingestion at all; M1 bars are rejected and M5 is mandatory. | **FIXED** (`resample_m1_to_m5` with a completeness report) |
| 5 | SHOULD_FIX | `domain/backtest.py:116-124` | P&L in raw price units: no contract size, no tick value, no lots, so no USD and no compounding. | **PARTIALLY FIXED** (`contract_size` × `lots` → `net_pnl_usd`); tick-value-per-point still assumes a 0.01 point |
| 6 | SHOULD_FIX | `domain/backtest.py` commission | `commission_per_round_trip` has no declared unit and is subtracted as a price unit. | **OPEN** — documented, not changed; the unit must be fixed by the risk contract |
| 7 | SHOULD_FIX | `domain/backtest.py` costs | Spread and slippage are baked into fill prices, so `gross_pnl` already contains them and only commission separates gross from net; cost attribution is misleading. | **OPEN** — flagged; a per-cost breakdown is a later change |
| 8 | SHOULD_FIX | `domain/backtest.py` | No swap/financing: a position held for days pays nothing. | **OPEN** — needs the broker's swap rates, which are not on record |
| 9 | ADVISORY | `domain/backtest.py` | The last bar is treated as closed by synthesising `now = last + 5 min`. | **OPEN** — disclosed in the result; acceptable for closed historical data |
| 10 | ADVISORY | `domain/backtest.py` | `profit_factor` ratios are computed from net P&L but named `gross_wins`/`gross_losses`. | **OPEN** — naming only, values are consistent |
| 11 | ADVISORY | `scripts/backtest.py` | `fromisoformat` silently normalises any offset; server-time rows would shift by 2–3 h without error unless every row passed through the MT5 adapter. | **OPEN** — mitigated by recording the timezone as UNVERIFIED and by never converting per row |
| 12 | ADVISORY | `domain/backtest.py` | `max_drawdown` is closed-trade equity only; intratrade excursions are invisible. | **PARTIALLY ADDRESSED** — stops now bound the excursion; equity-curve drawdown is still closed-trade based |

## 2. What the repair changed

`BacktestSpec` gained an opt-in risk layer (`stop_atr_period`, `stop_atr_multiple`,
`take_profit_atr_multiple`) and a currency layer (`contract_size`, `lots`). With those left `None`
the engine reproduces the previous behaviour byte for byte, which is why the 24 pre-existing
backtest tests pass unchanged — the new layer is additive, not a rewrite.

New public functions:

- `atr(bars, period)` — Wilder ATR, `result[i]` uses bars `0..i` only (no look-ahead), `None` before
  the warm-up index.
- `resample_m1_to_m5(bars)` — clock-aligned buckets (`:00`, `:05`, …) regardless of the first bar's
  minute; first open, max high, min low, last close, summed volumes, **max** spread (conservative);
  returns a `ResampleReport` with partial-bucket and missing-bucket counts so a hole stays visible.
- `validate_m5_alignment(bars)` — reports unaligned timestamps and non-5-minute spacing.

Trade records now carry `stop_price`, `take_profit_price`, `bars_held` and (when a contract size is
supplied) `net_pnl_usd`.

## 3. Tests

| Suite | Result |
|---|---|
| `tests/unit/test_backtest.py` (legacy engine) | 24 passed — unchanged behaviour |
| `tests/unit/test_backtest_risk_layer.py` (new) | 17 passed — resampling, ATR, stops, gaps, USD layer, determinism |
| `tests/unit/test_validate_m1.py` (new) | 8 passed |
| Full Guardian suite | 853 passed / 0 failed |
| `compileall src scripts tests` | exit 0 |

## 4. What is still not proven

- **No strategy-level conclusion.** The repaired engine has not been run on the validated dataset for a
  reported result: the timezone is UNVERIFIED and the broker specification is missing, so a headline
  number would be a guess dressed as evidence.
- **Swap and commission units are missing**, so net P&L is not an account-accurate figure.
- **The spread model** still uses the bar's own spread, whose maximum is 2,005 points (200× the median).
  A capped or quantile spread must be chosen explicitly before any cost-sensitive comparison.

## 5. Exact next steps

1. Record the broker symbol specification (see `reports/DATA_VALIDATION_XAUUSD_M1.md` §4).
2. Fix the commission unit and add swap: `swap_long_points`, `swap_short_points`, triple-swap weekday,
   all as spec inputs with validation, then mark `net_pnl_usd` as account-accurate only when set.
3. Add a per-cost breakdown (`spread_cost`, `slippage_cost`, `commission_cost`, `swap_cost`) so
   attribution stops being implicit in the fill price.
4. Only then run the reference backtest on `data/processed/` and report it as a scenario, not a result.
