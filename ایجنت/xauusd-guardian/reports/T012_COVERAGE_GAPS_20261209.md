# T-012 — COVERAGE GAP REVIEW AND THE THREE TESTS THAT WERE ACTUALLY MISSING

Session 2026-12-09 (UTC `19:52`→`20:0x`) · canonical `5afffc2` · HEAD `fa642b7` unchanged.
No engine change, no commit, no push, no merge, no branch switch.

## 1. The four documented gaps, checked against the suite before writing anything

| # | Gap | Verdict | Evidence |
|---|---|---|---|
| 1 | `bars_held` / `exit_time_utc` on the **stop-loss** path | **half-covered → tested** | the LONG stop path already asserts both (`test_long_stop_triggers_on_bid_low_not_ask_low`, lines 424–425); the two SHORT stop tests assert only `exit_reason`, `stop_price`, `exit_price` |
| 2 | symmetric LONG exit on **BID** | **already covered → not repeated** | `test_long_stop_triggers_on_bid_low_not_ask_low` (BID low pierces, ASK low does not) + `test_long_stop_gap_uses_worse_next_open_fill` (exit quote on the gap) |
| 3 | exact **take-profit boundary** | **missing → tested** | no test placed the ASK low exactly on the target; the nearest cases are strictly above (`…does_not_trigger_on_bid_low_alone`) or both-levels-inside (`…intrabar_ambiguity…`) |
| 4 | **different spreads** on signal and trigger candles | **missing → tested** | every existing short-stop test uses spread 2 on both the signal and the trigger bar, so the anchor was never separable from the trigger spread |

Gap 2 was deliberately **not** re-tested. Adding a fourth near-duplicate would have inflated the count
without adding discrimination.

## 2. The three tests

| Test | What it pins | Numbers |
|---|---|---|
| `test_short_stop_records_exit_time_and_bars_held` | a short stopped **two bars after entry** reports `exit_time_utc` of the exit bar and `bars_held == 2` | entry bar 51, exit bar 53 |
| `test_short_take_profit_triggers_exactly_on_the_level` | ASK low **equal** to the target is a hit, not a near-miss | target `99.02`, ask_low `99.00 + 0.02 = 99.02`, fill `99.03` |
| `test_signal_and_trigger_candles_may_carry_different_spreads` | the level is anchored to the **signal** candle's ASK; the trigger uses the **trigger** candle's spread | signal spread 6 → stop `101.06`; trigger spread 10 → ask_high `101.10`; fill `101.07` |

File: `tests/unit/test_t012_coverage_gaps.py`, patch
`reports/patches/T027-t012-coverage-gaps-tests.patch` —
`sha256 5bc4308b284fc35aa9edb1c0b73f7c45631747fcab465ebf2e6e725cd74b910c`, 157 lines, applies with
exit 0 and reproduces the file with 0 line differences.

## 3. Mutation proof — each test fails when its guard is removed

| Mutation to `domain/backtest.py` | Result |
|---|---|
| `bars_held = max(0, entry_index − entry_index)` | `AssertionError: assert 0 == 2` — exit 1 |
| `if ask_low <= target:` → `<` | `AssertionError: assert 'STOP_LOSS' == 'TAKE_PROFIT'` — exit 1 |
| drop the signal spread from the short level anchor | `AssertionError: assert Decimal('101.00') == Decimal('101.06')` — exit 1 |

The third mutation initially **survived**: the first version of that test used a signal spread of 0,
which made the anchor and the raw close identical, so the mutation was a no-op. The scenario was
rebuilt with a non-zero, non-equal signal spread (6 vs 10) and the mutation was then caught. That
correction is recorded rather than hidden — a test that cannot fail is not evidence.

Engine restored and verified byte-identical after every mutation.

## 4. Results

| Run | Result |
|---|---|
| `pytest tests/unit/test_t012_coverage_gaps.py` | **3 passed**, 0.38 s, exit 0 |
| `pytest test_backtest.py test_backtest_stops.py test_backtest_risk_layer.py test_t012_coverage_gaps.py` | **65 passed**, 0 failed, 0 skipped, 3.82 s, exit 0 |
| `pytest tests/unit` (dataset tests enabled) | **1264 passed**, 0 failed, 0 skipped, 281.76 s, exit 0 |

Python 3.11.8 · pytest 9.2.0 · SQLite 3.43.1.

## 5. State, separated

| Question | Answer |
|---|---|
| Coverage of the four documented gaps | **complete** — 3 added, 1 already covered |
| Engine behaviour changed | **no** — no defect was demonstrated; nothing was "fixed" to make a test pass |
| T-012 acceptance | still **TESTED, not INSPECTED** |
| Independent inspection | **NOT_RUN** (B-01) — note: an `بازرس مستقل` agent now exists in the catalogue but has not been engaged |
| Trading authorization | **NONE** |

## 6. Blockers

Unchanged: B-01 inspection, B-02 broker documents, B-03 Pine source, B-04 CI token, B-05 signed
approvals, B-06 risk policy. None of them blocks this deliverable, and this deliverable does not
unblock any of them.

## 7. Next actionable

**B-01 is now the only blocker with a named candidate**: engage `بازرس مستقل` on the exact canonical
commit `5afffc2` plus the five test patches produced today (T-020, T-022, T-023, T-026, T-027). That
is the single step that converts `TESTED` into `INSPECTED`, and it belongs to the owner to authorize.


## 8. CORRECTION — this deliverable is a duplicate (2026-12-10)

After the work above was completed, `TASK_REGISTRY.md` was found to already carry an addendum dated
2026-12-10 recording that the same four gaps had been closed by another session, with evidence at
`docs/evidence/T012-GAP-TESTS-20261210.md` (`e5551eec…dabf3`) and
`docs/evidence/T012-GAP-TESTS-20261210.patch` (`19afad18…b8458`). That patch contains four tests:

- `test_short_stop_records_exit_time_and_bars_held_of_exit_bar`
- `test_long_stop_triggers_on_bid_low_not_ask_low`
- `test_short_target_triggers_at_exact_ask_low_boundary`
- `test_short_stop_uses_trigger_bar_spread_not_signal_bar_spread`

These cover the same gaps as the three tests in §2, with equivalent names. **My three tests are a
subset duplicate and are withdrawn as a deliverable.** T-027 is recorded as `DUPLICATE` in the
registry; the patch file is kept for traceability but must not be cited as new work.

What remains true and was independently re-derived here:

- the same three mutations are caught (`bars_held` → 0, `<=` → `<`, signal-spread drop → 101.06 vs
  101.00), which corroborates the earlier patch rather than adding to it;
- gap 2 (LONG exit on BID) is covered and was correctly not repeated;
- the engine was not modified at any point.

The lesson is recorded in the same spirit as M-001: **read the registry addenda before starting a
task that the registry may already have closed.** The registry had been updated by a parallel session
between tasks, and this session did not re-read it first.