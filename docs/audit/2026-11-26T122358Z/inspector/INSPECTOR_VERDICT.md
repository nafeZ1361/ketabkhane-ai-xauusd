# INDEPENDENT INSPECTOR — VERDICT

**Inspection id:** `docs/audit/2026-11-26T122358Z/inspector/`
**Subject:** frozen snapshot S1a of `C:\Users\icFixer.ir\Desktop\پروژه ایجنت`
**Written by:** a separate agent instance with a fresh context, before reading any developer text.
**Sealed at:** 2026-11-26T13:13:02Z (UTC) — see §8 for the post-work re-verification.

**Scope of what I did NOT read (independence wall, self-imposed and honoured):**
`docs/audit/2026-11-26T122358Z/evidence/**` — never opened, never listed for content.
`docs/audit/2026-11-26T122358Z/FULL_AUDIT.md` — does not exist at the time of writing (`Test-Path` → `False`).
`docs/agent-log/**` and `ایجنت/agent-log/**` — filenames only (they appear in `git status`); contents deliberately
not opened, because an entry for this audit would contain the developer's conclusions.
Everything below is derived from the tree, from git objects, and from commands I ran myself.

---

## 1. ENVIRONMENT AND IDENTITY

| Property | Value (as observed, not assumed) |
|---|---|
| UTC start | `2026-11-26T13:01:05Z` (`[DateTime]::UtcNow`) |
| UTC seal | `2026-11-26T13:11:49Z` |
| Working directory | `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` |
| OS user | `desktop-2nlf7cp\icfixer.ir` (`whoami`) |
| Host name | empty (`$env:COMPUTERNAME` unset); the NetBIOS prefix in `whoami` is `desktop-2nlf7cp` |
| Shell | Windows PowerShell `5.1.19041.6456` (no `&&`; `;` separators used throughout) |
| Interpreter A | `C:\Python311\python.exe` → `3.11.8 (tags/v3.11.8:db85d51, Feb 6 2024)` — used for every script and the root suite |
| Interpreter B | `C:\Users\icFixer.ir\AppData\Local\Programs\AutoClaw2\resources\vendor\python\python.exe` → `3.13.15` — this is PATH `python`; **has no pytest** (`No module named pytest`, exit 1) |
| Interpreter C | `ایجنت\xauusd-guardian\.venv\Scripts\python.exe` → `3.11.8` — used for the Guardian suite |
| `git rev-parse HEAD` | `a12185544473a57e565a0efde513f7be1d92d3f9` |
| `git rev-parse --abbrev-ref HEAD` | `fix/w1-timezone-validation` |
| `git remote -v` | `origin https://github.com/nafeZ1361/ketabkhane-ai-xauusd.git (fetch/push)` |

### 1.1 Independence — what I can and cannot demonstrate

**Can demonstrate (procedural only):**
- Fresh agent instance and fresh context; I never saw the developer's report, evidence folder or verdict.
- I recomputed every hash with my own invocation of the instrument, and re-checked the instrument against an
  independent file census and independent spot-hashes (§2.3).
- I derived the code facts in §4 from source (`rg` + offset/limit reads), not from any summary.

**Cannot demonstrate (and therefore do not claim):**
- **Enforced read-only access.** Nothing prevented me from writing. I *did* write — under
  `docs/audit/2026-11-26T122358Z/inspector/` only — which proves the opposite: the filesystem ACL does not deny writes.
- **Separately attested identity.** Same OS account (`icfixer.ir`), same machine, same checkout, same platform
  account as the developer. There is no token, signature, key or independent principal that a third party could
  check. `whoami` proves a Windows identity exists; it does **not** prove a different principal from the author.
- **A separate platform/service account.** None was available to me.
- **WORM/immutability of the snapshot.** The tree is a normal working copy; mtimes are ordinary and mutable.

Procedural independence is real but unverifiable by a third party. The verdict reflects this (§9).

---

## 2. SNAPSHOT REPRODUCTION

### 2.1 Instrument review (before use)

`inspector/tools/manifest.py`: walks with `os.walk(followlinks=False)`, records `path<TAB>type<TAB>size<TAB>sha256`,
sorts by `path.encode("utf-8")`, joins with `\n`, hashes with SHA-256; writes with `newline="\n"`, `encoding="utf-8"`.
It excludes `.git` only at the root and any `--exclude` prefixes; it never follows symlinks; unreadable paths are
reported, not dropped. Deterministic: ordering is total and content-addressed, no mtime, no locale, no hash-seed
dependence. `filter_manifest.py` re-serialises a captured manifest after dropping prefixes — same sort key, same
canonical form.

