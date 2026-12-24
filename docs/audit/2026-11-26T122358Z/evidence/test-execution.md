# Offline test execution — 2026-11-26T122358Z

Scope: execute the two offline test suites (Guardian, root research system) without mutating
the frozen tree, and re-verify snapshot S1.

Raw output for every command below is in `test-execution.log` (same directory).
JUnit XML (machine-readable counts): `junit-guardian.xml`, `junit-root-py311.xml`.

## Verdict summary

| # | Stream | Interpreter actually used | Exit | Collected | Passed | Failed | Errors | Skipped | Count source |
|---|---|---|---|---|---|---|---|---|---|
| A | Guardian | `ایجنت\xauusd-guardian\.venv\Scripts\python.exe` (CPython 3.11.8) | **0** | 361 | 361 | 0 | 0 | 0 | `junit-guardian.xml` |
| B | Root, as specified | `python` → AutoClaw vendor CPython **3.13.15** | **1** | — | — | — | — | — | **runner absent**: `ModuleNotFoundError: No module named 'pytest'` |
| B′ | Root, substitute | `C:\Python311\python.exe` (CPython 3.11.8) | **1** | 120 | 118 | 2 | 0 | 0 | `junit-root-py311.xml` |

Integrity: pre-run manifest = S1 `dfa2ddd7…b0258f` (5112 entries, exact match). The manifest no
longer reproduces S1: entries grew 5112 → 5129 by 16:23:49, entirely through git-ignored agent-platform
scratch under `.zwork/` (artifact mirrors, run notes, one pytest-docs cache). `removed=0`, `modified=0`,
and re-hashing the 5112 S1 paths from the last manifest reproduces `dfa2ddd7…b0258f` exactly —
**no project file changed** (§4). Not repaired, per instruction.

---

## 0. Constraints actually honoured

Every command was read-only with respect to the repository. Environment for every run:

- `$env:PYTHONDONTWRITEBYTECODE='1'`
- `-p no:cacheprovider` passed to pytest (no `.pytest_cache` writes)

Not run, deliberately: `compileall`/`py_compile` (would write `.pyc`), coverage / `scripts/quality.py`
(writes a data file), `graphify update`, any `git checkout/switch/stash/reset/clean/add/commit/push`,
any package install, any MCP enablement, anything under `legacy/source/`, any MetaTrader5 attach.

Deviations, declared:

1. Two JUnit XML files were written into this evidence directory, as the task explicitly required
   (`--junitxml=<path inside docs/audit/…/evidence/>`). They are inside the directory excluded from
   the manifest digest — but see §4: the host mirrors every written file into `.zwork/artifacts/`,
   which is *outside* that prefix, so writing evidence still adds paths to the tree.
2. No `docs/agent-log/` + `ایجنت/agent-log/` entry was written. Project rule 9 requires one, but this
   task's hard constraint was "write ONLY these two files" and "do not touch anything else in the
   repo". The narrower instruction was followed; this report is the audit record. Owner decision.

## 1. Interpreter inventory (measured, not assumed)

| Item | Measured value |
|---|---|
| Shell | Windows PowerShell 5.1.19041.6456 |
| Repo root | `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` |
| `git rev-parse HEAD` | `a12185544473a57e565a0efde513f7be1d92d3f9` |
| `git status --porcelain` | 46 entries (unchanged before and after all runs) |
| `python` on PATH | `C:\Users\icFixer.ir\AppData\Local\Programs\AutoClaw2\resources\vendor\python\python.exe` |
| `python` version | `3.13.15 (tags/v3.13.15:4061bc4, Aug 5 2026) [MSC v.1944 64 bit (AMD64)]` |
| pip on that interpreter | 25.3 (present) |
| pytest on that interpreter | **ABSENT** — `ModuleNotFoundError: No module named 'pytest'` |
| `py -0` | `-V:3.11 *  Python 3.11 (64-bit)` — 3.11 only, no 3.13 registered with the launcher |
| `C:\Python311\python.exe` | **EXISTS**, `3.11.8 (tags/v3.11.8:db85d51, Feb 6 2024) [MSC v.1937 64 bit]` |
| pytest on `C:\Python311` | 9.2.0 (`C:\Python311\Lib\site-packages\pytest\__init__.py`) |
| Guardian venv | `ایجنت\xauusd-guardian\.venv\Scripts\python.exe`, CPython 3.11.8 |
| Guardian venv packages | MetaTrader5 5.0.6231, numpy 2.4.6, pytest 9.2.0 — all in `.venv\Lib\site-packages`; pandas/sklearn absent |

