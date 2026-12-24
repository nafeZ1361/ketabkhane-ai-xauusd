# Independent Technical Inspection - T-012 at 5afffc2

## Persian executive summary

۱. این گزارش، بازرسی فنی کامیت `5afffc2deace83a943aa7128e71806d9cc46f62c` را برای T-012 (معناشناسی ASK در خروج پوزیشن شورت) ثبت می‌کند: هویت baseline از گیت، پچ موتور، چهار آزمون تمایزدهنده، نه معیار پذیرش، و اجرای هر دو سمت قرمز و سبز.

۲. هر نه معیار C1..C9 با شاهد قابل‌بررسی PASS شد و در مسیر خروج شورت هیچ نقص رفتاری یافت نشد.

۳. چهار آزمون T-012 روی موتور پیش‌رفع `d80e2a2` شکست می‌خورند (`4 failed, 24 deselected in 0.69s`، exit 1) و روی نامزد پاس می‌شوند (`45 passed in 1.41s`، exit 0)؛ این دو نتیجه در همین بازرسی اجرا و بازتولید شد، نه فقط از لاگ توسعه‌دهنده نقل شود.

۴. تنها مسیر متفاوت دو درخت منجمد، فایل موتور است؛ دلتای آن محدود به لنگر ATR شورت روی ASK close، ماشه و پرکردن ASK، گپ و ایندکس واقعی خروج است.

۵. باقی‌مانده‌ها در لایهٔ شاهد و پوشش‌اند: رکوردهای اجرای ثبت‌شده شمارندهٔ معتبر ندارند، مرز دقیق target و تقارن سمت LONG آزمون ندارد، و دو قرارداد زمان خروج هم‌زیستی دارند.

۶. حکم فنی PASS است؛ اما این بازرسی «مستقل» نیست: از شش شرط استقلال پروتکل، دو شرط برآورده شد (بازتولید مستقل هش‌ها و حکم بسته‌بندی‌شده پیش از دیدن نتیجهٔ توسعه‌دهنده) و چهار شرط نه.

۷. تنها شرط باقی‌مانده اثبات استقلال است (هویت و محیط اجرای جدا، دسترسی فقط‌خواندنی اثبات‌شده)؛ تا آن زمان گیت G2 در `IN_PROGRESS` و G9 در `BLOCKED` می‌ماند (`ایجنت/xauusd-guardian/ACCEPTANCE_GATES.md:11`, `:18`).

## 1. Baseline

Every identifier below was read from the repository during this inspection; none is copied from a commit message, a report or a task record.

| Item | Value | How it was read |
|---|---|---|
| Target commit | `5afffc2deace83a943aa7128e71806d9cc46f62c` | `git rev-parse 5afffc2^{commit}` |
| Tree | `9bbdcc5895dd727381b3bf11ddabd1de941ba408` | `git rev-parse 5afffc2^{tree}` |
| Parent | `29629ee8a07587ef594ab7b3f47accc4add2ccb8` | `git log -1 --format=%P 5afffc2` |
| Author date | 2026-12-05T23:32:42+03:30 | `git log -1 --format=%ai` |
| Subject | `test(guardian): cover short ASK stop gap-through-open` | `git log -1 --format=%s` |
| Refs containing it | `remotes/origin/fix/atr-short-ask-current-base-20261204` only | `git branch -a --contains 5afffc2` |

The local checkout is `fix/w1-timezone-validation` at `fa642b724cd3b5cc0d83e59b608dae646fde81b5`; the target commit is absent from that history, so the candidate could only be inspected through git objects and a frozen copy, never by checking out.

**What the target commit actually changes.** `git diff --stat 29629ee 5afffc2` returns one file, `ایجنت/xauusd-guardian/tests/unit/test_backtest.py`, `26 insertions(+)`, nothing deleted. The target commit touches no source file.

**Where the engine change lives.** The candidate engine blob at `5afffc2` is `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910`, and the parent `29629ee` carries the same blob, so the engine change is not in the target commit. `git log --oneline -6 5afffc2` gives the chain `e41a55d` (fix) → `0f49265` (tests) → `29629ee` (tests) → `5afffc2` (tests); the engine patch landed at `e41a55d`. This matters for reading the diff: comparing `5afffc2` with its parent shows tests only, and the engine delta has to be measured against the pre-fix commit.

**Pre-fix engine.** `d80e2a2c50bc4ef3dda98d870e69acda29a1a230` (commit `d80e2a2`, `Record purged ML walk-forward CI evidence`) carries the pre-fix engine `ایجنت/xauusd-guardian/src/guardian/domain/backtest.py` at blob `32634425aec945595c2cbb249ed8b5bf3aa58ebf`. The string `ask` does not occur in that file at all: 0 matches, case-insensitive. That absence is the defect being remedied - every short exit decision was taken on raw BID prices.