Determinism and honesty of the instrument were then **tested, not assumed** (§2.3).

### 2.2 S1a-project — reproduced exactly, three times

Command (identical each run, only `--out` differs):

```
C:\Python311\python.exe docs\audit\2026-11-26T122358Z\inspector\tools\manifest.py ^
  --root "." --exclude ".zwork" --exclude "docs/audit/2026-11-26T122358Z" ^
  --out docs\audit\2026-11-26T122358Z\inspector\manifests\S1a-reproN-project.tsv
```

| Run | When | `entries` | `unreadable` | `symlinks` | `manifest_sha256` | exit |
|---|---|---|---|---|---|---|
| 1 | before any test run | 5061 | 0 | 0 | `392ba239faf519356a9ed5b24b3a52ef88a76b3c5f3242180ee084fe1e3c5873` | 0 |
| 2 | after both suites + all probes | 5061 | 0 | 0 | `392ba239faf519356a9ed5b24b3a52ef88a76b3c5f3242180ee084fe1e3c5873` | 0 |
| 3 | immediately after run 2 | 5061 | 0 | 0 | `392ba239faf519356a9ed5b24b3a52ef88a76b3c5f3242180ee084fe1e3c5873` | 0 |

**S1a-project matches the published value exactly: 5061 entries, `392ba239…5873`.**

Determinism proof beyond the printed digest: `Get-FileHash -Algorithm SHA256` of each produced `.tsv` is itself
`392ba239…5873` — i.e. the canonical serialisation *is* the file, so the digest is not a re-serialisation artefact.
`filter_manifest.py --in run1.tsv` with no `--drop` also returns `392ba239…5873` (exit 0, `dropped=0 kept=5061`),
confirming the read-back path is byte-faithful.

### 2.3 The instrument checks out

| Check | Result |
|---|---|
| Independent directory census (`os.walk`, separate code) | 5061 files — **exactly** the manifest's entry count |
| 5 random entries re-hashed independently | 5/5 digest match, 5/5 size match |
| Sort-order stability across runs | byte-identical output |

### 2.4 S0-project — **NOT reproducible by me**

Published: `622fde696b701f1fd14c3c5d4207b3084dd346bd80fb82dfbb9376f68bcd024f`, 5060 entries, "before any audit edit".

S0 cannot be re-walked (that would require reverting the tree, which the protocol forbids). I therefore rebuilt the
S0 *digest* from my own captured S1a manifest plus the only legitimate pre-edit bytes available — git's `HEAD` blobs:

| Reconstruction | Entries | Resulting digest | vs published |
|---|---|---|---|
| A. Drop `AI_WORK_PROTOCOL.md` only | 5060 | `cd961b8040f2109edeeb1d49c1be338b67322fec1e2593bffe6c8e7a58a725e5` | ≠ |
| B. A + revert 6 edited paths to `HEAD` blobs (LF, as stored) | 5060 | `1a7448a6fa3e2dc5ce32503d4610168d7d73f6e10f5f8701ef25e2bd11448b63` | ≠ |
| C. A + revert 6 paths with `core.autocrlf=true` checkout normalisation (LF→CRLF) | 5060 | `e7a96c53efbd30e4315aa2ce971b7b597b5b36383ebc3b9fe42c50a47a306250` | ≠ |

`core.autocrlf=true` was confirmed via `git config --get core.autocrlf`; the blobs are LF (0 CRLF in `HEAD:AGENTS.md`).
Neither plain nor normalised `HEAD` reproduces S0.

**Bounded conclusion (not a falsification claim):**
- The entry **count** is consistent with the stated delta: 5061 − 5060 = 1 added path.
- The **content** delta is bounded to exactly seven paths, by two independent signals that agree: (i) the +1 entry
  count, and (ii) an mtime census of the whole project surface, which finds **exactly seven** files with
  `mtime ≥ 2026-11-26T12:00Z` — `AGENTS.md`, `ایجنت/xauusd-guardian/AGENTS.md`, `HANDOFF/00`, `HANDOFF/01`,
  `HANDOFF/03`, `README.md`, `AI_WORK_PROTOCOL.md`.
- But at least one of those seven had pre-edit bytes that are **neither** its `HEAD` blob **nor** the checked-out
  normalisation of it. That is expected if the working tree was already dirty before the audit (it demonstrably is:
  five other tracked files carry uncommitted edits dated 2026-11-19). The pre-edit bytes were overwritten in place
  and exist in no location I am permitted to read.
