# T-012 short-exit test audit — `5afffc2`

- ROLE: test auditor (read-only, static) · ACTOR: independent audit context
- SCOPE: the four T-012 discriminator tests in `tests/unit/test_backtest.py` and the
  three behaviours of the short-exit fix they are meant to pin. Not in scope: executing
  the suite, the stop-backtest engine (`backtest_stops.py`), PR/merge state, cost model
  provenance. No file under audit was modified.
- TARGET: `5afffc2` (`test(guardian): cover short ASK stop gap-through-open`)
  · parent `29629ee` · fix commit `e41a55d`
- VERDICT: **PASS** — all four tests are genuine discriminators. Each one fails on the
  pre-fix engine, verified from the constants by hand. Coverage gaps are listed in §5;
  none of them invalidates the four tests.
- TESTS: `NOT_RUN` — this audit is static by mandate; no `pytest` invocation was made.

## 1. What is actually under audit, and how it was identified

The brief named three paths that do not exist in the working tree:
`.work/t012-inspection/tests.diff`, `.work/t012-inspection/commit.diff`, and
`.work/t012-inspection/cand/`. The pack contains only `basefile.zip`, `cand.zip`,
`red.log`, `green.log`, `test_build_log.mjs`, and an empty `base/` tree. The diffs were
therefore reconstructed, and their identity was pinned by blob hash:

| Artifact | Source | Identity |
|---|---|---|
| Pre-fix engine | `basefile.zip → ایجنت/xauusd-guardian/src/guardian/domain/backtest.py` | git blob **`32634425`** = `e41a55d^` (exact match) |
| Candidate engine | `cand.zip → …/src/guardian/domain/backtest.py` | git blob **`cb3d2b7c`** = `5afffc2` = `e41a55d` (exact match) |
| Frozen test file | `5afffc2:tests/unit/test_backtest.py` | git blob **`9fe82d44`** |
| Candidate test copy | `cand.zip → …/tests/unit/test_backtest.py` | identical to the frozen blob except **one blank line** |

So the revert comparison runs against the true immediate parent `e41a55d^`, not against an
older baseline. Line numbers below are the frozen file's, and coincide with the candidate
copy for every line cited.

Archive digests: `basefile.zip` `eedf28df520e9f57273922dfefe8fba68fa2b4ef9fe01f45e5d45037f710a3b3`;
`cand.zip` `1d7c59634c92b523b7e5b3fde99540ba91cbe795f21eec0727771c9a735e10d8`.

## 2. The fix the tests must pin

`e41a55d` changes `run_backtest` in exactly three ways:

1. **Trigger quote space** — the short branch of `stop_or_target` moved from BID to ASK:
   pre-fix `opening/high/low` vs `stop/target`; post-fix `ask_open/ask_high/ask_low =
   opening/high/low + spread`, with the gap fill at `buy_at(ask_open)` (engine 517–529).
2. **Level anchoring** — short ATR levels moved from the signal bar's BID close to its ASK
   close: post-fix `signal_ask_close = signal_close + spread` (engine 576–582), pre-fix
   `signal_close ± distance` directly.
3. **Exit index** — `close_position` now takes `bar_index` and records it (engine 476–484);
   pre-fix it did `index = int(position["entry_index"])`, so every `OPPOSITE_SIGNAL` and
   `END_OF_DATA` exit was booked at the *entry* bar with `bars_held = 0`.

The stop/target path in the main loop already passed the true `index` pre-fix, so the index
defect was confined to `close_position`.

## 3. Common arithmetic shared by the first three tests

- `make_bars([100.0] * 55)`: every bar `open = high = low = close = 100.0`, `spread_points = 2`.
- `make_spec()`: `point_size 0.01`, `slippage_points 1` → slippage `0.01`, `commission 0`.
- The ATR inputs are constant: `TR = max(101−99, |101−100|, |99−100|) = 2.00` on every bar,
  so `ATR(14)[50] = 2.00` and `distance = 0.5 × 2.00 = 1.00` in all three tests.
- Signal at bar 50 → entry at bar 51 open; short entry `sell_fill = 100.00 − 0.01 = 99.99`,
  `entry_index = 51`. Bars at index 51 are skipped by the `index > entry_index` guard
  (engine 548), so the first bar that can trigger is index 52.

## 4. The four tests, judged on their numbers

### 4.1 `test_short_stop_trigger_uses_ask_high_including_spread` (228–244)

Assertions:

```
assert result.trades[0].exit_reason == "STOP_LOSS"        # 242
assert result.trades[0].stop_price == Decimal("101.02")   # 243
assert result.trades[0].exit_price == Decimal("101.03")   # 244
```

Signal bar 50 spread 2 → `signal_ask_close = 100.02`; stop `101.02`, target `99.02`.
Bar 52 (`open 100.0, high 101.0, low 99.5`, spread 2): `ask_open 100.02 < 101.02`,
`ask_high = 101.0 + 0.02 = 101.02 → hit at the stop`; `buy_at(101.02) = 101.03`.

- **Short exit path**: yes — short branch of `stop_or_target`, `buy_at`, `record_exit`.
- **BID vs ASK by construction**: yes. The hit exists *only* because the spread is added:
  BID high is `101.00`, i.e. 2 points below the ASK-anchored stop.
- **Gap through the stop**: no. The bar opens at 100.00, far below the stop; this is an
  intrabar touch, not a gap.
- **Fails if reverted**: yes, on two of the three assertions.
  Pre-fix → stop `100.00 + 1.00 = 101.00`, BID high `101.00 >= 101.00` → `STOP_LOSS` at
  `buy_at(101.00) = 101.01`. Line 242 still passes; 243 fails (`101.00 ≠ 101.02`) and
  244 fails (`101.01 ≠ 101.03`).
  This test needs **both** halves of the fix: revert the trigger space alone and nothing
  fires (BID high 101.00 < ASK stop 101.02 → `END_OF_DATA`, 242 fails); revert the level
  anchoring alone and 243/244 fail.
  It also sits exactly on `ask_high == stop`, so it pins the inclusive `>=` comparison — a
  `<`/`>` off-by-one turns the trade into `END_OF_DATA`.

### 4.2 `test_short_target_does_not_trigger_on_bid_low_alone` (247–268)

Assertion:

```
assert result.trades[0].exit_reason == "END_OF_DATA"      # 268
```

Signal bar 50 has `spread_points = 0` and `low = 99.0`, so `signal_ask_close = 100.00`,
stop `101.00`, target `99.00`. Bar 52 has `low 98.99` with spread 2 → `ask_low = 99.01`,
which is **one point above** the target, so the target must not fire. Bars 53–54
(`high 100.5, low 99.5`) give `ask_high 100.52 < 101.00` and `ask_low 99.52 > 99.00`.
The position survives to bar 54 and closes `END_OF_DATA` at `buy_fill(100.0) = 100.03`
(unasserted).

- **Short exit path**: yes, but only *evaluated* — the assertion is that the short exit
  logic declines. No short exit is booked through the stop/target branch.
- **BID vs ASK by construction**: yes, but with the thinnest possible margin: BID low
  `98.99 ≤ 99.00` would fire, ASK low `99.01` does not. Exactly 0.01 apart.
- **Gap through the stop**: no.
- **Fails if reverted**: yes. Pre-fix, BID-only triggers give `low 98.99 <= target 99.00` →
  `TAKE_PROFIT` at `buy_at(99.00) = 99.01`; assertion 268 fails.
  Caveat: because the signal bar's spread is 0, the target is `99.00` under *both* level
  anchorings — this test can only detect a revert of the trigger space (engine 517–521),
  never a revert of the ASK-close anchoring (engine 580–582).

### 4.3 `test_short_stop_gap_uses_ask_open_and_adverse_slippage` (272–293)

Assertions:

```
assert trade.exit_reason == "STOP_LOSS"                   # 290
assert trade.stop_price == Decimal("101.02")              # 291
# Gap fill is the current bar ASK open (101.12) plus one point slippage.
assert trade.exit_price == Decimal("101.13")              # 293
```

Stop `101.02` as in 4.1. Bar 52 opens at `101.10`, i.e. **above the stop before any spread
is added**; `ask_open = 101.10 + 0.02 = 101.12 ≥ 101.02` → gap branch → `buy_at(101.12) =
101.13`.

- **Short exit path**: yes, and it books a stop exit.
- **BID vs ASK by construction**: yes, twice over — `stop_price 101.02` (ASK-anchored level
  vs pre-fix 101.00) and `exit_price 101.13` (ASK open + slippage vs pre-fix 101.11). The
  exit price also separates "fill at the bar's open" from "fill at the level" (101.13 vs
  101.03), so it pins the gap rule independently of the spread question.
- **Gap through the stop**: yes — this is the only one of the four that does.
- **Fails if reverted**: yes. Pre-fix, stop `101.00`, BID open `101.10 ≥ 101.00` →
  `STOP_LOSS` at `101.11`; 290 passes, 291 fails (`101.00`), 293 fails (`101.11 ≠ 101.13`).