Answer to the HANDOFF question: **`C:\Python311\python.exe` does exist** (3.11.8) and is the base of
the Guardian venv (`pyvenv.cfg: home = C:\Python311`, `version = 3.11.8`). The Guardian suite was run
with the venv interpreter, not with `C:\Python311\python.exe` directly.

Observation (no action taken): `pyvenv.cfg` records `include-system-site-packages = false`, and
MetaTrader5/numpy/pytest resolve to `.venv\Lib\site-packages`, i.e. they are installed **in** the venv.
`DECISIONS_LOG.md` (D-008) describes the venv as created with `--system-site-packages` and inheriting
those two distributions from the base interpreter. The current on-disk configuration does not match
that description. This is a documentation/config inconsistency, not a test result.
Also from the same file: the `command =` line carries mojibake for the Persian path segments
(`Ù¾Ø±ÙˆÚ˜Ù‡ Ø§ÛŒØ¬Ù†Øª`), while `home = C:\Python311` is ASCII and correct — the venv works.
`scripts/check_encoding.py` scans only `*.md`, so it cannot flag this file either way.

---

## 2. Stream A — Guardian (`cwd = ایجنت\xauusd-guardian`)

### A.1 Full suite

Exact command:

```
.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q --junitxml=docs\audit\2026-11-26T122358Z\evidence\junit-guardian.xml
```

Exit code: **0**. Full stdout (it is shorter than the requested 40-line tail — 6 lines, reproduced
complete, nothing truncated):

```
........................................................................ [ 19%]
........................................................................ [ 39%]
........................................................................ [ 59%]
........................................................................ [ 79%]
........................................................................ [ 99%]
.                                                                        [100%]
```

Counts read from `junit-guardian.xml` via `xml.etree` (not from the tail text):

| metric | value |
|---|---|
| testsuite elements | 1 (`name="pytest"`) |
| `tests` | **361** |
| `failures` | **0** |
| `errors` | **0** |
| `skipped` | **0** |
| passed (tests − failures − errors − skipped) | **361** |
| `testcase` elements | 361 (cross-check, equals `tests`) |
| wall time (`time` attr) | 38.68 s |

The progress dots agree: 5 × 72 + 1 = 361.

Note on collection scope (pre-existing at HEAD, not introduced by this run): `tests/conftest.py`
declares `collect_ignore = ["unit/test_stageB_leakage.py", "unit/test_research_features.py"]`, with a
comment tying it to D-019 and to those modules importing pandas/sklearn. Both files were left
byte-identical; they are simply not collected. Measured: those two modules contain 6 `def test_`
functions between them, and `pandas`/`sklearn` are genuinely absent from the venv
(`importlib.util.find_spec` → False), so importing them would abort collection. Consequence for the
owner: 361 is the whole runnable suite, but 6 test functions exist in-tree and were not executed.

### A.2 Failures

None. `failures=0`, `errors=0`, `skipped=0`.

### A.3 In-memory syntax sweep (`ast.parse`, no bytecode written)

Script: walk `src/`, `scripts/`, `tests/`, `migrations/`; `ast.parse` each `*.py`. Run twice because
the first pass produced one hit that needed attribution.

| Pass | Input mode | Files found | Parsed OK | Syntax errors |
|---|---|---|---|---|
| 1 | `read_text(encoding="utf-8")` | 67 | 66 | 1: `tests/unit/test_ema_cross.py:1 :: invalid non-printable character U+FEFF (offset 1)` |
| 2 | `read_bytes()` (CPython tokenizer semantics) | 67 | **67** | **0** |