**The frozen snapshot.** Two trees, 404 files each, which equals `git ls-tree -r --name-only 5afffc2 -- ایجنت/xauusd-guardian` (404 paths) and the same count at `d80e2a2` (404 paths). In this inspection the SHA-256 of every file in both trees was computed and compared path by path: exactly one path differs, `ایجنت/xauusd-guardian/src/guardian/domain/backtest.py`; nothing is present on one side only.

- `git hash-object` of the candidate snapshot engine → `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910` = `git rev-parse 5afffc2:ایجنت/xauusd-guardian/src/guardian/domain/backtest.py`.
- `git hash-object` of the pre-fix snapshot engine → `32634425aec945595c2cbb249ed8b5bf3aa58ebf` = `git rev-parse d80e2a2:ایجنت/xauusd-guardian/src/guardian/domain/backtest.py`.
- Both snapshot copies of `tests/unit/test_backtest.py` hash to `9fe82d44927109f4cff765f5c77f87d9741b499e`, the blob at `5afffc2` (`d80e2a2` carries `537fb51412dc1489cfe9d089a0f206bef7435bcf` for that path).

Consequence, stated plainly: the pre-fix tree is the candidate tree with the engine replaced by the pre-fix version, and it carries the candidate's test file. Any difference in test outcome between the two trees is therefore attributable to the engine and to nothing else. It also means the "before" side is a constructed pre-fix tree, not a verbatim checkout of `d80e2a2`.

**Second candidate branch.** `d8cda47d4e6fd2077328c8613ba7b53a5c08693c` (`fix/backtest-short-exit-spread-20261204`) carries the identical engine blob `cb3d2b7c…`; its test file blob is `4d37d181e3d95d9f328ade15fc4038de4ae1f52f`; the merge base of the two tips is `ad2c7dde014e6a105cb23c85020491584c4ee5d2` (`git merge-base d8cda47 5afffc2`). `git diff --quiet d8cda47 5afffc2 -- ایجنت/xauusd-guardian/src/guardian/domain/backtest.py` returns exit 0.