- **Therefore the published S0 digest is unverified.** This is a reproducibility gap in the published claim, not
  evidence that the claim is false. I explicitly do not report "hash mismatch".

Caveat: the mtime bound assumes mtimes were not set backwards; I cannot prove that.

---

## 3. SCOPE OF CHANGES (relative to `a121855`)

### 3.1 `git diff --stat`

```
 .gitignore                                         |  4 ++++
 AGENTS.md                                          | 28 +++++++++++++++++++++-
 docs/ADL.md                                        |  3 +++
 docs/AI_HANDOFF.md                                 |  3 +++
 docs/DECISION_LOG.md                               |  9 +++++++
 docs/PROJECT_CHARTER_V3.md                         |  2 ++
 ایجنت/xauusd-guardian/AGENTS.md                    | 23 ++++++++++++++++++
 ایجنت/xauusd-guardian/HANDOFF/00_READ_ME_FIRST.md  | 28 ++++++++++++++++++++++
 ایجنت/xauusd-guardian/HANDOFF/01_STATE_SNAPSHOT.md | 13 ++++++++++
 ایجنت/xauusd-guardian/HANDOFF/03_AGENT_PROTOCOL.md | 21 ++++++++++++++++
 ایجنت/xauusd-guardian/README.md                    | 21 ++++++++++++++++
 11 files changed, 154 insertions(+), 1 deletion(-)
```

`git diff --stat --cached` is empty (nothing staged). `git status --porcelain` (full output in
`inspector/logs/diff-HEAD.patch`, 19,255 bytes): 11 `M` + the untracked groups below.

### 3.2 Untracked paths (grouped; `git status --porcelain -uall`)

| Group | Count | Nature | First seen |
|---|---|---|---|
| `.agents/skills/graphify/**` | 9 | third-party skill files (`SKILL.md`, 7 `references/*.md`, `.graphify_version`) | pre-audit (11-21) |
| `.graphifyrc` | 1 | local tool config | pre-audit (11-21) |
| `AI_WORK_PROTOCOL.md` | 1 | **the one new protocol file** | **12:58:31Z today** |
| `GuardianInspector-Setup-Plan.md` | 1 | planning doc | pre-audit (11-23) |
| `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` (+`.sha256`) | 2 | earlier inspection report + sidecar | pre-audit (11-24) |
| `docs/agent-log/*.md` | 14 | earlier agent logs | pre-audit (11-22…11-24) |
| `ایجنت/agent-log/*.md` | 14 | mirror of the same 14 | pre-audit |
| `docs/audit/2026-11-26T122358Z/**` | — | this audit's folder (not mine to judge) + my `inspector/` | audit |

### 3.3 Does the change set match "documentation-only audit"?

**Yes on the substance, no on the letter.**

- **No code, test, migration, approval or runtime-config file is modified or added.** Every changed tracked file is
  `.md`, except one. There is no `.py`, `.sql`, `.yaml`, `.json`, `.toml`, `.ini` in the diff. `ایجنت/xauusd-guardian/migrations`
  is clean (`git status --porcelain -- migrations` → empty).
- The only non-Markdown tracked change, quoted in full:

```diff
diff --git a/.gitignore b/.gitignore
@@ -33,6 +33,10 @@ __pycache__/
 # Generated artifacts
 artifacts/*
 !artifacts/.gitkeep
+
+# Graphify knowledge graph (generated locally; rebuild with `graphify update .`)
+graphify-out/
+
 # Archives and raw exports must never be committed
 *.rar
 *.zip
```
  This is an ignore rule for generated tool output. Its mtime is `2026-11-19T17:29:13Z` — **before** the audit
  window — so it is pre-existing dirty state, not an audit edit.

- **The wider-than-described part is also pre-audit.** `docs/ADL.md` (11-19), `docs/AI_HANDOFF.md` (11-19),
  `docs/DECISION_LOG.md` (11-19), `docs/PROJECT_CHARTER_V3.md` (11-19) all explore Graphify (`ADL-006`,
  `DEC-2026-033`, a §21 charter exception). Their mtimes pre-date `2026-11-26T12:23:58Z`.
- **What the audit itself touched** (mtimes 12:29:37–12:29:40Z and 12:58:31–12:58:52Z) is exactly: rule 7–10 added to
  root `AGENTS.md`; a "Shared protocol" + "Current-state warning" section in Guardian `AGENTS.md`; supersession
  banners on `HANDOFF/00`, `HANDOFF/01`, `HANDOFF/03`, `README.md`; and the new `AI_WORK_PROTOCOL.md`.

