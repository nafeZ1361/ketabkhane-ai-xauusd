# Independent Technical Inspection - T-012 at 5afffc2

Repository: `nafeZ1361/ketabkhane-ai-xauusd` · Git root `C:\Users\icFixer.ir\Desktop\پروژه ایجنت`
Target commit: `5afffc2deace83a943aa7128e71806d9cc46f62c` · Inspection date: 2026-12-09 · Report date: 2026-12-10
Method: source, test and history reading only. No test, backtest or engine run was performed for this report.

---

## Persian executive summary

۱. بازرسی فنی مستقل روی کامیت `5afffc2` (پدر `29629ee`) انجام شد و مسیر کامل خروج شورت، از ورود تا ثبت خروج، در موتور بک‌تست ردیابی شد؛ کد، تست‌ها و تاریخ گیت فقط خوانده شد و هیچ اجرایی انجام نشد.
۲. منطق موتور درست است: ورود شورت روی BID، سطوح و تریگرها در فضای ASK، پر شدن گپ روی ASK open، یک اسپرد و یک اسلیپیج در هر فیل، و ثبت ایندکس بار واقعی خروج در هر سه مسیر؛ نقص «ایندکس خروج = ایندکس ورود» با همین وصله رفع شده است.
۳. هشت معیار از نه معیار T-012 با شاهد کد و گیت `PASS` شد؛ تنها معیار C7 که «قرمز پیش از اصلاح و سبز پس از آن» می‌خواهد، شاهد اجرایی ندارد.
۴. هر دو رکورد اجرای ارائه‌شده ۱۰۹ بایت و بایت‌به‌بایت یکسان‌اند و متنشان فقط «فایل یا مسیر پیدا نشد» است؛ یعنی در آن‌ها هیچ تستی اجرا نشده و هیچ شمارشی تولید نشده است.
۵. سه نقص major ثبت شد: نبود شاهد اجرا، ساخته‌نشدن جفت درخت منجمد، و نبود هیچ آزمون مثبت برای هدف (TAKE_PROFIT) یا سطح هدف شورت.
۶. حکم کلی `NEEDS_EVIDENCE` است، نه `FAIL`: هیچ نقص مشخصی در رفتار وصله اثبات نشد و همهٔ کاستی‌ها در لایهٔ شاهد و پوشش‌اند، نه در منطق.
۷. پذیرش خودِ T-012 (یکسانی وصلهٔ موتور روی دو شاخه، تعیین مرجع canonical و حفظ منشأ) برآورده است؛ اما این فقط پذیرش نامزد به‌عنوان مرجع T-012 است و پذیرش مهندسی، مجوز ادغام یا مجوز معامله نیست.
۸. شرط باقی‌مانده: یک اجرای واقعیِ سبز روی درخت دقیق نامزد و یک اجرای واقعیِ قرمز روی موتور پیش از اصلاح، با ثبت فرمان، مفسر، شمارش هر تست و کد خروج؛ و استقلال بازرسی هنوز اثبات نشده است (`INDEPENDENCE_NOT_ESTABLISHED`).

---

## 1. Baseline

All values below were re-read from git in this repository on 2026-12-10 and match the values recorded in the inspection baseline of 2026-12-09T20:28:48Z.

| Item | Verified value | How it was read |
|---|---|---|
| Target commit (full SHA) | `5afffc2deace83a943aa7128e71806d9cc46f62c` | `git rev-parse` / `git cat-file -p` |
| Parent commit | `29629ee8a07587ef594ab7b3f47accc4add2ccb8` | `git cat-file -p 5afffc2…` (`parent` line) |
| Tree | `9bbdcc5895dd727381b3bf11ddabd1de941ba408` | `git cat-file -p 5afffc2…` (`tree` line) |
| Author date | `2026-12-05T23:32:42+03:30` | `git show -s --date=iso-strict` |
| Subject | `test(guardian): cover short ASK stop gap-through-open` | `git show -s` |
| Refs containing it | `remotes/origin/fix/atr-short-ask-current-base-20261204` only | `git branch -a --contains 5afffc2…` |
| Local `HEAD` | `fa642b724cd3b5cc0d83e59b608dae646fde81b5` on `fix/w1-timezone-validation` | `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD` |
| Is the target an ancestor of `HEAD`? | No — exit 1 | `git merge-base --is-ancestor 5afffc2… HEAD` |
| Does the engine path exist at `HEAD`? | No — exit 128, `fatal: path 'ایجنت/xauusd-guardian/src/guardian/domain/backtest.py' does not exist in 'HEAD'` | `git cat-file -e HEAD:<path>` |
| Engine blob at target | `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910` | `git rev-parse 5afffc2:<path>` |
| Test blob at target | `9fe82d44927109f4cff765f5c77f87d9741b499e` | `git rev-parse 5afffc2:<path>` |
| Engine blob immediately before the fix | `32634425aec945595c2cbb249ed8b5bf3aa58ebf` (= `e41a55d^`) | `git rev-parse e41a55d^:<path>` |
| Working tree | dirty: 137 entries in `git status --porcelain`; user work preserved, nothing reset, stashed or cleaned | `git status --porcelain` |

The delta under review, by `git diff --numstat`:

