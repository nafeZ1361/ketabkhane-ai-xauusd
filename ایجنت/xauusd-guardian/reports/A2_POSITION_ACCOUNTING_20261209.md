# A2 — POSITION ACCOUNTING AND LIFECYCLE (three discriminating tests)

Date: 2026-12-09 · canonical candidate `5afffc2` · no commit, no push, no merge, no branch change.
Work performed in a disposable `git archive` snapshot; the repository's `src/` was never edited.

## 1. Why new tests — the existing three were not discriminating

| Existing test | Weakness |
|---|---|
| `test_final_bar_signal_cannot_open_a_new_trade` | wrapped in `if signals and signals[-1].bar_time_utc == …` — if the fixture happens not to signal on the last bar, the test asserts nothing |
| `test_opposite_signal_closes_and_reverses_position` | asserts only that an `OPPOSITE_SIGNAL` exit exists and both sides appear; no price, index, timestamp or P&L |
| `test_commission_is_deducted_once_per_completed_trade` | per-trade only; never reconciles the aggregate totals, so a double subtraction in the aggregation would pass |

## 2. The three new tests

### 2.1 `test_final_candle_signal_never_opens_a_position`
Forces a signal **exactly on the last bar** via monkeypatch and asserts `result.trades == ()` and
both P&L totals are exactly `0`. There is no next bar, so no fill may be invented.

**Mutation** — removed the guard (`index + 1 >= len(bars)` → `index >= len(bars)`) and clamped the
next-bar lookup to the last bar:
```
AssertionError: assert (BacktestTrade(...),) == ()
```

### 2.2 `test_reversal_with_gap_closes_before_opening_and_fills_at_the_gap_open`
Long opened at bar 51, opposite (short) signal at bar 52, and bar 53 **gaps** from 100.00 to 105.00.
Asserts, in this order:
- `len(result.trades) == 2` — the old position is closed, the new one opened;
- the close is `OPPOSITE_SIGNAL`, timestamped `bars[53]`, `bars_held == 2`;
- `exit_price == 104.99` — the **executable BID open minus one point of slippage**, not the signal bar's close (would be 99.99) and not the raw open (105.00);
- `gross == 104.99 − entry_price`, `commission == 0.03`, `net == gross − 0.03`;
- the new short enters at `bars[53]`, price `104.99`, i.e. the same instant the long exits.

**Mutation** — close at the signal bar instead of the next open:
```
AssertionError: assert 1 == 2
```

### 2.3 `test_commission_reconciles_per_trade_and_in_the_result_totals`
Runs the default fixture and asserts: every trade carries `commission == 0.03`; `net == gross −
0.03` per trade; `result.gross_pnl_price_units` equals the sum of trade gross; `result.net_pnl_price_units`
equals the sum of trade net; and `Σnet == Σgross − 0.03 × n`.

**Mutation** — charge commission twice (`gross - commission * 2`):
```
AssertionError: assert Decimal('-10.10') == (Decimal('-10.04') - Decimal('0.03'))
```

## 3. Results

| Run | Command | Result |
|---|---|---|
| Backtest trio | `pytest tests/unit/test_backtest.py tests/unit/test_backtest_stops.py tests/unit/test_backtest_risk_layer.py --tb=no` | **62 passed**, 0 failed, 0 skipped, 2.10 s, exit 0 |
| Full unit suite | `pytest tests/unit --tb=no` | **1229 passed**, 0 failed, 0 skipped, 75.80 s, exit 0 |

Environment: `ایجنت/xauusd-guardian/.venv/Scripts/python.exe` → Python **3.11.8**, pytest **9.2.0**;
`PYTHONPATH=<snapshot>/src`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`.
Counts excluding this session's five added tests: 57 / 1224.

Patch (applies onto `5afffc2`): `reports/patches/T023-accounting-tests-bundle.patch`
— `sha256 4f78ca2559dc338347b15620d094322566f50886b89a26c5a57e138417166b04`, 8,781 bytes, +137 lines,
five tests (intrabar, long-symmetry, final-candle, reversal-gap, commission).

## 4. What was deliberately not claimed

- **No broker commission model was assumed.** `0.03` is the engine's configured
  `commission_per_round_trip`, not evidence about Aron Markets' schedule. The test proves the
  *accounting contract* (charged once per completed trade, reflected in totals). Broker-specific
  validation stays **BLOCKED** (B-02).
- No assertion is made about swap: the engine has no swap term at all (`BacktestSpec` has none),
  which is a documented gap, not a passing behaviour.
- No claim that these tests prove profitability, strategy validity, or TradingView parity.

## 5. State

`5afffc2` remains **TESTED** (now 62 backtest tests, five of them proven discriminating by mutation).
It is **not** `INSPECTED` and **not** `ACCEPTED`; D-061 authorises selection only.

## 6. Blockers unchanged

```
B-01 | no eligible independent inspector | acceptance | all engineering | owner assigns | on assignment
B-02 | broker DST / commission / swap evidence missing | T-006–T-008 | this work continued | owner supplies | on receipt
B-03 | Pine v5 source absent | Pine conversion | everything else | owner places file | on receipt
B-04 | main red, 12 consecutive drift-check failures | T-013 | everything else | token | when available
```
