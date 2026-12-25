# TECHNICAL AUDIT — 2026-12-09

Scope: Directive §4 (A–E), §5 (reference backtest), §6 (Pine). Read-only. No file under
`src/` was modified; no backtest was executed.

## 1. Historical leads — every one re-measured, none assumed

| Lead | Claimed | Measured | Verdict |
|---|---|---|---|
| branch | `fix/w1-timezone-validation` | same | `VERIFIED` |
| HEAD | `fa642b7` | `fa642b724cd3b5cc0d83e59b608dae646fde81b5` | `VERIFIED` |
| remote head | `dfa5c96` | `dfa5c96b0ade253f8ab396e8376439fd53a9234b` | `VERIFIED` |
| recovery report | exists | `reports/RECOVERY_AUDIT_20261209.md` | `VERIFIED` |
| open PRs | 30 | 30 | `VERIFIED` |
| PR #35/#36 head | `3cced9c` | both `3cced9c` | `VERIFIED` (and they are the *same commit*) |
| worktrees | 13 | 13 | `VERIFIED` |
| untracked | 77 | 80 (77 + this session's 3 artifacts) | `VERIFIED`, explained |
| modified | 11 | 11 | `VERIFIED` |
| raw rows | 3,234,040 | 3,234,040 data rows (3,234,041 lines incl. header) | `VERIFIED` |
| raw SHA-256 | `7556a810…34af` | identical | `VERIFIED` |
| DB SHA-256 | `2cb882e6…f2f6` | identical | `VERIFIED` |
| correction commit | `4593875` | `45938756…`, *"rebuild the dataset with source timestamps preserved as UTC"*, 2026-12-04 | `VERIFIED` |

## 2. §4A — Data and time

Artifacts: `data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv` (196,632,168 B) and
`data/research/xauusd_research_utc_corrected.sqlite3` (1,252,122,624 B), both in the
`C:\GuardianP12\wt` worktree. The uncorrected twin `xauusd_research.sqlite3` has a **different**
hash (`6c4937d8…8651`) despite identical byte length — the correction is a real content change,
not a copy.

| Check | Result |
|---|---|
| M1 bars | 3,234,040 — exactly the raw row count |
| M5 bars | 647,746 |
| total `bars` rows | 3,881,786 = M1 + M5 (internally consistent) |
| duplicate `(symbol, timeframe, time_utc)` | **0** |
| weekend bars | **0** (weekday histogram is Mon–Fri only: 640,830 / 654,362 / 651,428 / 651,822 / 635,598) |
| ordering | enforced by the importer; 0 out-of-order rows reported by the sidecar quality block |
| OHLC / tick-grid / negative spread | sidecar: 0 / 0 / 0 (`quality.structural = PASS`) |
| M1 span | `2017-10-02T00:00` … `2026-12-04T12:38` (as stored) |
| gaps | not filled: 1,216 × 1–4 m, 123 × 5–59 m, 1,974 × 1–4 h, 26 × 4–24 h, 486 × >24 h (weekends) |
| spread regime | p50 = **9** points, p95 = 23, p99 = 54, max 1,014; 179,150 zero-spread bars |
| real volume | `0` on every bar → unusable; only tick volume carries activity |

### The timezone finding (blocking)

The file is named `…_utc_corrected.sqlite3`, and the importer's `feed_runs.reason` reads
*"source DATE/TIME preserved as UTC without broker offset"*. That phrasing is exact: the raw server
stamps are **relabelled** as UTC, not converted. The project's own dataset metadata refuses to
certify that label:

- `timezone.state = UNVERIFIED`
- *"the US-anchored-session / EU-server-clock model reaches only 79.5 % agreement on this dataset
  and is REJECTED"*
- *"the export carries no offset; only the shape of its clock is observable"*
- **consequence recorded by the project itself: "bar timestamps must not be converted to UTC on
  this evidence; timezone-dependent backtests stay prohibited"**

Corroborating arithmetic: the uncorrected build's sidecar records `last_utc = 2026-12-04T10:38`
for the last bar, the corrected build stores the same bar at `12:38` — a 2 h displacement. The
single live probe (`2026-12-04T09:11Z` → server UTC+2) is one observation in December, which does
not match EU winter time (UTC+1) and cannot be generalised to a 2017–2026 series.

**Conclusion:** the artifact is internally consistent and reproducible, but its **name overstates
the evidence**. Any claim of the form "the corrected UTC dataset" is unsupported. This is a
documentation-level defect with a direct effect on every future performance number.

## 3. §4B — Backtest engine, and the short-side defect

`src/guardian/domain/backtest.py` (619 lines) exists on the research branches and on the
December fix branches. It does **not** exist on `main`.

### Confirmed defect

On the shared base `work/guardian-dataset-aromarkets-20261204` @ `d80e2a2` the short side evaluates
its stop and target against the bar's **BID** OHLC (`ask_high` occurrences: **0**). A short is
closed by buying, so its trigger levels live on the ASK series. The consequence the fix branch
itself documents is exact: *"comparing BID prices against an ASK-side stop would trigger a short
stop late and then fill it without ever paying the spread."* That is a systematic, one-sided
optimism on every short trade in every backtest produced so far.

Both `fix/atr-short-ask-current-base-20261204` (`5afffc2`, PR #33) and
`fix/backtest-short-exit-spread-20261204` (`d8cda47`, PR #30) fix it with **byte-identical engine
code**; they differ only by 26 test lines in favour of #33.

### Second defect found in the same patch

`close_position()` recorded the exit with `index = int(position["entry_index"])` — i.e. the exit
was stamped with the **entry** bar index, while `exit_time` was computed from the exit bar. Every
trade record therefore carries an inconsistent (entry index, exit time) pair, and `bars_held` is
derived from the same wrong index. The fix replaces it with `bar_index`. This is a data-integrity
bug independent of bid/ask, and it silently poisons any duration, exposure or time-in-market metric.

### What is already correct

| Control | Evidence |
|---|---|
| no look-ahead | signal evaluated on bar `index`, entry executed on `bars[index + 1]` |
| fills use BID OHLC + spread + slippage | buys `BID + spread + slippage`, sells `BID − slippage` |
| gap-through on stop | fills at bar open when it gaps past the level (`ask_open >= stop`, `opening <= stop`) |
| intrabar ordering | stop evaluated before target on both sides — conservative |
| costs modelled | per-bar spread, `slippage_points`, `commission_per_round_trip` |
| **swap / overnight financing** | **absent — `BacktestSpec` has no swap field** |
| determinism | `Decimal` arithmetic throughout; `float` refused |

### §4C — Risk and safety

`domain/risk/sizing.py`: `Decimal`-only, `float`/`int` refused, equity supplied by the caller and
validated `> 0`, size validated against `lot_step` / `min_lot` / `max_lot`, every failure raises
`RiskError`. **No hardcoded capital exists.** `montecarlo.py` takes `initial_equity` as a validated
spec field.

Not verified here: daily/weekly loss limits, open-risk aggregation, stale-data guards and the
signal→risk→execution permission split. They live on the Phase 10–12 branches and were not
executed. `equity-only ≠ order permission` holds in this codebase by construction: there is no
order path in `domain/` and `MetaTrader5` is confined to `adapters/`.

### §4D — ML

PR #5 (`feat/ml-v2-…`, 13 files) exists and is explicitly labelled *"honest NOT-TRADABLE evidence"*.
It cannot be evaluated before the validation foundation, and the foundation cannot be trusted before
T-006. Status `NOT_RUN`.

### §4E — Security and approvals

Approval records are structurally non-conforming (see `RECOVERY_AUDIT_20261209.md` §F.6). The
CI trust anchors (OIDC, pinned-inspector worktrees under `C:\GuardianP6`, `C:\GuardianF4`) exist
but were not exercised in this audit, so no attestation claim is made.

## 4. §5 — Reference backtest

**Not produced, deliberately.** A backtest whose time axis the repository itself marks
`UNVERIFIED` would generate a precise-looking number with no valid interpretation — the exact
class of artifact this project's charter forbids. The blocking chain is:

`timezone UNVERIFIED` → `bar timestamps not certifiable` → `session/DST-dependent PnL not certifiable`
→ `spread & swap cost attribution not certifiable` → **reference backtest BLOCKED**.

Missing inputs, itemised: (a) dated broker evidence for server offset **and** its DST rule;
(b) commission schedule with effective dates, per-lot/per-side; (c) swap/financing rates;
(d) slippage evidence beyond a configured constant.

One further trap for whoever runs it later: the corrected dataset's median spread is **9** points
while the older CSV is **30**. Cost models are not transferable between them (the dataset metadata
records this as an OPEN conflict).

## 5. §6 — Pine integration

The source is **absent**. Verified by exhaustive search of the workspace root (including all 13
worktrees' reachable trees through git refs):

- `*.pine` / `*.pinescript` files: **0**
- `rg -i "DIY Custom Strategy Builder"`: **0 hits**
- `rg -i "Range Filter|Rational Quadratic"`: **0 hits**

Missing artifact: **`DIY Custom Strategy Builder [ZP]` (Pine v5 source)** — not present under any
name in this workspace. No file was created, no signal engine was scaffolded, and no translation was
attempted, because inventing the indicator's formula would fabricate the very thing §6 forbids.
Unblocking requires the owner to place the `.pine` file in the workspace (suggested path:
`ایجنت/xauusd-guardian/pine/`), or to name its exact location if it lives on another machine.

## 6. Verdicts (Directive §10)

| Dimension | Verdict | Basis |
|---|---|---|
| ENGINEERING_STATUS | **INCOMPLETE** | P0 short-side fix exists on two branches but is unmerged and uninspected; exit-index bug open on base |
| DATA_STATUS | **PROVISIONAL** | integrity verified end-to-end; timezone `UNVERIFIED` by the project's own metadata; licence `NOT_ESTABLISHED` |
| BACKTEST_STATUS | **BLOCKED** | no certifiable time axis, no swap model, no commission evidence |
| STRATEGY_STATUS | **NOT_VALIDATED** | no valid reference run exists to validate |
| INDEPENDENT_INSPECTION | **NOT_RUN** | no eligible inspector engaged for any candidate |
| TRADING_AUTHORIZATION | **NONE** | not requested, not granted, and out of scope |