### 4.4 `test_opposite_signal_bars_held_uses_actual_exit_bar` (297–312)

Assertions:

```
assert result.trades[0].exit_reason == "OPPOSITE_SIGNAL"  # 311
assert result.trades[0].bars_held == 3                    # 312
```

`make_spec()` leaves `stop_atr_period = None` (spec 62–66), so no stop or target exists and
`stop_or_target` always returns `None` — the flat fixture cannot exit early. LONG signal at
bar 50 → entry bar 51 (`buy_fill = 100.03`, `entry_index = 51`). SHORT signal at bar 53 →
the LONG is closed at bar 54's open, recorded with `bar_index = 54`, so
`bars_held = 54 − 51 = 3`.

- **Short exit path**: **no** — the asserted trade is the LONG. The test does create a
  second, SHORT trade (entry bar 54, then `END_OF_DATA` on bar 54, `bars_held = 0`), but
  asserts nothing about it.
- **BID vs ASK by construction**: no. Flat bars, no stop or target, so no quote-space
  question arises.
- **Gap through the stop**: no.
- **Fails if reverted**: yes. Pre-fix `close_position` booked the exit at `entry_index`,
  so `bars_held = 51 − 51 = 0`; assertion 312 fails. Assertion 311 passes both pre- and
  post-fix.

## 5. Other tests in the file that touch short exits

| Test (lines) | What it adds | Can it see the fix? |
|---|---|---|
| `test_buy_fill_pays_full_recorded_bid_ask_spread_and_slippage` (76–82) | LONG **entry** pays `open + spread + slippage` (`100.03`) | No — entry side, long |
| `test_short_entry_is_bid_less_adverse_slippage` (85–91) | SHORT **entry** is `open − slippage` (`99.99`), i.e. a sell receives BID and pays no spread | No — entry side; it pins the other half of the spread asymmetry, which is what makes a short *exit* at ASK the correct counterpart |
| `test_opposite_signal_closes_and_reverses_position` (102–106) | Reversal produces both an `OPPOSITE_SIGNAL` exit and both sides in the trade list | No — qualitative only, no numbers |
| `test_open_position_is_closed_at_final_bar_close` (109–112) | The only **exit-time** assertion: last trade `END_OF_DATA` at `last bar + 5 min` (the `close`-field convention) | No — side-agnostic, no prices |

