# T-012 — CANONICAL REFERENCE DECISION AND VERIFICATION

Date: 2026-12-09 · owner decision recorded `2026-12-09T17:30:57Z` / `2026-12-09T21:00:57+03:00`
(Asia/Tehran) as **D-061** in `DECISIONS_LOG.md`.
Canonical: **`5afffc2`** (PR #33) · Superseded: **`d8cda47`** (PR #30).
No git write of any kind: no commit, push, merge, rebase, branch switch, worktree add/remove.

## 1. The actual difference between the two candidates

```
git diff --stat d8cda47 5afffc2 -- ایجنت/xauusd-guardian/src/guardian/domain/backtest.py
→ (empty, exit 0)
```

The engine is **byte-identical**. Everything the two PRs claim about SL/TP behaviour is the same
code. The whole difference is in the test file:

```
git diff d8cda47 5afffc2 -- ایجنت/xauusd-guardian/tests/unit/test_backtest.py
→ 1 hunk, +26 / −0
```

## 2. The 26 lines, explained

They are **one test function** plus two blank lines:
`test_short_stop_gap_uses_ask_open_and_adverse_slippage`.

| Question | Answer |
|---|---|
| What behaviour does it cover? | The `ask_open >= stop` branch — a short stop that is **gapped through at the bar open**, not merely touched intrabar. Bar 52 opens at 101.10 against a stop of 101.02 computed from the signal bar's ASK close. |
| What does it assert? | `exit_reason == "STOP_LOSS"`; `stop_price == 101.02` (level built in ASK space); `exit_price == 101.13` = ASK open 101.12 + 1 point slippage. Exact arithmetic, not a range. |
| Is it discriminating? | **Yes — measured, not assumed.** In the RED run of 2026-12-09 this exact test failed against the engine from `d80e2a2` (exit 1), together with the other three discriminating tests. |
| Does it duplicate existing coverage? | **No.** `test_short_stop_trigger_uses_ask_high_including_spread` covers the *intrabar* trigger (`ask_high >= stop`) and fills at the stop; this one covers the *gap-at-open* path (`ask_open >= stop`) and fills at the open. Different branch, different fill rule, different price arithmetic. |
| Can its assertions pass on the defective baseline? | **No.** Measured failure on `d80e2a2`. A BID-based level and a BID-based fill cannot produce `stop_price 101.02` / `exit_price 101.13`. |

Conclusion: the extra test is substantive, not decorative. The selection is supported by the diff
itself, not merely by the owner's preference.

## 3. Canonical verification — exact commands and results

Snapshot: `git archive 5afffc2` → expanded to a disposable directory (repository tree untouched).
Interpreter: `ایجنت/xauusd-guardian/.venv/Scripts/python.exe` → **Python 3.11.8**, **pytest 9.2.0**.
Environment: `PYTHONPATH=<snapshot>/src`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`.

| Run | Command | Result |
|---|---|---|
| Backtest trio (pristine `5afffc2`) | `pytest tests/unit/test_backtest.py tests/unit/test_backtest_stops.py tests/unit/test_backtest_risk_layer.py --tb=no` | **57 passed**, 0 failed, 0 skipped, **2.25 s**, exit 0 |
| Full unit suite (pristine `5afffc2`) | `pytest tests/unit --tb=no` | **1224 passed**, 0 failed, 0 skipped, **73.01 s**, exit 0 |
| Backtest trio (+ new test) | same as row 1 | **58 passed**, 1.97 s, exit 0 |
| Full unit suite (+ new test) | same as row 2 | **1225 passed**, 67.46 s, exit 0 |

Reconciliation with the previous report: the earlier figures **58 / 1225** were measured on a
snapshot that already contained this session's added test. The canonical tree itself is **57 / 1224**.
Both numbers are correct for what they measured; this report states which is which.

## 4. Prior RED/GREEN evidence — preserved, not overwritten

`reports/T012_ENGINE_VERIFICATION_20261209.md` and `reports/patches/T012-short-tp-test.patch` were
left byte-identical. Their RED section (four failures on `d80e2a2`, `assert 0 == 3` on `bars_held`)
remains the origin of the discrimination claim above; this report cites it rather than re-running or
replacing it.

## 5. Next engineering deliverable completed in the same session

The §9 checklist still had one uncovered invariant: **intrabar ambiguity** — when a single bar
contains both the short stop and the short target, the engine must resolve conservatively to the
stop. No test covered it.

Added: `test_short_intrabar_ambiguity_resolves_to_stop_before_target`. A bar with `high=105.0`,
`low=95.0`, `spread=2` puts both the stop (≈101.02) and the target (≈99.02) inside its ASK range.

**Mutation proof** (this is what makes it a test rather than an assertion): the two `TAKE_PROFIT`
branches were moved above the two `STOP_LOSS` branches in the snapshot engine, and the test failed:

```
AssertionError: assert 'TAKE_PROFIT' == 'STOP_LOSS'
1 failed in 0.47s, exit 1
```

The engine file was restored immediately (verified by re-checking the original block). With the
restored engine the test passes and the suites return 58 / 1225.

Patch: `reports/patches/T012-intrabar-ambiguity-test.patch` —
`sha256 cd50b2daa9db404de0d0e80477cca8d02a52984d27f38e0fbab860441f23543f`, 2,684 bytes, +35 lines.
It is a review artefact; it is applied to no branch.

## 6. State after this session

| Stage | State |
|---|---|
| Canonical selection | **RESOLVED** (D-061) |
| Implemented | yes (`5afffc2`; also `c603c9e` on the local research branch) |
| Tested | **yes** — 57 / 1224 canonical, plus 2 new tests each proven discriminating |
| Independently inspected | **NOT_RUN** |
| Accepted | **no** |
| Merged | **no** — forbidden without separate approval |

## 7. Blockers

```
B-01 | no eligible independent inspector | acceptance of any candidate | all other engineering
     | owner: engage GuardianInspector or another distinct identity | resume when assigned
B-02 | broker server offset/DST + commission + swap evidence missing | T-006/T-007/T-008
     | governance and engine work | owner: dated broker documents | resume when supplied
B-03 | Pine v5 source absent | Pine conversion and parity | everything else
     | owner: place the .pine file | resume when present
B-04 | main red: 12 consecutive drift-check failures; failure text unreadable without a token
     | T-013 | everything else | owner: authenticated token | resume when available
```

## 8. One concrete next deliverable

**T-014 — reconcile `PROJECT_STATE.md` against the real branch topology** on a documentation-only
basis, using the now-decided T-012 state as its first corrected row. Acceptance: every phase row
cites a ref or a decision ID, and no row claims a state contradicted by `git ls-remote`. It needs no
broker evidence and no inspector, so it is the only remaining task that can move.

Exact resume: `git ls-remote --heads origin | wc -l` → 73 heads; cross-check each phase row against
its branch tip before editing.