Attribution: pass 1's single hit is a **UTF-8 BOM**, not a syntax error. `tests/unit/test_ema_cross.py`
is the only file of the 67 that starts with `EF BB BF`. CPython's tokenizer strips a UTF-8 BOM at file
start, so the module imports and runs normally — it is part of the 361 passing tests. Reading the file
as text with plain `utf-8` leaves a phantom `U+FEFF` character, which is what `ast.parse` rejected.

**Verdict: 67/67 files parse; zero real syntax errors.** One BOM at `tests/unit/test_ema_cross.py:1`
(harmless to CPython; only a style/encoding nit).

### A.4 Import-boundary probe (static, read-only)

Rule (AGENTS.md §2): `MetaTrader5` may be imported only inside `src/guardian/adapters/`;
`order_send` / `order_check` / trade-request construction forbidden everywhere.

**`MetaTrader5` references in executable code (`src/`, `scripts/`)**

| file:line | text | classification |
|---|---|---|
| `src/guardian/adapters/mt5_market.py:77` | `self._mt5 = importlib.import_module("MetaTrader5")` | **allowed** — inside `adapters/` |
| `src/guardian/adapters/mt5_readonly.py:34` | `return str(importlib.import_module("MetaTrader5").__version__)` | **allowed** — inside `adapters/` |
| `src/guardian/adapters/mt5_readonly.py:59` | `mt5 = importlib.import_module("MetaTrader5")` | **allowed** — inside `adapters/` |
| `src/guardian/adapters/mt5_readonly.py:3,29,32` | module docstring / docstrings naming the package | innocuous — prose |
| `scripts/build_wheelhouse.py:27` | `"MetaTrader5==5.0.6231",` | **innocuous** — requirement-pin string, not an import |
| `scripts/preflight.py:81,83` | `record("metatrader5", "PASS", package_version())` / `record("metatrader5", "FAIL", ...)` | **innocuous** — log-key strings; the version itself comes from the adapter's `package_version()` |

Direct statements `import MetaTrader5` / `from MetaTrader5 import …` under `src/` and `scripts/`:
**0 hits**. Every other `MetaTrader5` occurrence in the tree is Markdown prose, a JSON fixture
provenance string (`tests/fixtures/gold_candidates_20261104.json:2`), or an AST guard inside tests.

**`order_send` / `order_check` / `trade_request`**

| scope | hits | classification |
|---|---|---|
| `trade_request`, `TRADE_ACTION`, `MqlTradeRequest`, `ORDER_TYPE_` — whole guardian tree | **0** | none |
| `src/guardian/adapters/mt5_market.py:7` | docstring: "Never imports or calls `order_send`/`order_check`." | innocuous — prose |
| `tests/security/test_boundaries.py:14` | `FORBIDDEN_CALLS = {"order_send", "order_check", "order_calc_margin", "order_calc_profit"}` | innocuous — the guard itself |
| `tests/unit/test_montecarlo.py:216`, `tests/unit/test_risk_sizing.py:147-148`, `tests/unit/test_signal_service.py:304` | forbidden-name sets in AST/source guard tests | innocuous — the guards |
| everything else | `AGENTS.md`, `HANDOFF/`, `DECISIONS_LOG.md`, `PHASE2_PLAN.md`, `reports/*.md` | documentation |

**No executable order/check/trade-request call exists in `src/` or `scripts/`.**

**`balance|equity|margin_|profit` reads in `src/` — every hit classified**

| class | file:line (examples) | classification |
|---|---|---|
| Docstrings stating that balance/equity/margin are never read | `adapters/mt5_readonly.py:5-6`, `:136`; `domain/risk/__init__.py:5`; `domain/risk/sizing.py:3,14-15,74,77`; `domain/risk/montecarlo.py:4,11` | innocuous — prose |
| Symbol metadata `currency_profit` (a symbol attribute, not an account field) | `contracts/schemas.py:93,117`; `adapters/mt5_readonly.py:122`; `domain/symbols.py:77,107,161-164,189`; `config/settings.py:33,84,210`; `application/symbol_service.py:158` | innocuous — symbol/account-**currency** metadata |
| Signal contract field `take_profit` | `contracts/schemas.py:159` | innocuous — strategy signal field |
| Monte-Carlo synthetic equity (pure arithmetic over a caller-supplied `initial_equity`) | `domain/risk/montecarlo.py:66,79,84-85,111-113,130-132,177,190-191,196-199,201,204,209,233-235,297` | innocuous — simulation, no terminal access |
| `position_size(equity: Decimal, …)` — caller-supplied number | `domain/risk/sizing.py:71-90` | innocuous — docstring: "this module never reads an account" |
| Redaction denylist for logs | `observability/logging_setup.py:25` — `{"balance","equity","margin","margin_free","margin_level","profit","credit"}` | innocuous — it is the guard |