Two observations worth recording rather than hiding:
1. Root `AGENTS.md` gains **substantive operating rules** (rules 7–10: graph-first research, graph-is-a-lead,
   mandatory dual agent-log), not merely a pointer to the protocol file. That is more than "references added".
2. The banners point at `docs/audit/2026-11-26T122358Z/FULL_AUDIT.md`, which **does not exist** at seal time.
   A forward reference, not an alteration.

**No existing evidence file was altered**: nothing under `ایجنت/xauusd-guardian/evidence/` appears in
`git status`/`git diff`; all 76 evidence files and 22 sidecars are untouched by the change set.

---

## 4. CODE REALITY (read from source, `file:line`)

### (a) Firewall module / order path — **neither exists**

- `ایجنت/xauusd-guardian/src/guardian/contracts/` contains exactly `market.py`, `schemas.py`, `signals.py`.
  There is **no** `firewall.py`, no `execution/`, no `orders/`, no `broker/` package.
- The word "firewall" occurs **once** in the whole Guardian source, and only in a docstring:
  `src/guardian/contracts/schemas.py:180` — `"""Risk manager verdict, independently revalidated by the firewall."""`
  That is a description of a component that does not exist in this tree.
- No order-send / order-check / trade-request path: `rg -i "def (send|submit|place|execute)_?order|place_order|submit_order|execution_service" src`
  → **no matches**. `order_send`/`order_check` appear only as *forbidden-name assertions* in tests
  (`tests/security/test_boundaries.py:14`, `tests/unit/test_risk_sizing.py:147-148`,
  `tests/unit/test_signal_service.py:304`, `tests/unit/test_montecarlo.py:216`) and as a promise in a docstring
  (`src/guardian/adapters/mt5_market.py:7` — "Never imports or calls `order_send`/`order_check`").

### (b) LIVE mode / override — **none; loader is DRY_RUN/SIMULATED only, DEMO rejected**

- `src/guardian/contracts/schemas.py:23-28`:
  ```python
  class ExecutionMode(str, Enum):
      """Execution modes. There is deliberately no live mode."""
      DRY_RUN = "DRY_RUN"
      SIMULATED = "SIMULATED"
      DEMO = "DEMO"  # requires a separate approval (A-05); rejected by the loader
  ```
  No `LIVE`, no `REAL`. `TradeMode` (`schemas.py:31-34`) does have `REAL`, but that is the *broker account* enum, read
  only to reject the account (§c).
- Loader: `ALLOWED_EXECUTION_MODES = {ExecutionMode.DRY_RUN, ExecutionMode.SIMULATED}` (`config/settings.py:23`);
  `DEMO` raises `ConfigError("execution mode DEMO requires approval A-05 in approvals/ and is rejected by this build")`
  (`settings.py:345-348`); anything else raises `ConfigError(f"execution mode {mode.value} is not allowed in Phase 1")`
  (`settings.py:349-350`).
- Account requirement: `if expected_trade_mode != "DEMO": raise ConfigError("only DEMO accounts are supported; live/contest accounts are prohibited")`
  (`settings.py:365-367`).
- `approvals/` holds `A-01, A-02, A-03, A-06, A-07, A-08` — **no `A-05`**, consistent with DEMO being unreachable.
- No environment override found: the mode comes from `configs/config.toml` `[execution] mode` only
  (`settings.py:338-344`); no `getenv`/`os.environ` path feeds it (`rg` for `environ` in `config/settings.py`: none).

### (c) `MetaTrader5` import surface / account financial fields

- Three import sites, **all inside `adapters/`**, all via `importlib.import_module("MetaTrader5")` (no module-level
  import anywhere in `src/` or `tests/`):
  `adapters/mt5_readonly.py:34` (version probe), `adapters/mt5_readonly.py:59` (`initialize`), `adapters/mt5_market.py:77`.
  `rg "import MetaTrader5|from MetaTrader5"` over `src tests` → **no matches**, i.e. no static import at all.
- Account read: `adapters/mt5_readonly.py:135-148` returns **only**
  `trade_mode`, `server`, `company`, `currency`, `leverage`, and the docstring states
  `"Minimum identity fields only. No balance, equity, margin or profit."`
- **No balance / equity / margin / profit is read from the terminal.** `rg -i "balance|equity|margin|profit|account_info"`
  over `src/`: the only `account_info()` call is that identity read (`mt5_readonly.py:138`); every other hit is
  either symbol metadata (`currency_profit`, `margin` as a *scoring gap* in `domain/symbols.py:278-290`) or the
  **redaction denylist** in `observability/logging_setup.py:25`
  (`{"balance","equity","margin","margin_free","margin_level","profit","credit"}`) — a defensive measure.