Outside this file: `tests/unit/test_backtest_stops.py:173,215` exercise short ASK stop
triggering and non-triggering, but against the separate `run_stop_backtest` /
`STOP_INTRABAR` engine, so they do not discriminate this fix. Commit `29629ee` added the
short ASK-anchored **stop level** assertion to
`tests/unit/test_backtest_risk_layer.py::test_stop_and_target_levels_derive_from_the_signal_bar_only`
(same computation as 4.1's 243); it asserts `stop_price` only.

## 6. Gaps

1. **Short take-profit is never positively asserted.** The string `TAKE_PROFIT` does not
   occur once in the audited file. Test 4.2 only proves a short target must *not* fire. A
   regression that disabled the short target entirely, or filled it at the wrong price
   (engine 527–528), would leave every test in this file green.
2. **The short target level is unpinned.** `take_profit_price` is never asserted for a
   short anywhere in the three backtest test files (`test_target_can_close_a_trade_in_profit`
   only checks `is not None`). Because 4.2's signal bar has spread 0, a revert of engine
   582 (`target_price = signal_ask_close − target_distance`) is undetectable.
3. **Slippage direction and value** are pinned only implicitly, through the single exit price
   `101.13` in 4.3. `slippage_points` is 1 in every run — no test varies it, none covers
   `0`, and the short-path guard `buy fill must be positive` (engine 533–535) is never
   reached. There is no assertion that the short exit is *worse than* the trigger level,
   stated as an inequality.
4. **Boundary / off-by-one.** Exactly one equality boundary is exercised (`ask_high == stop`
   in 4.1). Untested: `ask_open == stop` (the branch boundary between the gap fill and the
   level fill, engine 521 vs 523), `ask_open == target`, `ask_high == target`, and the
   documented "stop wins when both levels sit inside one bar" rule (engine 491–492) for
   shorts. The entry-bar exclusion (`index > entry_index`, engine 548) is only exercised
   structurally — no bar at index 51 is given a range that would cross the stop.
5. **Long/short symmetry.** This file has no long-side ATR stop/target test at all, so the
   long branch (engine 505–515) is unasserted here; a long-only regression would be
   invisible. The long/short gap pair lives in two different files and two different engines.
6. **Exit index** is covered by exactly one data point: `bars_held == 3` on a long
   `OPPOSITE_SIGNAL` exit. There is no `bars_held` assertion for a stop/target exit (4.1 and
   4.3 exit one bar after entry, so `1` is available and unchecked) and none for
   `END_OF_DATA`. A `bar_index − entry_index + 1` off-by-one would only move 3 → 4.
7. **Exit time.** No short exit asserts `exit_time_utc`. The only exit-time assertion (112)
   covers the `END_OF_DATA` `+5 min` convention; the `OPPOSITE_SIGNAL` "next bar open, +0 min"
   convention (engine 481–483) is never asserted, even though 4.4 makes it exactly checkable
   against `bars[54].time_utc`.
8. **Trade-selection fragility.** 4.1–4.3 assert on `result.trades[0]` without asserting
   `len(result.trades) == 1`. If a regression produced a phantom earlier trade, the test
   would check a different trade and could still pass.
9. **Fixture brittleness.** 4.2's discrimination is exactly one point (`99.01` vs `99.00`).
   Any change to `point_size` or to bar 52's `spread_points` silently nulls it.

## 7. Finding on the inspection pack itself

`red.log` and `green.log` are the same file, byte for byte
(`e2fb11f3c2159e92d49439b7c11beac83539dde6b37d928979510f6941e8e284`), and each contains
only:

```
ERROR: file or directory not found: tests/unit/test_backtest.py
System.Management.Automation.RemoteException
```

No test executed in that pack, so it carries **no** red/green counts. `test_build_log.mjs`
is a report-template generator whose `sample` object feeds counts in from outside; no
verdict JSON was ever produced in the pack, and the report it targets
(`docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261209.md`) does not exist. Nothing
false was published, but no execution evidence exists either. The test counts quoted in the
earlier T-012 agent-log entries therefore cannot be corroborated from this pack; this audit
is static and did not reproduce them.

## 8. Method (reproducible, read-only)

```
git cat-file -t 5afffc2                      # commit
git rev-parse 5afffc2:ایجنت/xauusd-guardian/src/guardian/domain/backtest.py   # cb3d2b7c…
git rev-parse e41a55d^:ایجنت/xauusd-guardian/src/guardian/domain/backtest.py  # 32634425…
git rev-parse 5afffc2:ایجنت/xauusd-guardian/tests/unit/test_backtest.py       # 9fe82d44…
```

Zip entries were read in memory (`System.IO.Compression.ZipFile`) with no extraction and no
writes. Each test's expected price was recomputed from the fixture constants and the engine
source, then recomputed under `e41a55d^` to establish that the assertion fails on the
pre-fix code. Nothing was executed.

## Persian summary

چهار آزمون T-012 واقعاً متمایزکننده‌اند: هر چهار روی موتور پیش از وصله شکست می‌خورند و این
نتیجه از خود اعداد آزمون و کد موتور محاسبه شد، نه از نام آزمون. آزمون ۱ و ۳ خروج Short را
واقعاً ثبت می‌کنند، آزمون ۲ فقط ثابت می‌کند هدف نباید فعال شود، و آزمون ۴ معاملهٔ ارجاع‌داده‌شده
Long است. تنها آزمون ۳ شکاف از روی حد ضرر را پوشش می‌دهد. آزمون ۱ مرز `>=` را هم دقیقاً قفل
می‌کند (ask_high برابر stop). موتور پیش از وصله در بستهٔ بازرسی بایت‌به‌بایت همان `e41a55d^`
است و کاندید همان `5afffc2`، پس مقایسه با والد واقعی انجام شده. شکاف‌های اصلی: هیچ آزمونی
Take-Profit سمت Short را اثبات نمی‌کند، سطح هدف Short هیچ‌جا assert نمی‌شود، اسلیپیج فقط
به‌صورت ضمنی قفل شده، تقارن Long/Short در این فایل وجود ندارد، و اندیس و زمان خروج فقط با یک
نقطهٔ داده پوشش دارد. دو فایل red.log و green.log بایت‌به‌بایت یکسان‌اند و هر دو فقط خطای
«فایل پیدا نشد» هستند؛ یعنی در آن بسته هیچ آزمونی اجرا نشده و عدد قرمز/سبزی در آن وجود ندارد.