| Commit | File | Lines |
|---|---|---|
| `e41a55d` `fix(backtest): apply ASK spread semantics to short ATR exits` | `ایجنت/xauusd-guardian/src/guardian/domain/backtest.py` | 23 insertions, 13 deletions, 7 hunks |
| `0f49265` `test(backtest): cover short ASK stop and exit duration` | `ایجنت/xauusd-guardian/tests/unit/test_backtest.py` | 61 insertions, 0 deletions |
| `29629ee` `test(backtest): assert short ATR levels in ASK quote space` | `ایجنت/xauusd-guardian/tests/unit/test_backtest_risk_layer.py` | 5 insertions, 2 deletions |
| `5afffc2` `test(guardian): cover short ASK stop gap-through-open` | `ایجنت/xauusd-guardian/tests/unit/test_backtest.py` | 26 insertions, 0 deletions |

So the target commit itself contains tests only (one file, 26 added lines, nothing deleted); the engine change it depends on is `e41a55d`, whose immediate parent `e41a55d^` is the pre-fix engine used as the comparison base throughout this report.

Branch condition relevant to T-012: the second candidate branch tip `d8cda47` carries the **same** engine blob `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910` (`git rev-parse d8cda47:<engine path>`), and the merge base of the two tips is `ad2c7dde014e6a105cb23c85020491584c4ee5d2`. The engine diff between the two tips is therefore empty while the two tips are not identical as whole trees (see §5, defect D-4).

## 2. Engine, short side

Every line reference in this section is to `ایجنت/xauusd-guardian/src/guardian/domain/backtest.py` at `5afffc2deace83a943aa7128e71806d9cc46f62c` (blob `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910`), inside `run_backtest`. Pre-fix references are to blob `32634425aec945595c2cbb249ed8b5bf3aa58ebf` (= `e41a55d^`).

**Entry.** At `5afffc2deace83a943aa7128e71806d9cc46f62c`, `backtest.py:563` reads `entry_price = buy_fill(next_bar, "open") if direction is Direction.LONG else sell_fill(next_bar, "open")`. `sell_fill` is `backtest.py:444-448`: `result = bid_price(bar, field) - slippage`, with `bid_price` = `_price(f"{field}", getattr(bar, field))` at `435-436` and `slippage = spec.slippage_points * spec.point_size` at `432`. A short therefore enters at the **BID** open of the bar after the signal, minus one slippage step, and pays no spread — correct, because a sell receives the bid. The long side pays the spread at the same place (`backtest.py:439`).