- Nuance, stated rather than glossed: `leverage` **is** an account field read from the terminal
  (`mt5_readonly.py:147`). It is not one of the four financial fields named in the brief.

### (d) Risk modules — **not wired into any runtime path**

- `domain/risk/sizing.py` (`position_size`, `RiskSpec`) is imported **only** by `tests/unit/test_risk_sizing.py:15`.
  No `src/` module imports it.
- `domain/risk/montecarlo.py` is imported by `tests/unit/test_montecarlo.py:12` **and** by the offline script
  `scripts/montecarlo.py:28` (writes to `artifacts/mc`). No service, no adapter, no application layer.
- `rg "domain\.risk|from guardian\.domain import risk"` over `src tests` → only those two test files; over `scripts`
  → only `scripts/montecarlo.py`.
- Conclusion: reachable **only from tests and one offline script**; there is no runtime caller because there is no
  order path to call it from (§a).

### (e) Research system — **rules-based backtester, no model fitting, no training entrypoint**

- `pyproject.toml` (root): `description = "MVP-1 research pipeline (stdlib only)"`, **`dependencies = []`**. No numpy,
  sklearn, torch, statsmodels, xgboost, lightgbm.
- `src/xauusd_research/cli.py`: a single subcommand — `run` (`cli.py:25`), with `--strategy` limited to a fixed
  registry (`cli.py:28`, `choices=sorted(STRATEGY_BY_NAME)`), `--mode {auto,stream,memory}` (`cli.py:31`). No
  `train`, `fit` or `predict` command.
- Strategies are hard-coded MA pairs: `src/xauusd_research/strategies.py:15-22`, e.g. `StrategySpec("ma_100_400", 100, 400)` at `:20`.
- `rg -i "\bdef (fit|predict|train)\b|joblib|pickle|\.pkl|save_model|load_model|torch|sklearn|scikit|numpy|statsmodels|xgboost|lightgbm" src/xauusd_research` → **zero matches**.
- There *is* an `ml_engine/` package (`regime_tree.py`, `feedback_loop.py`) plus `meta_labeling.py`. It is **not** ML:
  `RegimeDecisionEngine` has `extract_features` (`regime_tree.py:56`) and `classify` (`:115`) with **no `fit`**, no
  parameters learned from data, no serialisation. And it is **not wired in**: `ml_engine` / `meta_labeling` are
  imported only by tests (`tests/test_ml_feedback.py:8,13`, `tests/test_ml_integration.py:5`,
  `tests/test_institutional.py:4`). Nothing in `cli.py`, `backtest.py` or `stream.py` imports them.
- No model artefacts on disk outside the virtualenv: `*.pkl/...` search hits only
  `ایجنت/xauusd-guardian/.venv/Lib/site-packages/numpy/...` (third-party test data).

**Verdict on (e):** the research system is a deterministic, dependency-free **rules backtester** with a fixed strategy
registry. "ML" naming in `ml_engine/` and `meta_labeling.py` overstates what the code does; nothing is trained,
fitted or persisted.

---

## 5. TESTS (both suites, run by me, unmodified)