**Account surface actually present:** exactly one `account_info()` call,
`src/guardian/adapters/mt5_readonly.py:138`, and its return dict contains only
`trade_mode, server, company, currency, leverage` (`:142-148`) — no balance, equity, margin or profit.
`account_info` occurs nowhere else in `src/`/`scripts/`.

**Runtime aspect:** no test calls `initialize(` / `.attach(` (0 hits across `tests/`); the adapter
tests inject a fake (`tests/unit/test_market_adapter.py:18` `class FakeMt5`, assigned at `:53,64,…,285`).
So nothing in the suite attempted a terminal attach. This is inspection-level evidence: I did not and
could not observe Win32 calls; see §5.

**Verdict on A.4: no real violation.** All three rule classes hold at source level.

---

## 3. Stream B — root research system (`cwd = repo root`)

### B.1 As specified: `python` (3.13.15)

```
python -m pytest -p no:cacheprovider -q --junitxml=docs\audit\2026-11-26T122358Z\evidence\junit-root.xml
```

Exit code: **1**. Verbatim (PowerShell-wrapped stderr):

```
python : C:\Users\icFixer.ir\AppData\Local\Programs\AutoClaw2\resources\vendor\python\python.exe: No module named
pytest
At line:1 char:305
+ ... er -q ==="; python -m pytest -p no:cacheprovider -q --junitxml="$ev\j ...
+                 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : NotSpecified: (C:\Users\icFixe...le named pytest:String), RemoteException
    + FullyQualifiedErrorId : NativeCommandError
```

Cleaner reproduction of the same cause:

```
PS> python -c "import pytest"
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pytest
ModuleNotFoundError: No module named 'pytest'
exit 1
```

Precise statement, as requested: **for CPython 3.13.15 (AutoClaw vendor build), the module `pytest`
is not installed**; `python -m pytest` fails at import with `ModuleNotFoundError`. `pip` 25.3 *is*
present on that interpreter, so this is a missing package, not a broken interpreter. No JUnit XML was
produced (`junit-root.xml` does not exist). This is **not** a code failure and **not** a pass: the
suite was never executed on 3.13.

Also: `py -3.13` → `No suitable Python runtime found` (the launcher knows only 3.11), so 3.13 is not
reachable through the launcher either.

### B.2 Substitute run (labelled): `C:\Python311\python.exe` (3.11.8, pytest 9.2.0)

```
C:\Python311\python.exe -m pytest -p no:cacheprovider -q --junitxml=docs\audit\2026-11-26T122358Z\evidence\junit-root-py311.xml
```

Exit code: **1**. Tail (full output in the log):

```
FF...................................................................... [ 60%]
................................................                         [100%]
...
FAILED tests/test_a4_pipeline.py::A4PipelineTests::test_at_a4_03_ten_recorded
FAILED tests/test_a4_pipeline.py::A4PipelineTests::test_at_a4_04_verdict_never_none
```

Counts from `junit-root-py311.xml`:

| metric | value |
|---|---|
| `tests` | **120** |
| `failures` | **2** |
| `errors` | **0** |
| `skipped` | **0** |
| passed | **118** |
| `testcase` elements | 120 |

Both failures, with the assertion verbatim:

```
tests\test_a4_pipeline.py:15  (test_at_a4_03_ten_recorded)
tests\test_a4_pipeline.py:22  (test_at_a4_04_verdict_never_none)
    candles = list(islice(iter_candles(DATA), 20000))
  ...
  path = WindowsPath('data/sample_300k.tsv'), tz_policy = 'eu-dst', allow_ambiguous = False
  src\xauusd_research\schema.py:109: SchemaError
E   xauusd_research.schema.SchemaError: input file not found: data\sample_300k.tsv
```