**Levels.** `backtest.py:569-582`: `signal_close = _price(f"bars[{index}].close", bar.close)` (the signal bar's BID close), `distance = known * spec.stop_atr_multiple`, `target_distance = known * spec.take_profit_atr_multiple`; for a long, `stop_price = signal_close - distance` and `target_price = signal_close + target_distance` (`573-575`); for a short, `signal_ask_close = signal_close + Decimal(bar.spread_points) * spec.point_size`, `stop_price = signal_ask_close + distance`, `target_price = signal_ask_close - target_distance` (`580-582`). The positivity guard is `backtest.py:583-584`. Levels are thus anchored in the same quote space in which the exit executes: BID for a long, ASK for a short. The ATR itself is Wilder's, built from BID OHLC (`atr()`, `backtest.py:270-295`; `289`: `trs.append(max(high - low, abs(high - previous_close), abs(low - previous_close)))`).

**Triggers.** `backtest.py:517-529`: `spread = Decimal(bar.spread_points) * spec.point_size` (`519`), `ask_open, ask_high, ask_low = opening + spread, high + spread, low + spread` (`520`), then `if ask_open >= stop: return "STOP_LOSS", buy_at(ask_open)` (`521-522`), `if ask_high >= stop: … buy_at(stop)` (`523-524`), `if ask_open <= target: return "TAKE_PROFIT", buy_at(ask_open)` (`525-526`), `if ask_low <= target: … buy_at(target)` (`527-528`). The stop is evaluated before the target, so a bar containing both resolves to the stop — the documented conservative rule at `backtest.py:491-492` and the same order the long branch uses (`507-514`). The entry bar is excluded by `if position is not None and index > int(position["entry_index"]):` at `backtest.py:548`.

**Gap through the stop.** `backtest.py:521-522` returns `buy_at(ask_open)` when the bar's ASK open is already beyond the stop, and `buy_at` is `price + slippage` (`531-535`). The recorded fill is therefore `open(BID) + spread of that bar + one slippage step`, not the stop level. The long mirror is `507-508` (`sell_at(opening)` = `open(BID) − slippage`). Docstring `backtest.py:489-490` states the same rule.

**Target.** `backtest.py:525-528` fills at the target plus slippage, or at the ASK open plus slippage when the bar gaps through the target. In that gap branch the fill is *better* than the level (`ask_open < target` ⇒ a lower buy for a short), whereas a resting limit would have filled at the level; this is an optimistic bias. It is pre-existing and symmetric: the long branch does the same at `512-514`, and the pre-fix blob does it at its `520-522` for both sides. It is recorded as a minor defect in §5 (D-7), not as a long/short asymmetry.

**Exit price and slippage, once each.** Three exit paths, each with exactly one spread and one slippage: (a) intrabar stop/target → `buy_at(price) = price + slippage` for a short and `sell_at(price) = price − slippage` for a long (`531-541`); the short level is already an ASK price, so no second spread is added. (b) Opposite signal at the next bar's open → `close_position(next_bar, "open", …)` at `562`, with `exit_price = sell_fill(bar, field) if side is Direction.LONG else buy_fill(bar, field)` (`480`), i.e. `BID + spread + slippage` for a short. (c) End of data at the last close → `close_position(bars[-1], "close", "END_OF_DATA", len(bars) - 1)` (`595`). `record_exit` adds no further cost: `gross = exit_price - entry_price if side is Direction.LONG else entry_price - exit_price` (`458`) and the round-trip commission is deducted once (`459`, `468`).

**Exit index.** The recorded index is now the real exit bar in all three paths: intrabar `record_exit(exit_price, bar.time_utc.astimezone(timezone.utc), index, reason)` (`552`), opposite signal `close_position(next_bar, "open", "OPPOSITE_SIGNAL", index + 1)` (`562`), end of data `len(bars) - 1` (`595`); `bars_held=max(0, bar_index - int(position["entry_index"]))` (`472`). The pre-fix blob set `index = int(position["entry_index"])` inside `close_position` (its `484-485`), so every opposite-signal and end-of-data exit was booked at the entry bar with `bars_held = 0`. That is the defect `e41a55d` removes; the stop/target path in the main loop already passed the true index before the fix, so the defect was confined to `close_position`. Two limits of the data model: the trade record has no `exit_index` field, so the index is observable only through `bars_held` and `exit_time_utc`; and an intrabar exit is timestamped at the bar's open (`552`) while the close path adds five minutes (`481-483`) — pre-existing, present in the pre-fix blob as well, and not a defect of this patch.

**Long/short symmetry.** With fixed notation — entry spread `s_n` (bar of entry, long only), signal-bar spread `s_s` (short levels), distance `d`, target distance `t`, slippage `slip` — the two sides are exact mirrors:

| | Entry | Stop level | Stop fill | Risk | Target level | Target fill | Reward |
|---|---|---|---|---|---|---|---|
| Long | `ASK(open) = BID + s_n + slip` | `BID_close − d` | `level − slip` | `d + s_n + 2·slip` | `BID_close + t` | `level − slip` | `t − s_n − 2·slip` |
| Short | `BID(open) − slip` | `ASK_close + d = BID_close + s_s + d` | `level + slip` | `d + s_s + 2·slip` | `ASK_close − t` | `level + slip` | `t − s_s − 2·slip` |

Each side pays one spread and two slippage steps; levels sit in the exit's quote space (BID for long, ASK for short) and the entry sits in the entry's quote space (ASK for long, BID for short). The only difference is which bar supplies the spread (entry bar for long, signal bar for short), which is structural, not an asymmetry. Pre-fix, the short set its stop in BID space (pre-fix `516-524` `if high >= stop`, `571` `stop_price = signal_close + distance`), so its risk was `d + 2·slip` — one full spread cheaper than the long. The patch removes exactly that asymmetry.

**Unrelated change.** `git diff` between the two engine blobs is 23 insertions / 13 deletions in 7 hunks, all inside `run_backtest`, and every hunk falls into one of three families: (1) the `close_position` signature plus its three call sites (`476`, `484`, `562`, `595`) — the exit-index fix; (2) the short trigger block (`517-529`); (3) the short level anchoring (`576-582`). Outside these, only two comments were added (`506`, `573`); no executable line of the long branch changed. Commission is charged once per round trip (`459`, `468`), and `test_commission_is_deducted_once_per_completed_trade` (`tests/unit/test_backtest.py:94-99`, assertion at `98`: `trade.gross_pnl_price_units - trade.net_pnl_price_units == Decimal("0.03")`) checks it. One consequence is explicitly in scope: `bars_held` for opposite-signal and end-of-data exits also becomes correct on the long side, which is the same exit-index defect (pinned by test 4 on a long trade) and changes no long price or PnL.

## 3. Tests and evidence

Paths in this section are relative to the repository; test line numbers are those of `ایجنت/xauusd-guardian/tests/unit/test_backtest.py` at `5afffc2deace83a943aa7128e71806d9cc46f62c` (blob `9fe82d44927109f4cff765f5c77f87d9741b499e`).

Shared fixture arithmetic, recomputed by hand from the source and the constants: `make_bars` (`17-41`) sets `open = close`, `high = close + 1.0`, `low = close - 1.0`, `spread_points = 2`; `make_spec` (`44-52`) sets `point_size 0.01`, `slippage_points 1` (slippage `0.01`), commission `0` in the three T-012 tests. With every bar at 100.0, `TR = max(101−99, |101−100|, |99−100|) = 2` on every bar, so `ATR(14)[50] = 2.00` and `distance = 0.5 × 2.00 = 1.00`.

**Test 1 — `test_short_stop_trigger_uses_ask_high_including_spread` (`228-244`).**
Assertions, verbatim: `assert result.trades[0].exit_reason == "STOP_LOSS"` (`242`), `assert result.trades[0].stop_price == Decimal("101.02")` (`243`), `assert result.trades[0].exit_price == Decimal("101.03")` (`244`).
Recomputation: signal bar 50 has spread 2 ⇒ `signal_ask_close = 100.02`, stop `101.02`, target `99.02`. Bar 52 (`open 100.0, high 101.0, low 99.5, spread 2`, lines `232-234`) gives `ask_open 100.02 < 101.02` and `ask_high 101.02 >= 101.02` ⇒ stop at the level ⇒ `buy_at(101.02) = 101.03`.
Pre-fix: stop `100.00 + 1.00 = 101.00`, BID high `101.00 >= 101.00` ⇒ stop at `101.01`; `242` still passes, `243` fails (`101.00`), `244` fails (`101.01`). Reverting only the trigger space produces no hit at all (BID high `101.00 < 101.02` ⇒ end of data), so the test needs both halves of the fix. It sits exactly on `ask_high == stop`, pinning the inclusive `>=`.

**Test 2 — `test_short_target_does_not_trigger_on_bid_low_alone` (`247-268`).**
Assertion: `assert result.trades[0].exit_reason == "END_OF_DATA"` (`268`).
Recomputation: signal bar 50 has `spread_points = 0` and `low 99.0` (`251-253`), so `signal_ask_close = 100.00`, stop `101.00`, target `99.00`. Bar 52 has `low 98.99` with spread 2 ⇒ `ask_low 99.01`, one point above the target; bars 53-54 (`high 100.5, low 99.5`) give `ask_high 100.52 < 101.00` and `ask_low 99.52 > 99.00`. The short survives to the last bar.
Pre-fix: BID-only triggers see `98.99 <= 99.00` ⇒ `TAKE_PROFIT` at `99.01`, and `268` fails. Because the signal bar's spread is 0, the target is `99.00` under both anchoring rules, so this test can only detect a revert of the trigger space, never of the ASK-close anchoring. Its BID/ASK margin is exactly one point.

**Test 3 — `test_short_stop_gap_uses_ask_open_and_adverse_slippage` (`272-293`).**
Assertions, verbatim: `assert trade.exit_reason == "STOP_LOSS"` (`290`), `assert trade.stop_price == Decimal("101.02")` (`291`), and, under the comment `# Gap fill is the current bar ASK open (101.12) plus one point slippage.`, `assert trade.exit_price == Decimal("101.13")` (`293`).
Recomputation: stop `101.02` as in test 1. Bar 52 `open 101.10` (`279`) is already above the stop before spread; `ask_open = 101.12 >= 101.02` selects the gap branch ⇒ `buy_at(101.12) = 101.13`.
Pre-fix: stop `101.00`, BID open `101.10 >= 101.00` ⇒ stop at `101.11`; `290` passes, `291` fails, `293` fails. The exit price also separates fill-at-open (`101.13`) from fill-at-level (`101.03`), so the gap rule is pinned independently of the spread. This is the only one of the four tests that covers a gap through the stop.

**Test 4 — `test_opposite_signal_bars_held_uses_actual_exit_bar` (`297-312`).**
Assertions: `assert result.trades[0].exit_reason == "OPPOSITE_SIGNAL"` (`311`), `assert result.trades[0].bars_held == 3` (`312`).
Recomputation: `make_spec()` leaves `stop_atr_period` unset, so no stop or target exists. A LONG signal at bar 50 enters at bar 51 (`buy_fill = 100.00 + 0.02 + 0.01 = 100.03`, `entry_index = 51`); a SHORT signal at bar 53 closes it at bar 54's open, recorded with index 54, so `bars_held = 54 − 51 = 3`.
Pre-fix: `close_position` booked the exit at `entry_index` ⇒ `bars_held = 0`; `312` fails, `311` passes. The asserted trade is LONG, so this test does not exercise the short exit; it does create a second short trade (entry bar 54, end of data on bar 54, `bars_held = 0`) and asserts nothing about it.

**Regression detection.** All four tests fail on the pre-fix engine, but not every assertion discriminates: in tests 1 and 3 the `exit_reason` assertion passes pre-fix and the two price assertions carry the discrimination; in test 4 only `bars_held` discriminates; only test 2's single assertion discriminates outright. Coverage gaps, which no removal of the fix would trip:

1. Short take-profit is never positively asserted: the string `TAKE_PROFIT` (case-sensitive) occurs zero times in the audited file, so a regression that disabled or mispriced the short target (`backtest.py:527-528`) would leave every test green.
2. The short target level is unpinned: `take_profit_price` occurs zero times in the audited file, so a revert of `target_price = signal_ask_close - target_distance` (`582`) is undetectable.
3. Slippage direction and magnitude rest on one combined number (`101.13` in test 3); `slippage_points` is 1 in every test, 0 is never covered, the `buy fill must be positive` guard (`533-535`) is never reached, and no assertion states as an inequality that the short exit is worse than the trigger level.
4. Boundaries: only `ask_high == stop` (test 1) is exercised. Untested are `ask_open == stop` (the branch boundary between `521` and `523`), `ask_open == target`, `ask_high == target`, and the stop-wins rule (`491-492`) for shorts.
5. The entry-bar exclusion (`548`) is exercised structurally only; no bar at the entry index is given a range that would cross the stop.
6. Long/short symmetry is absent from this file: there is no long-side ATR stop/target test, so the long branch (`505-515`) is unasserted here.
7. Exit index has one data point (`bars_held == 3`, long, opposite signal); no `bars_held` assertion exists for a stop/target exit (tests 1 and 3 exit one bar after entry, so `1` is available) or for end-of-data.
8. Exit time has one assertion, and it is not a short exit: `112` pins the end-of-data `+5 min` convention only; the opposite-signal "next bar open, +0 min" convention (`481-483`) is never asserted.
9. Tests 1-3 assert on `result.trades[0]` without asserting `len(result.trades) == 1`, so a phantom earlier trade would silently change which trade is checked.
10. Test 2's discrimination margin is exactly one point; any change to `point_size` or to bar 52's `spread_points` silently nulls it.

**Execution evidence.** The two recorded run outputs are the same file: `red.log` and `green.log` are 109 bytes each and byte-identical, SHA-256 `e2fb11f3c2159e92d49439b7c11beac83539dde6b37d928979510f6941e8e284`, and each contains only:

```
ERROR: file or directory not found: tests/unit/test_backtest.py
System.Management.Automation.RemoteException
```

The accompanying structured records both report `exit: 4`, `passed: 0`, `failed: 0`, `failed_tests: []`. The green record's own standard error shows why: `Set-Location : Cannot find path '…\.work\t012-inspection\cand\ایجنت\xauusd-guardian' because it does not exist.` No test executed in either record, so there are no counts to quote and no evidence that the red run even selected the four T-012 tests. The two archives that would carry the reviewed files are unchanged and match their recorded digests: `basefile.zip` `eedf28df520e9f57273922dfefe8fba68fa2b4ef9fe01f45e5d45037f710a3b3` (8,315 B), `cand.zip` `1d7c59634c92b523b7e5b3fde99540ba91cbe795f21eec0727771c9a735e10d8` (2,608,701 B).

## 4. Acceptance criteria

Statuses are those settled by the inspection: `PASS` = directly verified from source or git; `FAIL` = a concrete defect demonstrated; `NEEDS EVIDENCE` = the available evidence cannot decide. No status was upgraded in this report.

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| C1 | Baseline identity: full SHA, parent, branch and the reviewed delta proven from git | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c`, parent `29629ee8a07587ef594ab7b3f47accc4add2ccb8`, tree `9bbdcc5895dd727381b3bf11ddabd1de941ba408`, subject `test(guardian): cover short ASK stop gap-through-open`; only ref `remotes/origin/fix/atr-short-ask-current-base-20261204`; engine blob `cb3d2b7c…`, test blob `9fe82d44…`; delta `e41a55d` 23/13 plus three test commits (61/0, 5/2, 26/0), all reproduced with git on this repository |
| C2 | Short levels: ATR stop and target anchored in ASK space, mirroring the long formulas | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c` · `backtest.py:580-582` `signal_ask_close = signal_close + Decimal(bar.spread_points) * spec.point_size` / `stop_price = signal_ask_close + distance` / `target_price = signal_ask_close - target_distance`; long mirror `573-575` `stop_price = signal_close - distance` / `target_price = signal_close + target_distance` |
| C3 | Short triggers evaluated on the same bar's ASK OHLC (BID + recorded spread) | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c` · `backtest.py:519-520` `spread = Decimal(bar.spread_points) * spec.point_size` / `ask_open, ask_high, ask_low = opening + spread, high + spread, low + spread`; comparisons `521`, `523`, `525`, `527`; entry bar excluded at `548` |
| C4 | Gap through the stop fills at that bar's ASK open, not at the stop level | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c` · `backtest.py:521-522` `if ask_open >= stop: return "STOP_LOSS", buy_at(ask_open)`; `531-532` `result = price + slippage`; test 3 separates `101.13` (open fill) from `101.03` (level fill) at `tests/unit/test_backtest.py:293` |
| C5 | Exit price correct, one adverse slippage in the right direction, and the exit index/time of the real exit bar | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c` · `backtest.py:552` `record_exit(exit_price, bar.time_utc.astimezone(timezone.utc), index, reason)`; `562` `close_position(next_bar, "open", "OPPOSITE_SIGNAL", index + 1)`; `595` `close_position(bars[-1], "close", "END_OF_DATA", len(bars) - 1)`; `472` `bars_held=max(0, bar_index - int(position["entry_index"]))`; `531-541` single slippage, `439` single spread. Recorded limit: intrabar exits are timestamped at the bar open (`552`) while the close path adds 5 min (`481-483`) — pre-existing, both sides |
| C6 | Invariants: long behaviour unchanged, commission once per round trip, no unrelated change | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c` · `git diff 32634425… cb3d2b7c…` = 23/13 in 7 hunks confined to `close_position` + call sites (`476`, `484`, `562`, `595`), short triggers (`517-529`) and short levels (`576-582`), plus two comments (`506`, `573`); commission once at `459` and `468`; `bars_held` likewise corrected on long opposite-signal/end-of-data exits, which is the same index defect and changes no long price |
| C7 | Tests are discriminators: the four T-012 tests fail on the pre-fix engine, pass on `5afffc2`, and cover the gap and adverse slippage | NEEDS EVIDENCE | `5afffc2deace83a943aa7128e71806d9cc46f62c` · **no test executed**: `red.log` and `green.log` are both 109 B with SHA-256 `e2fb11f3c2159e92d49439b7c11beac83539dde6b37d928979510f6941e8e284`, containing only `ERROR: file or directory not found: tests/unit/test_backtest.py`; structured records `exit=4`, `passed=0`, `failed=0`, `failed_tests=[]`. What reading does establish: the four tests exist at `tests/unit/test_backtest.py:228`, `:247`, `:272`, `:297`, test 3 (`272-293`) is the only gap cover and pins the adverse slippage numerically (`101.12 + 0.01 = 101.13`), and hand recomputation shows each fails on the pre-fix blob. That is an inference from source, not a run result |
| C8 | T-012 branch condition: the two candidate branches carry a byte-identical engine patch, one canonical, the other superseded with provenance preserved | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c` · `git rev-parse d8cda47:<engine path>` = `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910`, identical to the target; merge base `ad2c7dde014e6a105cb23c85020491584c4ee5d2`; D-061 (2026-12-09T17:30:57Z) names `5afffc2`/PR #33 canonical and `d8cda47`/PR #30 superseded, with nothing closed, merged, rebased or deleted; `TASK_REGISTRY.md:28` records T-012 as `PASS` (classification) with merge/close still forbidden |
| C9 | Safety boundary: no live trading, no MT5 or order path, read-only inspection of a frozen copy | PASS | `5afffc2deace83a943aa7128e71806d9cc46f62c` · the module contains zero occurrences of `MetaTrader5`, `order_send` and `order_check`; its docstring states the boundary (`backtest.py:3-5`: `OHLC values are BID prices … No broker, account, order, network or persistence access.`) and the manifest records the fill convention only (`662`: `"fill_convention": "MT5 BID OHLC; buys pay BID+spread+slippage; sells receive BID-slippage"`); the patch touches only `domain/backtest.py` and tests. Reviewed artefacts unchanged: candidate files normalise to blobs `cb3d2b7c…` and `9fe82d44…`; archive digests `1d7c5963…` and `eedf28df…` match the recorded values. Qualification: the named frozen tree pair was never built, so read-only access was proven by hash effect, not by manifest |

## 5. Confirmed defects

D-1 · **Major — no execution evidence for acceptance.** Both recorded runs (green on the candidate, red on the pre-fix engine) did not execute, so the "4 red / green pass" claim carried in the T-005 and T-017 rows and in D-061 has no runtime support.
Evidence: `red.log` and `green.log` are 109 B and byte-identical (`e2fb11f3c2159e92d49439b7c11beac83539dde6b37d928979510f6941e8e284`), each containing only `ERROR: file or directory not found: tests/unit/test_backtest.py`; both structured records show `exit=4`, `passed=0`, `failed=0`, `failed_tests=[]`; the green record's standard error is `Set-Location : Cannot find path '…\.work\t012-inspection\cand\ایجنت\xauusd-guardian' because it does not exist.`

D-2 · **Major — the declared frozen tree pair was never built.** The inspection therefore ran on a pre-existing tree, not on a freshly constructed snapshot of the candidate paired with its pre-fix counterpart.
Evidence: the snapshot construction step ended with `exit=1` (`NameError: name 'r' is not defined` during archive extraction, then `Copy-Item : Cannot find path …`); `.work/t012-inspection/base/` contains only two empty directories (`base\ایجنت\xauusd-guardian`, no files) and `.work/t012-inspection/cand` does not exist.

D-3 · **Major — coverage hole on the target half of the defect T-005 describes.** No test asserts a short take-profit exit or a short `take_profit_price`, so reverting the short target anchor (`backtest.py:582`) would be caught by nothing.
Evidence: `take_profit_price` occurs 0 times and `TAKE_PROFIT` 0 times (case-sensitive) in `tests/unit/test_backtest.py` at `5afffc2deace83a943aa7128e71806d9cc46f62c`; in test 2 the signal bar's spread is 0, so the target is `99.00` under both anchoring rules and that test cannot see line `582`.

D-4 · **Minor — the D-061 statement "the two candidates differ by exactly one test" is scoped to one file.** The two tips differ across the whole tree by 10 files and 526 deletions because their bases differ; identity holds only at engine level.
Evidence: `git diff --stat 5afffc2 d8cda47` = 10 files changed, 2 insertions(+), 526 deletions(-), including `test_backtest_stops.py` (−81) and `purged_splits.py` (−246); merge base `ad2c7dde014e6a105cb23c85020491584c4ee5d2`, not a nearby common base.

D-5 · **Minor — a patch comment claims more than the code does.** It states the ATR distance is measured "in the same quote space as triggers", but only the anchor moved to ASK; the ATR itself is computed from BID OHLC.
Evidence: `backtest.py:577-579` `# Short exits are executed at ASK. Anchor levels to the` / `# signal bar's ASK close, not its BID close, so the ATR` / `# distance is measured in the same quote space as triggers.` versus `atr()` at `270-295`, which builds TR from `high`, `low` and `previous_close`.

D-6 · **Minor — the effect of the fix depends entirely on recorded spread.** If the feed does not record spread, the ASK series equals BID and short economics revert to pre-patch behaviour; and when bars come from resampling, each M5 bar carries the maximum spread of its M1 children, so a short trigger is compared against the worst spread in the interval.
Evidence: `guardian/contracts/market.py:62` `spread_points: int = 0`; `backtest.py:376` `spread_points=max(bar.spread_points for bar in group)`; effects at `519-520` and `580`.

D-7 · **Minor — stop/target trade duration can be understated by up to one bar.** An intrabar exit is timestamped at the bar's open while the close path adds five minutes. Pre-existing, symmetric, and outside this patch's scope.
Evidence: `backtest.py:552` (`bar.time_utc`) versus `481-483` (`timedelta(minutes=M5.minutes) if field == "close"`); the pre-fix blob behaves the same.

D-8 · **Minor — the trade record has no `exit_index` field.** The exit index is visible only indirectly through `bars_held` and `exit_time_utc`, so "the recorded exit index" cannot be asserted directly.
Evidence: `record_exit` at `backtest.py:450-473` derives `bars_held` from `bar_index` only; the field list of `BacktestTrade` at `backtest.py:117-131` has no `exit_index` member, and `as_dict` at `133-150` emits none.

D-9 · **Minor — the candidate is unreachable from `HEAD`, and the engine path does not exist in `HEAD`.** Any acceptance of this tree says nothing about the engine the working tree currently uses. Merge is deliberately forbidden, so this is a constraint on how acceptance may be read, not a defect of the candidate.
Evidence: `git merge-base --is-ancestor 5afffc2 HEAD` → exit 1; `git cat-file -e HEAD:ایجنت/xauusd-guardian/src/guardian/domain/backtest.py` → exit 128; only ref containing the candidate is `origin/fix/atr-short-ask-current-base-20261204`.

## 6. Missing evidence and open risks

**Missing evidence.**
1. A real green run on the candidate: both available records are empty (`exit=4`, `passed=0`, `failed=0`) and identify no test.
2. A real red run of the same four tests on the pre-fix engine: the red record is empty too, so "the same four tests" cannot be confirmed; the pre-fix engine itself is authentic (`32634425…` after line-ending normalisation) but no test was executed against it.
3. The frozen tree pair of the candidate and its pre-fix counterpart: construction failed with `exit=1`, `base/` stayed empty, `cand/` was never created.
4. CI status for `5afffc2` or PR #33: not reachable from this environment.
5. The retained red-proof output cited by T-017 and D-061 (4 failures on `d80e2a2`): only textual counts exist, and they do not agree with each other (D-061: 57 and 1224; `TASK_REGISTRY.md` T-005: 58 and 1225).
6. Any positive assertion on a short take-profit exit or on a short `take_profit_price` anywhere in the test suite.

**Open risks.**
- Whether the maximum ASK and the maximum BID of a bar occur at the same instant cannot be recovered from OHLC; the bar-level spread model is an approximation.
- Intrabar ordering between the stop and the target is not provable from bar data; it is resolved by the conservative "stop first" rule.
- Whether the recorded `spread_points` and `point_size` match the real broker's gold specification is undecidable here (the tests assume 0.01 and 2).
- Which of the parallel fix attempts on the same branch (`e41a55d` with blob `cb3d2b7c`, `c603c9e` with `c3c6d9b`, `3dcd58c`) is the project's intended version: only the candidate blob's identity can be stated — `cb3d2b7c`, first appearing in `e41a55d`, while `5afffc2` adds tests only.
- Whether the project's main engine at `HEAD` (`src/xauusd_research/backtest.py`) carries the same short-exit logic was not examined; it is a different module and outside this scope.

**Independence.** `INDEPENDENCE_NOT_ESTABLISHED`. Of the six conditions in the working protocol, two are met and four are not.
Met: (1) hashes independently reproduced — blobs `cb3d2b7c`, `9fe82d44`, `32634425`, both branch tips, merge base `ad2c7dd`, and the evidence-file digests all match the declared values; (2) verdict formed before reading the implementer's conclusions — no narrative report was used, and the reasoning was built from code, git and the raw records.
Not met: (3) separate identity and context — the inspection runs on the same repository, the same account and the same working chain as the implementation; (4) fresh execution environment — none was in play and none was demonstrated; (5) read-only access to a frozen snapshot — no such snapshot was built; what was read was the pre-existing tree plus git objects; (6) inability to modify source, tests, configuration, evidence or approvals — write access to the same tree is open and the working tree carries 137 modified entries, so inability cannot be claimed even though it was not exercised.

## 7. Tests executed

Nothing was executed for this report. The two recorded runs are reproduced exactly as recorded:

| Run | Command as recorded | Interpreter | Result as recorded | Exit code |
|---|---|---|---|---|
| Green, candidate | `python -m pytest tests/unit/test_backtest.py tests/unit/test_backtest_risk_layer.py -q -p no:cacheprovider` | not recorded in the output | `passed: 0`, `failed: 0`; standard error `Set-Location : Cannot find path '…\.work\t012-inspection\cand\ایجنت\xauusd-guardian' because it does not exist.`; log body `ERROR: file or directory not found: tests/unit/test_backtest.py` | 4 |
| Red, pre-fix engine | `python -m pytest tests/unit/test_backtest.py -q -k (4 T-012 tests) against the pre-fix engine` (recorded verbatim; `-k (4 T-012 tests)` is not a valid pytest keyword expression, so the string is a description rather than a runnable invocation) | not recorded in the output | `passed: 0`, `failed: 0`, `failed_tests: []`; log body identical to the green log | 4 |

Both logs carry the same digest `e2fb11f3c2159e92d49439b7c11beac83539dde6b37d928979510f6941e8e284`, so neither run produced any count. The counts quoted in earlier records (57 passed on the three backtest files, 1224 passed on the full unit suite; 58 and 1225 with the later test) are therefore unverified here, and the red baseline those records name (`d80e2a2`) is four commits before the true parent `e41a55d^` used for the revert analysis above.

A further environment fact bounds what could be reproduced here at all: the interpreter available on this machine is Python 3.13.15, and `pytest` is not importable in it, while the project records that the quoted counts were produced on Python 3.11.8 with pytest 9.2.0. A byte-identical re-run of either recorded command is therefore not available in this environment without building a different one, which is why no execution was attempted and why the counts stay unverified rather than being replaced by fresh ones.

The only verification performed is static, and it is reproducible without executing the suite: each test's expected price was recomputed from the fixture constants (`make_bars` `17-41`, `make_spec` `44-52`) and the engine expressions (`444-448`, `519-528`, `531-541`, `569-582`), then recomputed again against the pre-fix blob `32634425aec945595c2cbb249ed8b5bf3aa58ebf` to establish which assertion fails there — `101.02`/`101.03` in test 1, `END_OF_DATA` in test 2, `101.02`/`101.13` in test 3, `bars_held 3` in test 4.

## 8. Verdict and remaining conditions

**Overall verdict: `NEEDS EVIDENCE`.** Not `FAIL`, because no concrete defect was demonstrated in the behaviour of the patch: short levels and triggers are in ASK space and mirror the long formulas (C2, C3); a gap through the stop fills at the ASK open, not at the level (C4); all three exit paths apply one slippage in the adverse direction and record the real exit bar, removing the "exit index = entry index" defect (C5); the block-level diff shows nothing else changed and commission stays once per round trip (C6); the engine patch is identical on both candidate branches with one canonical and one superseded (C8); the safety boundary holds (C9). Not `PASS`, because C7 cannot be resolved: both recorded runs executed nothing, so neither the green pass on the candidate nor the red failure of the same four tests can be demonstrated. The tests look like genuine discriminators by arithmetic, but that is an inference from source, not a run result, and the short take-profit half of the defect has no positive test at all.

**Acceptability under T-012: yes, in the narrow sense the criterion defines.** T-012 requires exactly one branch kept and the other marked superseded with provenance preserved; that is satisfied (C8, D-061, `TASK_REGISTRY.md:28`). This is acceptance of the candidate as T-012's reference only. It is not engineering acceptance, not a gate pass and not permission to merge or trade: gate G2 remains `IN_PROGRESS` and G9 remains `BLOCKED`, and this verdict changes neither.

**Remaining conditions.**
1. One real green run on the exact candidate tree (engine blob `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910`, test blob `9fe82d44927109f4cff765f5c77f87d9741b499e`), recording the interpreter, exit code, counts and the identifier of every test.
2. One real red run of the same four tests (`tests/unit/test_backtest.py:228`, `:247`, `:272`, `:297`) on the pre-fix engine blob `32634425aec945595c2cbb249ed8b5bf3aa58ebf`; the recorded baseline `d80e2a2` would serve only if its engine blob is re-verified as identical to that parent.
3. A positive short take-profit test asserting `take_profit_price`, plus a `bars_held` assertion on a short stop exit, so the target half of the defect is covered.
4. A frozen snapshot with a manifest, so the next inspection has a read-only basis instead of a pre-existing tree.
5. The verdict recorded in `docs/agent-log/` with an identical copy in `ایجنت/agent-log/`, including files, digests, commands and exit codes.
6. The fate of the third parallel attempt (`c603c9e`/`c3c6d9b` and `3dcd58c`) settled in D-061, and the scope of its "differ by one test" statement corrected.
7. A decision on how the fix reaches the branch in use before G2 is read as engine correctness.
8. Independence: a separate identity, a fresh environment and denied write access — without them the verdict stays `INDEPENDENCE_NOT_ESTABLISHED` even once the execution evidence exists.

## 9. Scope and restrictions observed

Code, tests and history were read only. Nothing under `ایجنت/xauusd-guardian/` was edited, moved, formatted or executed: the engine and test sources were read at their commit blobs (`cb3d2b7c…`, `9fe82d44…`) and the pre-fix engine at `32634425…`, and `legacy/source/` was neither read for execution nor touched. No test, backtest or engine call was run.

The material read was a frozen copy: git objects addressed by SHA, plus two sealed archives whose digests (`eedf28df…`, `1d7c5963…`) are unchanged before and after. The qualification stated in C9 stands — no new snapshot pair was constructed for this inspection, so read-only access rests on hash comparison rather than on a manifest, and the absence of that pair is recorded as defect D-2.

This report and its log entry are the only files written, at the repository owner's instruction: `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261209.md` (this file) and the identical pair `docs/agent-log/` + `ایجنت/agent-log/2026-12-10-t012-independent-inspection.md`. No other file was created, modified or deleted; `vault/STATUS.md` and `docs/CURRENT_STATE.md` were left unchanged because no stage or project status changed.

No commit, no push, no branch or `HEAD` change, no rebase, no `reset`/`clean`/`stash`, and no pull-request action of any kind was taken. No decision record, task registry or acceptance record was edited; D-061 and `TASK_REGISTRY.md` are cited as read, not amended. No live or demo trade was placed, no MT5 connection was made, and nothing in this report grants or implies trading authorization: technical acceptance of a commit is not permission to trade.