**Repository state during the inspection.** HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5`, branch `fix/w1-timezone-validation`, 155 worktree entries (13 modified, 142 untracked), read at 2026-12-09T21:16:04Z. The dirty state is pre-existing user work and was not touched.

## 2. Engine, short side

Path `ایجنت/xauusd-guardian/src/guardian/domain/backtest.py`, 686 lines, blob `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910` at `5afffc2deace83a943aa7128e71806d9cc46f62c`; every line number below is that file at that blob. The pre-fix comparisons are the same path at blob `32634425…` (`d80e2a2`).

**2.1 Entry.** A short sells at the next bar's BID open minus one slippage unit. The signal for bar `i` is read at `:555` and executed against `bars[i+1]` (`:558`): `entry_price = buy_fill(next_bar, "open") if direction is Direction.LONG else sell_fill(next_bar, "open")` (`:563`). A short takes `sell_fill`, defined at `:444-445` as `result = bid_price(bar, field) - slippage`, with `slippage = spec.slippage_points * spec.point_size` (`:432`). No spread is added at entry, because a sale receives the BID; the spread is paid on the buy-back. Slippage direction is adverse and the result must stay positive (`:446-447`). A signal on the last bar is discarded (`index + 1 >= len(bars)`, `:556`), so no position is booked without a following bar.

**2.2 Levels.** Short levels are ASK prices. ATR is read for the signal bar only, `known = atr_values[index]` (`:567`), and `atr()` guarantees no look-ahead: `result[i]` is known at the close of bar `i` and uses bars `0..i` only (`:270-295`, docstring `:272-277`). The anchor is `signal_close = _price(f"bars[{index}].close", bar.close)` (`:569`), a BID close, converted to the exit-side quote at `:580`: `signal_ask_close = signal_close + Decimal(bar.spread_points) * spec.point_size`; then `stop_price = signal_ask_close + distance` (`:581`) and `target_price = signal_ask_close - target_distance` (`:582`), with `distance = known * spec.stop_atr_multiple` and `target_distance = known * spec.take_profit_atr_multiple` (`:570-571`). ATR is a price difference, so computing it from BID OHLC does not put the level in the wrong quote space. If ATR is still unknown (`index < period`) no levels are set and `stop_or_target` returns `None` (`:500-501`), leaving only the opposite-signal and end-of-data exits.

**2.3 Triggers.** The exit bar's BID OHLC is converted with that bar's own recorded spread: `spread = Decimal(bar.spread_points) * spec.point_size` (`:519`) and `ask_open, ask_high, ask_low = opening + spread, high + spread, low + spread` (`:520`), where `opening`, `high`, `low` come from `_price("open"…)`, `_price("high"…)`, `_price("low"…)` (`:502-504`). Stop tests: `if ask_open >= stop` (`:521`), then `if ask_high >= stop` (`:523`). Target tests: `if ask_open <= target` (`:525`), then `if ask_low <= target` (`:527`). Stop precedes target, so a bar containing both resolves to the stop (`:521-524` before `:525-528`; stated in the docstring at `:490-493`). The entry bar is never evaluated (`:548`, `if position is not None and index > int(position["entry_index"])`).

**2.4 Gap through the stop.** A bar opening at or beyond the short stop does not fill at the level: `if ask_open >= stop: return "STOP_LOSS", buy_at(ask_open)` (`:521-522`), and `buy_at` is `result = price + slippage` (`:531-535`). The recorded exit price is therefore the gapped ASK open plus one slippage unit, and the stop level is never recorded as the fill. The committed test corroborates the arithmetic with `point_size 0.01` and a 2-point spread on the exit bar: BID open 101.10 → ASK 101.12 → `+0.01` = 101.13, asserted at `tests/unit/test_backtest.py:293`.

**2.5 Take-profit.** Mirrored. `if ask_open <= target: return "TAKE_PROFIT", buy_at(ask_open)` (`:525-526`) fills at the gapped ASK open plus slippage; `if ask_low <= target: … buy_at(target)` (`:527-528`) fills at the level plus slippage. The level is an ASK price and the trigger is on ASK, so no spread is counted twice. A gap through a take-profit filling at the better available price is the correct outcome for a resting limit buy, and the long side behaves the same way (`:511-512`).

**2.6 Slippage and exit price.** The exit side is chosen once at `:480`, `exit_price = sell_fill(bar, field) if side is Direction.LONG else buy_fill(bar, field)`; `buy_fill` = `bid_price(bar, field) + Decimal(bar.spread_points) * spec.point_size + slippage` (`:438-439`), `sell_fill` = `bid_price(bar, field) - slippage` (`:444-445`). Slippage is always adverse and applied exactly once per fill: the intrabar path never calls `close_position`; `stop_or_target` returns an already-costed price through `buy_at`/`sell_at` (`:531-541`) which `:552` books with `record_exit` directly. A short round trip pays one spread plus two slippage units, the exact mirror of the long side.

**2.7 Exit index and time.** All three exit paths pass the bar that produced the fill. Intrabar: `record_exit(exit_price, bar.time_utc.astimezone(timezone.utc), index, reason)` (`:552`) - the triggering bar. Opposite signal: `close_position(next_bar, "open", "OPPOSITE_SIGNAL", index + 1)` (`:562`). End of data: `close_position(bars[-1], "close", "END_OF_DATA", len(bars) - 1)` (`:595`). `bars_held` is `max(0, bar_index - int(position["entry_index"]))` (`:472`) with `"entry_index": index + 1` (`:589`). The index is not stored on the trade - the `BacktestTrade` fields at `:118-131` have no exit index - so it reaches output only through `bars_held`.

The pre-fix engine failed exactly here: `def close_position(bar, field, reason)` (`:476` pre-fix) took no index, and `index = int(position["entry_index"])` then `record_exit(exit_price, exit_time, index, reason)` (`:484-485` pre-fix) pinned every close to the entry bar, forcing `bars_held = 0`. The recorded red run shows the consequence as `assert 0 == 3` at `tests/unit/test_backtest.py:312`, and the same failure was reproduced in this inspection.

**2.8 Long and short consistency.** Long levels are BID (`stop_price = signal_close - distance`, `target_price = signal_close + target_distance`, `:574-575`) with triggers on raw BID (`opening <= stop`, `low <= stop`, `opening >= target`, `high >= target`, `:507-514`); entry buys ASK (`:438-439` at `:563`), exit sells BID (`:444-445`). Short is the reflection: levels in ASK (`:580-582`), triggers on the ASK series (`:519-528`), entry sells BID, exit buys ASK. Each side anchors on its own exit-side quote of the signal bar, the formula shapes are reflected, and intrabar priority, the entry-bar skip and one-slippage-per-fill are identical. Each round trip pays exactly one spread plus two slippage units on both sides.

**2.9 Untouched surface.** The whole-tree comparison (§1) leaves one differing file. Inside it the delta is confined to the short exit path and the exit index: (a) the short branch of `stop_or_target` rewritten from BID tests to ASK tests with the open-gap cases (`:517-528`); (b) the short level anchor changed from `stop_price = signal_close + distance` (pre-fix `:571`) to the ASK-anchored form (`:576-582`); (c) `close_position` gained a `bar_index` parameter (`:476`) and its two call sites pass `index + 1` (`:562`) and `len(bars) - 1` (`:595`); (d) two comment lines added, one inside the LONG branch (`:506`) and one above the long levels (`:573`) - the long pricing code (`:505-515`) is unchanged. Commission is deducted once per trade inside `record_exit` (`:459`, `:468`), and the intrabar path passes through the same function, so no path can charge it twice.

## 3. Tests and evidence

Path `ایجنت/xauusd-guardian/tests/unit/test_backtest.py`, 360 lines, blob `9fe82d44927109f4cff765f5c77f87d9741b499e`, identical in both frozen trees and equal to the blob at `5afffc2`. The four T-012 tests were not adjusted to fit the implementation: the test file is byte-identical on the pre-fix side.

**Shared fixture arithmetic**, recomputed from the source and confirmed by both runs: `make_bars` sets `open = close = 100.0`, `high = 101.0`, `low = 99.0`, `spread_points = 2`; `make_spec` sets `point_size = 0.01`, `slippage_points = 1` (slippage 0.01), commission 0 in the T-012 tests. With every bar at 100.0 the true range is `max(101−99, |101−100|, |99−100|) = 2` on every bar, so `ATR(14)[50] = 2.00` and `distance = 0.5 × 2.00 = 1.00`.

| Test | Lines | Assertions (verbatim) | Distinguishes BID/ASK | Covers gap | Fails if the fix is reverted |
|---|---|---|---|---|---|
| `test_short_stop_trigger_uses_ask_high_including_spread` | `228-244` | `assert result.trades[0].exit_reason == "STOP_LOSS"` (`:242`); `assert result.trades[0].stop_price == Decimal("101.02")` (`:243`); `assert result.trades[0].exit_price == Decimal("101.03")` (`:244`) | yes | no | yes |
| `test_short_target_does_not_trigger_on_bid_low_alone` | `247-268` | `assert result.trades[0].exit_reason == "END_OF_DATA"` (`:268`) | yes | no | yes |
| `test_short_stop_gap_uses_ask_open_and_adverse_slippage` | `272-293` | `assert trade.exit_reason == "STOP_LOSS"` (`:290`); `assert trade.stop_price == Decimal("101.02")` (`:291`); `assert trade.exit_price == Decimal("101.13")` (`:293`) | yes | yes | yes |
| `test_opposite_signal_bars_held_uses_actual_exit_bar` | `297-312` | `assert result.trades[0].exit_reason == "OPPOSITE_SIGNAL"` (`:311`); `assert result.trades[0].bars_held == 3` (`:312`) | no | no | yes |

**What each test pins down.**

- Test 1: signal bar 50 carries spread 2, so the ASK close is 100.02 and the stop is 101.02; bar 52 has `high = 101.0`, so `ask_high = 101.00 + 0.02 = 101.02`, equal to the stop, and the fill is `101.02 + 0.01 = 101.03`. BID high 101.00 is below the stop, so only the spread produces the trigger - the test separates BID from ASK and covers the equality boundary on the stop side.
- Test 2: the signal bar carries spread 0, so the anchor correction is invisible here (both the corrected and the unrepaired anchor give stop 101.00 and target 99.00); bar 52 has `low = 98.99`, `ask_low = 98.99 + 0.02 = 99.01 > 99.00`, so no trigger and the position closes at end of data. Pre-fix, BID low 98.99 ≤ 99.00 produced `TAKE_PROFIT`, which is why the assertion separates the two engines.
- Test 3: bar 52 opens at 101.10, `ask_open = 101.12 ≥ 101.02`, so the fill is the gapped open, `101.12 + 0.01 = 101.13`. BID open is already above the stop, so the gap genuinely passes through it; filling at the level (101.03) or in BID (101.11) breaks the assertion.
- Test 4: LONG enters at index 51, a SHORT signal at bar 53 closes it at the open of bar 54, so `54 − 51 = 3`. This is the only test that measures the exit-index change, and it does so for the opposite-signal path.

**Discrimination, observed.** Run against the pre-fix engine, the four tests fail with exactly these messages: `assert Decimal('101.00') == Decimal('101.02')` at `tests/unit/test_backtest.py:243`; `assert 'TAKE_PROFIT' == 'END_OF_DATA'` at `:268`; `assert Decimal('101.00') == Decimal('101.02')` at `:291`; `assert 0 == 3` at `:312`. Each failure is the pre-fix number against the fixed expectation, so no test passes for an unrelated reason.

**Evidence quality of the recorded runs.** The structured run records report `passed: 0`, `failed: 0` for both runs and carry no per-test result; the red record's command string is a description (`… -k (4 T-012 tests) against the pre-fix engine`), not a runnable invocation. The green log is 79 bytes and contains a single progress line with no count. The reason is configuration, not truncation: the project's `pyproject.toml:13-16` sets `addopts = "-q --strict-markers"`, and the recorded command adds another `-q`, so verbosity is −2 and pytest suppresses the summary line. Replaying the same command in this inspection produced the same 79-character line and no count, which is the shape of the recorded log.

**Coverage gaps found by reading the tests.**

- Equal spread on the signal bar and the trigger bar in tests 1 and 3, so using the wrong bar's spread changes no number; test 2 is the only one with different spreads (0 and 2) and it asserts no price.
- The target boundary is one point away (`ask_low 99.01` against `target 99.00`), so an engine using `<` instead of `<=` on the target branch would still pass. The stop side does cover equality (`ask_high 101.02` against stop `101.02`).
- The entry-bar skip is not discriminated: in test 1 bar 51 itself has `ask_high = 101.02 = stop`, so an engine that evaluated the entry bar would produce the same `exit_price`, `stop_price` and `exit_reason`; only `bars_held` and `exit_time_utc` would differ, and neither is asserted in the stop tests.
- No stop or gap test asserts `exit_time_utc` or `bars_held`, so the exit index of the stop path is untested even though the fix changed it.
- The end-of-data path has no discriminator for the exit index: the only related test (`test_open_position_is_closed_at_final_bar_close`, `:109`) asserts `exit_time_utc` only, which is identical before and after the fix.
- Slippage is exercised at one value (1 point) and only in the adverse direction; no short exit price is asserted on the target, end-of-data or opposite-signal paths.
- No test pins the long stop on BID (`test_buy_fill_pays_full_recorded_bid_ask_spread_and_slippage` at `:76` covers the long entry only), so a regression that moved the long trigger to ASK would not be caught by this file. The project registry records a long-symmetry proof as a review artefact that was never applied to a branch (`ایجنت/xauusd-guardian/TASK_REGISTRY.md:32`), and the same holds for the stop-before-target proof (`:42`), so neither is present on this commit.
- Uncovered branches: `ask_open <= target` (a favourable gap on a short exit), the stop-before-target priority on a bar containing both, and the two long gap branches.

## 4. Acceptance criteria

The nine criteria are the ones fixed before the runs: T-012's own acceptance condition from the registry (`ایجنت/xauusd-guardian/TASK_REGISTRY.md:28`, "exactly one branch kept, the other marked SUPERSEDED with provenance preserved") plus the engine and evidence requirements the assignment names. Status vocabulary is the assignment's: `PASS`, `FAIL`, `NEEDS EVIDENCE`. The evidence column marks `VERIFIED` where this inspection re-derived the fact itself and `CLAIMED` where the fact rests on a project record.

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| C1 | Baseline identity: full SHA, parent, branch and the diff under inspection proved from git | PASS | `VERIFIED`. `5afffc2deace83a943aa7128e71806d9cc46f62c`, tree `9bbdcc5895dd727381b3bf11ddabd1de941ba408`, parent `29629ee8a07587ef594ab7b3f47accc4add2ccb8`, contained only in `remotes/origin/fix/atr-short-ask-current-base-20261204`; `git diff --stat 29629ee 5afffc2` = `tests/unit/test_backtest.py` +26; the engine patch is measured at `e41a55d` from blob identity, not from the target commit's own diff |
| C2 | For SHORT, the ATR stop and target are anchored in ASK space and mirror the LONG formulas | PASS | `VERIFIED` by reading. `backtest.py:580-582` — `signal_ask_close = signal_close + Decimal(bar.spread_points) * spec.point_size`; `stop_price = signal_ask_close + distance`; `target_price = signal_ask_close - target_distance`; mirror at `:574-575`; ATR read only as `atr_values[index]` (`:567`) from a no-look-ahead series (`:270-295`) |
| C3 | Short stop and target are evaluated on the same bar's OHLC in ASK space (BID + that bar's recorded spread) | PASS | `VERIFIED` by reading. `:519-520` spread from `bar.spread_points`, `ask_open/ask_high/ask_low = opening/high/low + spread`; comparisons `:521`, `:523`, `:525`, `:527`; the pre-fix file contains no occurrence of `ask` (0 matches), which is the defect |
| C4 | A bar opening beyond the stop fills at that bar's ASK open, not at the stop level | PASS | `VERIFIED` by reading and by run. `:521-522` `if ask_open >= stop: return "STOP_LOSS", buy_at(ask_open)`; `buy_at` = `price + slippage` (`:531-535`); test 3 asserts `exit_price == Decimal("101.13")` (`tests/unit/test_backtest.py:293`), which equals `101.10 + 0.02 + 0.01` |
| C5 | Exit price correct, slippage adverse and applied once, and the recorded index/time is the bar that produced the fill | PASS | `VERIFIED` by reading and by run. `buy_fill` `:438-439`, `sell_fill` `:444-445`; the intrabar path returns a costed price and books it directly at `:552`, so no second application; indices `:552` (`index`), `:562` (`index + 1`), `:595` (`len(bars) - 1`); `bars_held` `:472`. Pre-fix `:484-485` pinned the entry index and produced `bars_held = 0`; the red run reproduces `assert 0 == 3` |
| C6 | LONG behaviour unchanged, commission charged once per round trip, no unrelated change in the patch | PASS | `VERIFIED`. Whole-tree SHA-256 comparison of 404 files per tree: one differing path only. Inside it, the delta is the short trigger branch (`:517-528`), the short anchor (`:576-582`), the `close_position` signature (`:476`) and its two call sites (`:562`, `:595`), plus two comment lines (`:506`, `:573`); long pricing (`:505-515`) untouched; commission deducted once at `:459`/`:468` |
| C7 | The four T-012 tests fail on the pre-fix engine, pass at `5afffc2`, and cover the gap and adverse slippage | PASS | `VERIFIED` by execution in this inspection. Pre-fix: `4 failed, 24 deselected in 0.69s`, exit 1, assertions at `tests/unit/test_backtest.py:243`, `:268`, `:291`, `:312`. Candidate: `45 passed in 1.41s`, exit 0. Gap coverage is test 3 (`:272-293`, `exit_price == 101.13`); adverse slippage is `+0.01` in both stop tests. The recorded logs corroborate but carry no valid counters of their own |
| C8 | The two candidate branches carry a byte-identical engine patch, one canonical and the other superseded with provenance preserved | PASS | `VERIFIED` for the code, `CLAIMED` for the decision. `git diff --quiet d8cda47 5afffc2 -- <engine>` exit 0; both blobs `cb3d2b7c…`; merge base `ad2c7dde014e6a105cb23c85020491584c4ee5d2`; the two tips differ by one test. D-061 (`ایجنت/xauusd-guardian/DECISIONS_LOG.md:432-457`) names `5afffc2`/PR #33 canonical and `d8cda47`/PR #30 superseded and states nothing was closed, merged, rebased or deleted; `TASK_REGISTRY.md:28` records the same |
| C9 | No live trade, MT5 or order path, and the inspection stayed read-only on a frozen snapshot | PASS | `VERIFIED`. The engine imports only `hashlib`, `json`, `dataclasses`, `datetime`, `decimal`, `typing` and in-tree `guardian` modules (`:10-19`); 0 matches for `MetaTrader5|order_send|order_check|socket|requests|urllib|http` in the file; `test_backtest_domain_has_no_broker_or_network_surface` at `tests/unit/test_backtest.py:315`. Both frozen trees held 404 files before and after all work, with no `__pycache__` and no `.pytest_cache`, and the engine and test blobs still equal the git objects |

## 5. Confirmed defects

No defect was found in the behaviour of the patch. The items below are confirmed and recorded so that they are not lost; two of them concern the evidence package rather than the commit.

**D-1 — minor — the machine-readable run records are invalid.** Both records report `passed: 0`, `failed: 0`, and the red record's command is a descriptive string, not a runnable invocation. Evidence: the two structured run records for the candidate and the pre-fix run; `red.log` 2,569 bytes beginning `FFFF [100%]`; `green.log` 79 bytes containing one progress line. Why it is a defect: the recorded artefacts alone cannot support the pass/fail claim, which is why the green and red results had to be re-executed here. The records are still consistent with the re-execution, and the absence of a count line in `green.log` is explained by `pyproject.toml:13-16` (`addopts = "-q --strict-markers"`) plus the command's own `-q`.

**D-2 — observation — the entry bar is never tested against the stop or target.** `backtest.py:548` (`if position is not None and index > int(position["entry_index"])`), documented as deliberate at `:544-547`. A position whose fill already sits beyond its own stop is opened anyway and carried to the next bar, then closed at that bar's open. Identical on both sides and present pre-fix. The size of the resulting loss was not measured; the statement that it can exceed the nominal ATR distance is an inference, not a measurement.

**D-3 — observation — two exit-time conventions coexist.** An intrabar stop or target hit is stamped with the bar's open (`:552`), while an end-of-data exit adds five minutes to reach the bar close (`:481-483` used by `:595`). Both are inside the true exit bar, and `bars_held` is index arithmetic so it is unaffected, but a consumer computing time-in-trade from `exit_time_utc - entry_time_utc` understates it by up to one bar for intrabar exits. Present pre-fix and symmetric.

**D-4 — observation — a short trade's `stop_price` and `take_profit_price` are ASK prices while the engine's OHLC input is BID.** `:581-582` against the module docstring `:3-4` and the conversion at `:519-520`. Correct inside the engine; a report or chart that compares a recorded short `stop_price` with a raw BID high or low must add that bar's spread, and nothing in the output says so.

**D-5 — observation — a second short-exit implementation exists in the same package with a different convention.** `src/guardian/domain/backtest_stops.py:223-228` converts the level back to BID (`finish(bar, stop - spread, "STOP_INTRABAR", …)`) instead of costing the fill in ASK. `backtest.py` never imports it (0 matches for `backtest_stops`), so it is not on the audited path, but "the engine" must be named precisely in future evidence or the two can diverge silently.

**D-6 — record correction, not a commit defect — an earlier record claimed a mojibake em dash at `backtest.py:329` in both snapshot copies.** That claim does not reproduce: `git hash-object` of both snapshot engine files equals the commit blobs exactly, and a search for `â€` in the file returns 0 matches. The earlier statement is withdrawn here rather than rewritten; the snapshot is byte-identical to the commits.

## 6. Missing evidence and open risks

1. **CI status of the candidate branch is unavailable** (no access token). No claim about CI is made anywhere in this report.
2. **The recorded run artefacts are not self-supporting.** Their `0/0` counters and descriptive red command mean the two runs could not have been settled from the records alone; the results in §7 are this inspection's own executions.
3. **No fresh execution environment.** The runs in §7 used the working project's virtual environment (Python 3.11.8, pytest 9.2.0), not a clean install from the snapshot's own lock file. The two test modules import only the standard library and in-tree `guardian` modules, so the outcome is not sensitive to third-party versions beyond pytest itself, but this is an argument, not a demonstration.
4. **Downstream consumers were not traced** (report writers, CLI, risk layer). Whether an ASK-space `stop_price` (D-4) or a bar-open exit timestamp (D-3) misleads a downstream report is unknown.
5. **Whether real datasets ever carry `spread_points = 0`** — which collapses ASK to BID at `:519-520` — was not checked against data.
6. **Merge state is unknown.** The target lives only on one remote branch and is absent from the local checkout; nothing here says whether it was reviewed or merged elsewhere.
7. **Independence is not established**; four of the six conditions fail (§8, §9). This is the one condition that remains open.

## 7. Tests executed

Interpreter: `python` resolving to the working project's virtual environment, Python 3.11.8, pytest 9.2.0. Operating directory in each row is the frozen tree named; `PYTHONDONTWRITEBYTECODE=1` was set and `-p no:cacheprovider` passed, so no bytecode, cache or temporary file was written into either tree (verified afterwards: 404 files each, no `__pycache__`, no `.pytest_cache`, and the engine and test blobs unchanged).

| # | Tree | Command (exact) | Result | Exit |
|---|---|---|---|---|
| 1 | candidate frozen tree | `python -m pytest tests/unit/test_backtest.py tests/unit/test_backtest_risk_layer.py -q --collect-only -p no:cacheprovider` | `tests/unit/test_backtest.py: 28`, `tests/unit/test_backtest_risk_layer.py: 17` — 45 items, matching the 45 marks in the recorded green log | 0 |
| 2 | candidate frozen tree | `python -m pytest tests/unit/test_backtest.py tests/unit/test_backtest_risk_layer.py -q -p no:cacheprovider` (the recorded green command) | one 79-character progress line (45 marks, `[100%]`), no count line — the same shape and length as the recorded `green.log` | 0 |
| 3 | candidate frozen tree | same as row 2 plus `-o addopts=` | `45 passed in 1.41s` | 0 |
| 4 | pre-fix frozen tree | `python -m pytest tests/unit/test_backtest.py -q -p no:cacheprovider -o addopts= -k "short_stop_trigger_uses_ask_high_including_spread or short_target_does_not_trigger_on_bid_low_alone or short_stop_gap_uses_ask_open_and_adverse_slippage or opposite_signal_bars_held_uses_actual_exit_bar"` | `4 failed, 24 deselected in 0.69s` | 1 |
| 5 | pre-fix frozen tree | the four node identifiers passed explicitly, `-q -p no:cacheprovider` | `4 failed`; assertion sites `tests/unit/test_backtest.py:243`, `:268`, `:291`, `:312` — identical to the recorded red log | 1 |
| 6 | — | `python -m pytest …` with the default interpreter on PATH | `No module named pytest`; no test executed, no result recorded | 1 |

Rows 1–5 are this inspection's own runs; row 6 is recorded only to explain why the runs were made with the project's environment. The two runs the assignment refers to are rows 2–3 (green, candidate) and rows 4–5 (red, pre-fix); their recorded counterparts are the 79-byte `green.log` and the 2,569-byte `red.log`.

Why the runs were made at all: the green record contains no count and cannot be told apart from a truncated log without a comparison, and the red record's command is not runnable. Those are specific evidence gaps, not a wish to re-verify a settled result, and the assignment permits a run in exactly that case.

What the runs establish, and what they do not: they establish that the four tests fail on the pre-fix engine and pass at `5afffc2` in this environment, with the same assertion sites the recorded log shows. They do not establish CI status, they do not establish behaviour on other interpreters or dependency versions, and they do not make this a fresh-environment execution.

## 8. Verdict and remaining conditions

**Overall technical verdict: PASS.** All nine criteria pass with evidence this inspection either re-derived or read directly; no defect in the behaviour of the patch was demonstrated; and the four tests discriminate the pre-fix engine from the candidate in an execution performed here as well as in the recorded logs.

**Criterion-by-criterion:** C1 PASS, C2 PASS, C3 PASS, C4 PASS, C5 PASS, C6 PASS, C7 PASS, C8 PASS, C9 PASS (§4).

**But the inspection is not a valid independent inspection.** Of the six conditions the project protocol requires, two were met — the manifest hashes were reproduced independently, and the criterion verdicts were formed from code, git and the raw logs before any developer conclusion was read — and four were not: separate identity and context (same repository, same Windows account, same workstation as the implementer), a fresh execution environment, an enforced read-only access mechanism to the snapshot, and a demonstrated inability to modify source, tests, configuration, evidence or approvals (write access to the same tree exists, and the worktree carries 155 dirty entries). The recorded task verdict is therefore `INDEPENDENCE_NOT_ESTABLISHED`, which by the protocol's rule is not a `PASS` even where the content findings stand.

**Acceptable under T-012: yes, in the narrow sense the criterion defines.** T-012 asks for one branch kept and the other superseded with provenance preserved; that is satisfied (C8, D-061, `TASK_REGISTRY.md:28`). This is acceptance of the candidate as T-012's reference only. It is not engineering acceptance, not a gate pass, not permission to merge, and not permission to trade: gate G2 remains `IN_PROGRESS` and G9 remains `BLOCKED` (`ACCEPTANCE_GATES.md:11`, `:18`), and this report changes neither.

**Remaining conditions.**

1. **Demonstrated independence** — a separate identity and environment, enforced read-only access to the frozen snapshot, and an independently reproduced manifest. Until then G9 cannot close, and this report must not be cited as an independent inspection.
2. **An execution record that stands on its own** — per-test output or a fresh-environment run, so the green result does not depend on the reader counting marks.
3. **Test coverage** — assert `bars_held` and `exit_time_utc` on the stop path, add a LONG trigger test on BID, pin the exact target boundary (`<=`), and give the signal bar and the trigger bar different spreads in one test so a wrong spread choice is visible.
4. **Run records** — rebuild them with a real command line and valid counters; the present `passed: 0` / `failed: 0` fields are unusable.
5. **No merge and no close** while D-061 stands; no git action was taken here and every file written today (§9) remains uncommitted in the working tree.

## 9. Scope and restrictions observed

Code, tests and history were read only. The engine, the test file, both frozen trees, the project state, decision and gate records, and git history were opened for reading; git was used only for read operations (`rev-parse`, `log`, `ls-tree`, `diff --stat`, `diff --quiet`, `branch --contains`, `hash-object`, `merge-base`, `status`). No source, test, configuration, evidence, snapshot or decision file was edited, reformatted or replaced, and no earlier evidence file was overwritten — this report is a new file beside the earlier one, and item D-6 is recorded as a correction rather than an edit.

The snapshot under inspection was a frozen copy: two trees of 404 files each, verified before and after all work to hold the same 404 paths, no `__pycache__`, no `.pytest_cache`, and engine and test blobs equal to the git objects of the commits they represent.

This report and its log are the only files written, at the repository owner's instruction to keep the evidence in the repository and in the desktop project folder — which is the same directory tree here, so the log exists twice by design: `docs/agent-log/` in the repository root and the byte-identical mirror in `ایجنت/agent-log/`, each with a SHA-256 sidecar.

Two deviations are declared rather than hidden. First, the assignment calls the inspection read-only; the unit tests listed in §7 were executed inside the frozen copies, because the recorded run artefacts carry no valid counters and no count line, and the assignment itself allows a run when a specific evidence gap prevents a conclusion. Nothing in either tree changed as a result, and the execution wrote no cache. Second, the assignment forbids creating repository files while the workspace rules and the owner's instruction require a log entry and saved evidence; the conflict was resolved in favour of the owner's explicit instruction, limited to this report, its sidecar and the two log copies.

No commit, push, branch change, merge, close, retarget or pull-request action was taken. No DEMO or LIVE trade was executed, no MT5 connection was opened, no order path was touched, and no account or financial field was read. This report grants no trading authorization, and technical acceptance is not permission to trade.