Classification: **missing-data / environment issue, not a code defect.**

- `data/` on this machine contains only `.gitkeep` (`Test-Path data\sample_300k.tsv` → `False`).
  Market data is gitignored by design (rule 4), so the file is expected to be absent on a fresh clone.
- Only these two tests read a real dataset path; the other 118 pass, including the fixture-driven
  engine, schema, timezone, cost, strategy, stream and UI suites — so the code paths they cover are
  not implicated.
- Not fixed, not skipped, not deselected, per instruction.

### B.3 `scripts/check_encoding.py`

Provenance check first (it must be read-only to be run): the script only walks `ROOT.rglob("*.md")`,
calls `read_text(encoding="utf-8", errors="replace")`, and `print`s. No `open(..., "w")`,
`write_text`, `mkdir`, `unlink` or `rename` anywhere in it. Skip set: `.git, artifacts, data, legacy,
__pycache__, .venv`. **It is read-only → executed.**

```
python scripts\check_encoding.py
files with mojibake: 0
exit 0
```

### B.4 Collection count and reconciliation of the "34" and "86" claims

```
C:\Python311\python.exe -m pytest --collect-only -q -p no:cacheprovider
tests/test_a4_pipeline.py: 2          tests/test_timezones.py: 11
tests/test_backtest.py: 5             tests/test_trend_filter.py: 3
tests/test_cli.py: 6                  tests/test_tsv.py: 4
tests/test_costs.py: 15               tests/test_tv_indicators.py: 9
tests/test_institutional.py: 3        tests/test_ui.py: 5
tests/test_ml_feedback.py: 5          tests/test_ui_runs.py: 10
tests/test_ml_integration.py: 4       tests/test_validation.py: 8
tests/test_schema.py: 10              tests/test_splits.py: 6
tests/test_strategies.py: 5           tests/test_stream.py: 4
tests/test_strategy_generator.py: 5
exit 0
```

Sum of per-file counts = **120**; independent cross-check `git grep -h -E "def test_" HEAD -- tests`
= **120**; JUnit `testcase` elements = **120**. Collected count: **120**.
(The 3.13 interpreter cannot collect at all: `python -m pytest --collect-only -q -p no:cacheprovider`
→ exit 1, `No module named pytest`.)

Reconciliation against the documented claims:

| Source | Claim | Measured at HEAD | Where the claim was true | Gap |
|---|---|---|---|---|
| `vault/STATUS.md` ("34 unittest tests", "Tests: 34 passed, 0 skipped") | 34 | **120** | commit `dac1991` (2026-10-25, "feat(mvp1): implement validation, MA strategies, backtest and end-to-end pipeline") — `git grep` count = 34 | 13 commits of test growth; STATUS.md not updated since |
| `docs/AI_HANDOFF.md` ("۸۶ آزمون", "tests/ | ۸۶ آزمون + fixture") | 86 | **120** | commit `81cdae6` (2026-10-25, "feat(ui): run form with in-memory queue and traversal protection") — count = 86 | 5 commits, incl. `8a9cdd8` (95), `5481b07` (109), `217facf` (117), `1dad958` (120) |

Additional check that neither number is merely a date artefact: at commit `67605491`
("2026-10-25", the date `vault/STATUS.md` carries) the count was **92** — so both documents were
already stale on the date they were written.

Per-commit measured counts (test function definitions under `tests/`, `git grep`):
`7b54cdf 0 → dac1991 34 → 8daf0ac 49 → 71f6155 53 → 3959b89 65 → ce47498 68 → ec63d2b 71 →
475ed53 76 → 81cdae6 86 → 11745bd 92 → 8a9cdd8 95 → 5481b07 109 → 217facf 117 → 1dad958 120`.

**Conclusion: both the "34" and the "86" claims are stale; the measured value at HEAD is 120 tests,
of which 118 pass and 2 fail for a missing data file.**

---

## 4. Integrity proof (mandatory)

Instrument: `docs/audit/2026-11-26T122358Z/evidence/manifest.py`, run as

