# T-012 — ENGINE CORRECTNESS VERIFICATION (Short ASK execution + exit index)

Date: 2026-12-09 · UTC `2026-12-09T15:57:34Z` … session end (see report footer) · Asia/Tehran `19:27`+
Mode: verification of an existing candidate. **No commit, no push, no merge, no branch change, no
file under the repository was modified.** The candidate was extracted to a temporary snapshot.

## 1. Correction to the previous audit (recorded, not silently fixed)

`TECHNICAL_AUDIT_20261209.md` said the defect is live *"on the shared base"* and stopped there. That
statement is true only for the **remote** ref `d80e2a2`. It is incomplete in a way that matters:

| Ref | Commit | Contains the ASK fix |
|---|---|---|
| `origin/work/guardian-dataset-aromarkets-20261204` | `d80e2a2` | **no** (0 occurrences of `ask_high`) |
| local branch `work/guardian-dataset-aromarkets-20261204` (worktree `C:\GuardianP12\wt`) | `021aff5` | **yes** — `c603c9e fix(guardian): evaluate short stop and target triggers on the ASK series` |
| PR #33 `fix/atr-short-ask-current-base-20261204` | `5afffc2` | yes |
| PR #30 `fix/backtest-short-exit-spread-20261204` | `d8cda47` | yes (byte-identical engine) |
| `origin/main` | `c667cdb` | engine absent entirely |

`git merge-base --is-ancestor d80e2a2 021aff5` → 0 (true); `021aff5` is **7 commits ahead** of the
remote base. So the fix already exists **unpushed** on the local research branch, and PRs #30/#33
re-port it onto an older remote base. Nothing is merged to `main`. The conclusion "unmerged" stands;
the framing "unfixed everywhere" did not.

## 2. What was verified

Candidate under test: **`5afffc2` (PR #33)**, 3 files against `d80e2a2`:
`src/guardian/domain/backtest.py` (+36/−15), `tests/unit/test_backtest.py`,
`tests/unit/test_backtest_risk_layer.py`.

Method: `git archive 5afffc2` → expanded to a temporary directory → tests executed with the
project's own interpreter `ایجنت/xauusd-guardian/.venv/Scripts/python.exe`
(**Python 3.11.8, pytest 9.2.0**, matching the documented environment), `PYTHONPATH=<snapshot>/src`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`. The five worktrees and the working tree were
not touched.

### Defect A — short SL/TP evaluated on BID

The candidate converts the bar's BID OHLC to ASK (`ask = BID + spread_points × point_size`) before
evaluating short triggers, and fills at the ASK level plus slippage. Long side unchanged (sells at
BID). Gap-through is preserved on both sides (fill at bar open when it gaps past the level).

### Defect B — exit recorded at the entry index

The candidate replaces `index = int(position["entry_index"])` with the real `bar_index` in
`close_position()`, including the opposite-signal path (`index + 1`). `bars_held` and
`exit_time_utc` therefore describe the bar that actually closed the trade.

## 3. RED proof — the tests fail without the fix

Same four tests, same interpreter, engine file swapped for the `d80e2a2` version:

```
FAILED tests/unit/test_backtest.py::test_short_stop_trigger_uses_ask_high_including_spread
FAILED tests/unit/test_backtest.py::test_short_target_does_not_trigger_on_bid_low_alone
FAILED tests/unit/test_backtest.py::test_short_stop_gap_uses_ask_open_and_adverse_slippage
FAILED tests/unit/test_backtest.py::test_opposite_signal_bars_held_uses_actual_exit_bar
E   AssertionError: assert 0 == 3      # bars_held == 0 proves Defect B
exit=1
```

The engine file was restored immediately afterwards (verified: `ask_high` occurrences back to 2).

## 4. GREEN proof — with the fix

| Command | Result |
|---|---|
| `pytest tests/unit/test_backtest.py tests/unit/test_backtest_stops.py tests/unit/test_backtest_risk_layer.py --tb=no` | **58 passed**, 0 failed, 0 skipped, 1.93 s, exit 0 |
| `pytest tests/unit --tb=no` | **1225 passed**, 0 failed, 0 skipped, 67.24 s, exit 0 |

`pytest.ini` sets `addopts = -q -p no:libtmux`; an extra `-q` suppresses the summary line, which is
why the counts above are quoted from the un-suppressed run.

## 5. Test added by this session

`tests/unit/test_backtest.py::test_short_target_triggers_on_ask_low_including_spread` — the positive
counterpart that §9 asks for ("ASK triggering short take profit"), asserting `exit_reason ==
"TAKE_PROFIT"`, that the fill is not better than the target, and that `exit_time_utc` /`bars_held`
belong to the exit bar (Defect B).

**Honest limitation:** this test is **coverage, not proof**. For a short, ASK is always above BID, so
a take-profit reachable on ASK is always reachable on BID — the test cannot discriminate the fix and
it passed on the unfixed engine as well. It was kept because it pins the positive branch and the
exit attribution; it must not be cited as evidence that the fix works. The discriminating evidence
is §3.

Patch (applies onto `5afffc2`): `reports/patches/T012-short-tp-test.patch`
— `sha256 64a824e839766aec1ed8bb41ec88027096c0638c52838c03363d8e5ab21d9c0d`, 2,693 bytes, +35 lines,
one hunk.

## 6. State of this deliverable

| Stage | State | Note |
|---|---|---|
| Implemented | **yes** | by `5afffc2` / `c603c9e` |
| Tested | **yes** | 58 + 1225 green on Python 3.11.8 / pytest 9.2.0; red proof recorded |
| Independently inspected | **NOT_RUN** | no eligible inspector; this session tested its own candidate |
| Accepted | **no** | requires the inspection above |
| Merged | **no** | forbidden without owner approval |

## 7. Blockers

```
T-012a | which ref is canonical (5afffc2 vs c603c9e vs d8cda47) | PR reconciliation
       | T-005 closed as TESTED once chosen | Owner: name the surviving ref
       | Resume when the owner picks one ref
T-011  | no eligible independent inspector | acceptance of any candidate
       | all other engineering | Owner: engage GuardianInspector (or another distinct identity)
       | Resume when an inspector is assigned
```

## 8. What was not done, and why

No branch was created, nothing was committed, pushed, merged, rebased or closed; no worktree was
added or removed; no dependency installed; no MT5 call; no order path; no cryptographic claim is made
about any approval. The verification ran in a temporary snapshot that is disposable by design, so
the repository tree carries no artefact of this session other than documents and the patch file.