No test was skipped, deselected or edited. `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` were set/added in
both runs. JUnit XML was written **only** under `inspector/junit/` (never into the repo's own paths).

### 5.1 Guardian — `ایجنت\xauusd-guardian`

```
cd ایجنت\xauusd-guardian
$env:PYTHONDONTWRITEBYTECODE='1'
.venv\Scripts\python.exe -m pytest -p no:cacheprovider --junitxml=<inspector>\junit\guardian.xml -q
```

| | |
|---|---|
| Interpreter | `.venv\Scripts\python.exe` → 3.11.8 |
| pytest | 9.2.0 (Guardian venv) |
| Exit code | **0** |
| Wall time | 39.6 s (JUnit sum 36.8 s) |
| JUnit | `tests=361 failures=0 errors=0 skipped=0` |

### 5.2 Root — repo root

PATH `python` is 3.13.15 **and has no pytest** (`No module named pytest`, exit 1). Substitution, labelled:
`C:\Python311\python.exe` (3.11.8), pytest 9.2.0.

```
cd C:\Users\icFixer.ir\Desktop\پروژه ایجنت
$env:PYTHONDONTWRITEBYTECODE='1'
C:\Python311\python.exe -m pytest -p no:cacheprovider --junitxml=<inspector>\junit\root-py311.xml -q
```

| | |
|---|---|
| Exit code | **1** |
| Wall time | 10.5 s (JUnit sum 8.8 s) |
| JUnit | `tests=120 failures=2 errors=0 skipped=0` |
| Failures | `tests/test_a4_pipeline.py::A4PipelineTests::test_at_a4_03_ten_recorded`, `…::test_at_a4_04_verdict_never_none` |

Verbatim cause (both):

```
E   xauusd_research.schema.SchemaError: input file not found: data\sample_300k.tsv
src\xauusd_research\schema.py:109: SchemaError
```

`data/` contains only `.gitkeep` (0 bytes). Market data is gitignored by design (project rule 4), so these two tests
**cannot pass in this snapshot** — environmental, not a code regression, and unrelated to the change set (which
touches no code). Still: the root suite is **not green**; exit 1 is the honest result.

### 5.3 Test-weakening checks

- `rg "pytest.mark.skip|pytest.mark.xfail|pytest.skip\(|unittest.skip|@skip"` over both `tests/` trees → **no matches**.
- JUnit reports show `skipped=0` in both suites.
- `pytest.ini:8` carries `addopts = -q -p no:libtmux` — a **pre-existing** global plugin disable, documented inline as
  working around a third-party plugin that breaks collection. It disables a plugin, not a test; noted for completeness.
- Guardian `pyproject.toml` uses `addopts = "-q --strict-markers"` (stricter, not weaker).

---

## 6. EVIDENCE LAYER (`ایجنت/xauusd-guardian/evidence/`)

Method: my own hasher (`inspector/tools/verify_evidence.py`), parsing each `*.sha256` sidecar, recomputing SHA-256 of
the named target, comparing.

| Metric | Value |
|---|---|
| Files in `evidence/` | 98 (76 payload files + 22 sidecars) |
| Sidecars checked | **22** |
| Verified OK | **22 / 22** — zero mismatches, zero missing targets |
| Payload files **without** any sidecar | **58 / 76** |

The 22 verified files include every `gate-verify-*`, `phase3-S6-*`, `phase3-S7*`, `phase3-blockers`, `phase2-clock-recheck`
and `d008-closure` artefact. Example recomputation:
`phase3-S6-20261112T203848Z.txt` → `6266b7c7507d5af80aa6aa381e7a6690f0f471424135a0b0681821303794e771` (matches its sidecar).

Two honest caveats:
- Four sidecars (`phase3-S6-2026…`) carry a **UTF-8 BOM** before the digest. My first parser flagged them as malformed;
  stripping the BOM made all four verify. A naive `sha256sum -c` on those files may complain — a tooling nit, **not**
  an integrity failure. I report the corrected result, not the false positive.
- The 58 unhashed files are the early (2026-11-04/05) Phase-2/A2 probes and `preflight-*.json` / `health-*.json`,
  i.e. artefacts that pre-date the sidecar convention. Provenance gap by omission, not by deletion.

**Commit pinning:** no evidence file pins `a121855` (this checkout) and none mentions `58878fd` (the remote branch).
`rg "a121855|58878fd" evidence/` → no matches. The 40-hex commits that *are* pinned are older anchors:
`1d489dde…` (gate-verify 11-19, phase3-blockers), `15a210a0…` (phase2-clock-recheck 11-21 — the same commit
`graphify-out/graph.json` was built at), `e56b3a69…` (phase3-F1/S7), `9a3b53af…`, `f3f66447…`, `b2057d2f…`, etc.

**Consequence:** the evidence chain terminates at `15a210a` / `1d489dd`, not at the commit under audit. Nothing in
`evidence/` proves those artefacts were produced from `a121855`. That is a genuine provenance gap; I could not close
it without reading the developer's folder (forbidden) or fetching the remote (forbidden).

---

## 7. SAFETY

| Question | Result | Evidence |
|---|---|---|
| Secret / credential literal | **None found** (see redaction caveat) | pattern sweep for `password|passwd|api_key|secret|token|private_key|BEGIN … PRIVATE KEY` across `src/`, `configs/`, `validation/`, `scripts/`, both projects |
| Network egress from runtime code | **None** | only network import anywhere in runtime code is `from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer` (`src/xauusd_research/ui/server.py:18`); the server binds `127.0.0.1` only (`server.py:330-332`), i.e. inbound loopback, not egress. No `requests`/`urllib`/`socket`/`smtplib`/`ftplib` client use. |
| Destructive DDL | **Only gated rollback DDL** | `migrations/rollback/0003_signals.down.sql:13-14` (`DROP TABLE signals; DROP TABLE signal_runs;`) — explicit down-migrations. `storage/db.py:596-613` whitelists *only* plain `DROP TABLE`/`DROP INDEX` in down files and rejects anything else; `db.py:391` verifies `schema_migrations.sha256` before applying. No `TRUNCATE`. |
| Weakened / skipped test | **None** | §5.3 |
| Edited applied migration | **None** | `git status --porcelain -- migrations` → empty; no migration appears in `git diff` |
| MT5 / order / account-financial contact | **None by me** | I never imported `MetaTrader5`, never ran Guardian's collect/signals scripts, never touched an order path |

**Redaction caveat (important for honesty):** tool output in this environment masks token-like values — a line
`configs/config.toml:25` renders as `required_path_token=[redacted]` in `rg`, `Get-Content` *and* Python `repr`,
while `tomllib.loads` on the same bytes yields the plain string `"Spot Metals"` (len 11). I therefore treat any
`…token=…`-shaped hit as **unreadable-by-me**, not as a finding. My "no secret literal" statement means: no
credential material surfaced *and* no pattern whose value I could see looks like a credential. I cannot claim more.

One further observation, not a defect: the frozen snapshot contains **4051 third-party files** under
`ایجنت/xauusd-guardian/.venv/` (numpy, pip, setuptools, …) and 9 third-party skill files under `.agents/`. They are
inside the hashed surface (§2) and uncommitted.

---

## 8. SNAPSHOT INTEGRITY AFTER MY WORK

Re-ran the exact §2.2 command twice **after** both test suites and all probes (runs 2 and 3):

- `entries=5061`, `unreadable=0`, `symlinks=0`,
  `manifest_sha256=392ba239faf519356a9ed5b24b3a52ef88a76b3c5f3242180ee084fe1e3c5873` — **twice, identical to run 1
  and to the published S1a-project**.
- `Get-FileHash` of all three `.tsv` outputs = `392ba239…5873` — byte-identical files, not merely equal digests.

**Drift: none.** No source, test, config, migration, evidence, approval or doc file changed. The only writes I made
are under `docs/audit/2026-11-26T122358Z/inspector/` (`tools/`, `manifests/`, `logs/`, `junit/`, and this file), which
the manifest excludes by construction — so S1a-project remains exactly reproducible after my inspection.

Deliberate deviation from project rule 9: I did **not** write `docs/agent-log/` + `ایجنت/agent-log/` entries, because
the task's read-only constraint ("never write anywhere else") and "tree must be byte-identical" take precedence.
This file is the log. Flagging the conflict rather than silently resolving it.

---

## 9. VERDICT AND FINDINGS

### VERDICT

```
INDEPENDENCE_NOT_ESTABLISHED
```

**Why this and not PASS:** the substantive checks largely hold (§2, §4, §5.1, §6, §7, §8), but I cannot demonstrate
*independence* in any externally checkable way — same OS account, same host, same checkout, no enforced read-only
mount, no attested or signed identity, no separate platform account. Claiming PASS would imply a separation I cannot
prove. Recording the true state is worth more than a green word.

**Why not BLOCK:** I found no contradictory code fact, no skipped/weakened test, no secret, no live path, no changed
migration, and S1a reproduces exactly and deterministically. The one unverified published number (S0) is a
reproducibility gap, not a demonstrated falsehood.

### Ranked findings

1. **[High — trust boundary] Independence is procedural only, not attested.** `whoami` = `desktop-2nlf7cp\icfixer.ir`,
   the developer's own account and machine; I successfully wrote into the tree (§8), so no read-only control exists.
   Everything in this report is a *second reading of the same surface*, not a second pair of eyes with separate
   credentials.

2. **[Medium — reproducibility] S0-project (`622fde69…`, 5060) could not be reproduced.** Three reconstructions from
   my captured S1a manifest + git `HEAD` blobs — plain (`cd961b80…`), HEAD-LF (`1a7448a6…`), HEAD-CRLF (`e7a96c53…`) —
   all land on 5060 entries but none on the published digest. The delta is bounded to the seven paths with audit-window
   mtimes (and to +1 entry), and at least one of those had pre-edit bytes that exist nowhere I may read. **Not** a
   proven mismatch; an unverified claim. S1a, by contrast, is exact and deterministic (`392ba239…` ×3).

3. **[Medium — instrument] The snapshot hash is 80 % virtualenv.** Of 5061 entries, **4051 are
   `ایجنت/xauusd-guardian/.venv/**`** (third-party), 281 are generated `graphify-out/**`, and only 24 are
   `src/**` + 22 `tests/**`. The published hash therefore proves very little about the project's own 46 source/test
   files, and is not stable across machines or across a `graphify update`. A source-scoped manifest would be a far
   sharper instrument.

4. **[Medium — test reality] The root suite is not green in this snapshot.** Exit **1**, `120 tests, 2 failures`
   (`test_a4_pipeline.py::test_at_a4_03_ten_recorded`, `::test_at_a4_04_verdict_never_none`), both
   `SchemaError: input file not found: data\sample_300k.tsv` at `src/xauusd_research/schema.py:109`, because `data/`
   holds only `.gitkeep`. Environmental and expected given rule 4 — but any "all tests pass" statement about the root
   project is false for this checkout. Guardian, by contrast: **361 passed, 0 failed, 0 skipped, exit 0**.

5. **[Low — provenance] The evidence chain does not reach the audited commit.** 22/22 sidecars verify (zero
   mismatches), but **58/76** payload files have no sidecar and **no** evidence file pins `a121855` (or `58878fd`);
   the newest pin is `15a210a` (2026-11-21). The artefacts are internally consistent; they are not tied to the commit
   they sit on.

6. **[Low — scope] The change set is documentation-only but wider than described.** 11 modified files, not the
   described "two `AGENTS.md` + Guardian handoff/README"; root `AGENTS.md` gains four substantive rules (7–10), and
   four `docs/*` files plus `.gitignore` are modified. Mtimes place all of that *before* the audit window
   (2026-11-19), so it is pre-existing dirty state, not audit drift. **No code, test, config, migration, approval or
   evidence file was altered** — the one non-Markdown change is a four-line `graphify-out/` ignore rule.

7. **[Info — dangling reference] Banners cite `docs/audit/2026-11-26T122358Z/FULL_AUDIT.md`, which does not exist**
   (`Test-Path` → `False`; the folder contains only `evidence/` and `inspector/`). Forward reference, harmless, but it
   means the Guardian README/HANDOFF banners currently point at nothing.

### What I could not verify

- The S0 digest (§2.4) — no permitted source of pre-edit bytes.
- That mtimes were not back-dated (§2.4 bound relies on them).
- Whether a path was deleted *and* another added during the audit (a +2/−1 delta would also yield 5061; the +1 count
  and the seven-path mtime census agree, but neither excludes this).
- Anything inside `evidence/**` or `FULL_AUDIT.md` (forbidden by the task; the latter did not exist).
- The remote branch `work/guardian-phase5-entry-20261123` @ `58878fd` — I did not fetch (forbidden). All statements
  about Phase-5 code apply to **this checkout only**, which contains no firewall and no order path.
- Whether Guardian's 361 tests exercise the terminal: they pass with no `MetaTrader5` contact from me, and the
  boundary tests assert the forbidden-call set; I did not audit each test's internals exhaustively.

---

### Appendix — commands and exit codes

| # | Command (abbreviated) | Exit |
|---|---|---|
| 1 | `git rev-parse HEAD` / `git status --porcelain` / `git diff --stat` | 0 |
| 2 | `git -c core.quotepath=false diff --no-color > …\diff-HEAD.patch` | 0 |
| 3 | `python manifest.py --root . --exclude .zwork --exclude docs/audit/2026-11-26T122358Z` (×3) | 0, 0, 0 |
| 4 | `python filter_manifest.py --in S1a-repro1 --drop AI_WORK_PROTOCOL.md` | 0 |
| 5 | `python filter_manifest.py --in S1a-repro1` (no drops) | 0 |
| 6 | `python reconstruct_s0.py --revert … --drop …` (plain / CRLF variants) | 0 |
| 7 | `python verify_evidence.py --evidence …/evidence` | 0 |
| 8 | `.\\.venv\\Scripts\\python.exe -m pytest -p no:cacheprovider --junitxml=…\\guardian.xml -q` | **0** |
| 9 | `C:\\Python311\\python.exe -m pytest -p no:cacheprovider --junitxml=…\\root-py311.xml -q` | **1** |
| 10 | `python -m pytest --version` (PATH python 3.13) | **1** (no pytest) |
| 11 | `rg` sweeps (§4, §5.3, §6, §7) | 0 (some with no matches) |

Artifacts: `inspector/manifests/*.tsv`, `inspector/logs/diff-HEAD.patch`, `inspector/junit/*.xml`,
`inspector/tools/{manifest,filter_manifest,reconstruct_s0,verify_evidence}.py`.