```
python docs\audit\2026-11-26T122358Z\evidence\manifest.py --root . --exclude docs/audit/2026-11-26T122358Z
```

**Pre-run (before any test command):**

```
entries=5112
bytes_file_capacity=117269602
manifest_sha256=dfa2ddd7cb7cdd43f0f0767438bfb4c48418e915fe039fac7027759badb0258f
unreadable=0
symlinks=0
exit 0
```

→ **exactly S1**.

**Post-run — three manifest runs, in time order** (the tree changed while the audit ran):

| run | when | entries | `manifest_sha256` |
|---|---|---|---|
| 1 (T0) | before any test command | **5112** | `dfa2ddd7cb7cdd43f0f0767438bfb4c48418e915fe039fac7027759badb0258f` → **equals S1** |
| 2 (T1) | after all test / collection / static-analysis commands | **5113** | `47929a26580fa093fb22a4a7e2a30d0f288b48c3ce58cabfa676aacde4671a87` |
| 3 (T2, 16:19:09) | after this report and its log were written | **5124** | `a3af89f2e006dd7878a344a22017cc859ad6671d5f658cebba303ebdf2e85b2f` |
| 4 (T3, 16:23:49) | after further revisions of this report | **5129** | `07fe48d8e927c7cc07777a560690b31b49dd472058a2255c0c50d75cf36743df` |

The count is a moving target — every save of this report spawns another `.zwork/artifacts/` copy, and a
sibling stream keeps delivering into the same directory. The invariant that matters is below.

**Run 4 diffed line-by-line against `S1_manifest.txt` (5112 lines):**

| class | count |
|---|---|
| added | **17** — every one under `.zwork/` |
| removed | **0** |
| modified | **0** |

The added paths at T2 (12 of the 17; `.zwork` is git-ignored — `.zwork/.gitignore` contains `*`):

| path | bytes | created |
|---|---|---|
| `.zwork/runs/edf1057c/fetch_content-call_00_Mtx3xpH3.md` | 278 760 | 16:08:15 |
| `.zwork/runs/edf1057c/3-研究员.md` | 1 809 | 16:14:54 |
| `.zwork/runs/edf1057c/1-研究员.md` | 1 837 | 16:16:49 |
| `.zwork/artifacts/a9e9c007-…/guardian-architecture.md` | 35 571 | 16:12:47 |
| `.zwork/artifacts/c7736d51-…/guardian-architecture.md` | 35 571 | 16:15:19 |
| `.zwork/artifacts/281472d3-…/guardian-architecture.md` | 35 571 | 16:15:38 |
| `.zwork/artifacts/02cd5bce-…/guardian-architecture.md` | 35 572 | 16:15:52 |
| `.zwork/artifacts/ace0689c-…/guardian-architecture.md` | 35 572 | 16:16:31 |
| `.zwork/artifacts/1b562800-…/guardian-architecture.md` | 35 674 | 16:17:32 |
| `.zwork/artifacts/89475cbc-…/guardian-architecture.md` | 35 739 | 16:18:53 |
| `.zwork/artifacts/34721837-…/test-execution.md` | 23 489 | 16:17:26 |
| `.zwork/artifacts/97167313-…/test-execution.md` | 23 787 | 16:17:34 |

The five further paths present at T3: `.zwork/runs/edf1057c/0-研究员.md`, three more
`test-execution.md` mirrors (`db56ca02…`, `dcc52af5…`, `f12d342c…`) and `7fb90f5b…/guardian-architecture.md`
(16:20:22, 35 739 B). The set keeps growing while this is being written; no path outside `.zwork/`
ever appears in any diff.

Restricted re-hash, run 4 — keep only paths present in `S1_manifest.txt`, re-serialise canonically, hash:

```
s1_entries= 5112 current_entries= 5129
added= 17  removed= 0  modified= 0
rehash_of_s1_entries_only=dfa2ddd7cb7cdd43f0f0767438bfb4c48418e915fe039fac7027759badb0258f
matches_S1=True
```

→ **all 5112 S1 entries are byte-identical.** Same result at T1, T2 and T3. No project file was added,
removed or modified at any point; every delta is agent-platform scratch space outside version control.

**What the added paths are — and why writing evidence still added two of them.**

- `.zwork/artifacts/<uuid>/test-execution.md` — the platform's artifact mirror of **this report**.
  At 16:17:34 the mirror `97167313…/test-execution.md` was byte-identical to this file's version at that
  moment (both 23 787 B, SHA-256 `d03ea6359b033dacc7e02338290ce5ccd8e4899c5b86ba3e88a4ca73cb3195e1`);
  `34721837…` is an earlier snapshot (23 489 B, `f75c494e…`). Later revisions of this report make those
  copies stale, and the host writes a fresh copy on each save — the mechanism finding is that writing a
  file *inside* the excluded `docs/audit/…/` prefix does **not** keep the tree clean: the host mirrors
  every written file into `.zwork/artifacts/`, which is outside that prefix.
- `.zwork/artifacts/<uuid>/guardian-architecture.md` — nine near-identical copies (35 571–35 739 B) of a
  **different stream's** deliverable, written 16:12:47–16:20:22 while this task ran. Its first line is
  `# Guardian — line-level architecture audit (local checkout a121855)`. Nothing in this task produced it.
- `.zwork/runs/edf1057c/…` — platform run scratch: a cached `fetch_content` of the pytest documentation
  (16:08:15) and two task notes named `研究员` (16:14:54, 16:16:49). No command in §0 creates files there,
  and this task made no `fetch_content` call at all.

So the working tree was being written to throughout the audit window by the agent platform (artifact
mirroring) and by at least one concurrent stream.

**Consequence.** A byte-identical *directory* is not achievable from inside this task: the platform's own
artifact store writes into the repository whenever any agent writes a file, and a sibling stream is
actively delivering into `.zwork/artifacts/`. What is proven instead, and is the stronger statement:
(a) this task's intentional writes are the two evidence files plus the two JUnit XMLs, all inside the
excluded prefix; (b) the entire pre-existing 5112-file surface is byte-identical at every checkpoint;
(c) `git status --porcelain` stayed at 46 entries throughout, because `.zwork/.gitignore` contains `*` —
git alone would never have surfaced any of this, only the file-level manifest did.

**Not repaired.** As instructed, the difference is reported, not repaired. Deleting these paths would be
destructive, needs the owner's authorization, and would race a live writer.

---

## 5. What was NOT verified

| Item | Why | Who should close it |
|---|---|---|
| Root suite on CPython 3.13 | `pytest` is not installed for the AutoClaw vendor 3.13.15 interpreter; installing packages was forbidden. The 120-test result comes from 3.11.8 instead, which is **not** the interpreter the root project is specified against. | Owner: install pytest into a 3.13 environment (or record 3.11 as the sanctioned root interpreter) and re-run. |
| The 2 failing root tests | They need `data/sample_300k.tsv`, which is gitignored and absent. Non-destructive re-run requires the dataset. | Data owner: restore `data/sample_300k.tsv`, then `C:\Python311\python.exe -m pytest tests/test_a4_pipeline.py -q`. |
| 6 Guardian test functions in `test_stageB_leakage.py` and `test_research_features.py` | Excluded from collection by HEAD's own `conftest.py` `collect_ignore` (D-019); they `import pandas`/`sklearn`, which are absent from the venv. Not my deselect — no edit made. | Owner: relocate them to the research project or provision pandas/sklearn, then re-run. |
| Runtime proof that no MetaTrader5 attach happened | Never allowed to connect; evidence is static (no `initialize(`/`.attach(` in `tests/`, `FakeMt5` injection). I did not instrument Win32/terminal processes. | Not required for this audit; a sandbox-level network/process trace would be needed for runtime proof. |
| Coverage numbers (`~95%`, `99.69%`) quoted in docs | Coverage runs write a data file into the tree — forbidden by the freeze. No coverage was measured. | Owner: run once the freeze is lifted. |
| Behaviour under concurrency / long-running soak | Out of scope for an offline suite execution. | — |
| `docs/agent-log/` entry (project rule 9) | Task constraint limited writes to two files in the frozen tree. | Owner: decide whether rule 9 or the freeze wins for this batch. |
