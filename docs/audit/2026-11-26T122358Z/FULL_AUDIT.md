# FULL AUDIT — XAUUSD Guardian + root research system

**Audit id:** `2026-11-26T122358Z`
**UTC window:** 2026-11-26T12:23Z → 2026-11-26T13:1xZ
**Repository:** `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` → `origin https://github.com/nafeZ1361/ketabkhane-ai-xauusd.git`
**Mode:** read/verify. No source, test, config, migration, approval or existing-evidence change. Sync not performed.
**Protocol installed:** [`AI_WORK_PROTOCOL.md`](../../../AI_WORK_PROTOCOL.md)

---

## VERDICT

```
BLOCKED
```

Four blockers, none of which is a matter of opinion:

1. **The checked-out tree is not the Phase-5 state.** Local `HEAD` is 85 commits behind the Phase-5
   entry branch (80 of them inside `ایجنت/xauusd-guardian/`). The F1 firewall contract and its
   test set exist only on the remote branch and are **absent from this checkout**.
2. **The root research suite is red**: 120 collected, 118 passed, **2 failed**, exit 1 — while the
   project documents state or imply a green suite.
3. **The evidence chain does not reach the audited commit.** 22/22 sidecars verify, but no evidence
   file pins `a121855`, and one cites a commit that does not exist in this repository.
4. **F1 has no acceptance decision**, and the reason recorded for withholding it ("the report digest
   could not be recomputed") is no longer true — the digest recomputes exactly here.

**Inspector verdict:** `INDEPENDENCE_NOT_ESTABLISHED` — see §10. This is the honest outcome: the
second inspection was a genuine fresh-context re-derivation, but it ran under the same OS account
and host with no enforced read-only mount and no attested identity, so it cannot be presented as an
independent acceptance. Even a fully independent PASS would not clear blockers 1–4.

**What is genuinely healthy:** the DEMO/DEMO-only safety boundary holds in code; the Guardian
suite is green (361/361); the evidence files are internally consistent; approvals form an intact
hash chain. Details in §§6–7.

---

## 1. Repository identity and snapshots

### 1.1 Verified identity (not assumed from the brief)

| Item | Expected by the brief | **Actual** | Status |
|---|---|---|---|
| Git root | the workspace | `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` | match |
| Remote | `nafeZ1361/ketabkhane-ai-xauusd` | same | match |
| Branch | `work/guardian-phase5-entry-20261123` | **`fix/w1-timezone-validation`** | **MISMATCH** |
| HEAD | `58878fd86af…` | **`a12185544473a57e565a0efde513f7be1d92d3f9`** (2026-11-22) | **MISMATCH** |
| Phase-5 branch | — | exists **only on the remote** at `58878fd86af837f37a4c6e1947d1d6f94eee64ff` (2026-11-24) | present, not checked out |

The two lines share merge base `8a33cdd`. Commit accounting, all verified with `git rev-list --count`:

| Comparison | Local has | Remote has |
|---|---:|---:|
| `a121855` vs `58878fd` (Phase-5 branch) | 3 | **85** (80 inside the Guardian subtree) |
| `a121855` vs `origin/fix/w1-timezone-validation` (`dfa5c96`) | 3 | **21** |

> The "21" figure in circulation is the deficit against the *current branch's own upstream*. The gap
> to the Phase-5 branch is **85**. Conflating them understates the missing work by a factor of four.
> This audit itself made that mistake once and corrected it before freezing S1a.

Working tree at start: 39 porcelain entries (11 modified, 28 untracked) — user work, preserved.

**What the local tree lacks relative to `58878fd`** (`git diff --stat 58878fd a121855` → 45 files,
+311/−2118): `src/guardian/contracts/firewall.py` (310 lines), `tests/unit/test_firewall_contracts.py`
(408), `tests/unit/test_d008_wheelhouse.py` (124), `approvals/A-09.json`, the Phase 5–12 plan set,
the external-inspector registration, and two F1 remediation evidence pairs.

### 1.2 Snapshots (SHA-256 over canonical sorted manifests)

Three nested instruments, because one number cannot serve three purposes:

| Snapshot | Scope | Entries | SHA-256 |
|---|---|---:|---|
| **S0-full** | everything except `.git/` and the audit dir | 5 111 | `b2f0bbab78a52945ebe8797b749f0d3e4037ef51ad5f4c53a9c7fd04d3aec490` |
| **S0-project** | also excludes `.zwork/` (agent-platform scratch) | 5 060 | `622fde696b701f1fd14c3c5d4207b3084dd346bd80fb82dfbb9376f68bcd024f` |
| **S0-code** | also excludes `.venv/`, `graphify-out/`, `artifacts/`, `data/`, `.agents/`, `legacy/`, caches | 411 | `d8d7946595deaa2a2dc7dd819840d28e0e898efa3170be19bcb0b073e0af1228` |
| **S1a-full** | frozen snapshot under inspection | 5 134 | `2bffd5186aceb2a5e6cc89b160ce499cc43e5ac41b9b938ce9ab425aaac48421` |
| **S1a-project** | frozen, comparable | 5 061 | `392ba239faf519356a9ed5b24b3a52ef88a76b3c5f3242180ee084fe1e3c5873` |
| **S1a-code** | frozen, code surface | 412 | `a581a02cc9ebde59dcbe40b21167e2d4f726f65a101ee4ff156183f0c68f1ca9` |

Method: every file recorded as `path<TAB>type<TAB>size<TAB>sha256`, rows sorted by the UTF-8 bytes
of the path, joined with `\n`, hashed with SHA-256. Symlinks recorded, never followed; unreadable
paths reported (0 at every capture). Instrument: `evidence/manifest.py`, read and stress-tested by
the Inspector before use.

**S0→S1a delta, on the code surface** (`S0_to_S1a_code_delta.txt`): 405 identical, **1 added**
(`AI_WORK_PROTOCOL.md`), **0 removed**, **6 changed** — root `AGENTS.md`, Guardian `AGENTS.md`,
`HANDOFF/00`, `HANDOFF/01`, `HANDOFF/03`, Guardian `README.md`. Every other granularity tells the
same story (5060/5061 project, 5111/5134 full). The change set is documentation only; no `.py`,
`.sql`, `.toml`, `.yaml`, `.json` differs.

**Reproducibility, stated honestly.** `S1a-project` was reproduced three times by the Inspector, and
the canonical serialisation file hashes to the same value that it prints. `S0` **cannot** be
reproduced from Git — the tree was already dirty when S0 was taken, so no commit reconstructs it. Its
faithful record is the retained `S0_manifest.txt`, which re-hashes to `622fde69…` (and to
`b2f0bbab…` at full scope). The Inspector's attempts to rebuild S0 from `HEAD` blobs produced three
different digests; that is expected, not a discrepancy, and is reported as an unverified-by-third-party
claim rather than a mismatch.

**Environment note.** `.zwork/` is the agent platform's own store (run notes, artifact mirrors,
attachments). It is gitignored but lies inside the tree, and the platform writes there continuously
while any agent works — S0 held 51 such files, S1a 73. That is why the project-scoped instrument
exists; a hash that includes `.zwork/` can never be stable, and the Inspector correctly flagged that
a whole-tree hash is also 80 % virtualenv (4 051 of 5 061 entries). The **code-surface** instrument
answers that criticism directly.

---

## 2. Architecture, dependency and execution maps

### 2.1 Guardian (`a121855`): 25 modules / 4 629 LOC, 11 scripts, 3 forward migrations + 1 rollback

Layering that actually holds (AST-verified, not read off a diagram):

```
scripts/ (11 entrypoints, 8 of them bootstrap sys.path by hand)
  ├── application/  market_data_service · signal_service · symbol_service
  │        └── domain/  symbols · market.{quality,session,broker_clock,time_sync} · strategy.ema_cross
  │                     storage/market_store ──► contracts.market
  ├── adapters/  mt5_readonly ──► config.settings ; mt5_market ──► mt5_readonly, broker_clock
  └── storage/db.py  (stdlib only)  ◄── every CLI
```

`contracts/`, `domain/` and `config/` never import `guardian.adapters` — enforced by
`tests/security/test_boundaries.py:89-95`. Highest fan-in: `contracts.market` and `contracts.schemas`
(7 importers each).

### 2.2 Declared path vs code — stage by stage

| # | Stage | Status | Where it really happens |
|---|---|---|---|
| 1 | MT5 read-only data | **PRESENT** | `adapters/mt5_readonly.py:56,100,135`; `adapters/mt5_market.py:170,192` |
| 2 | Validation | **PRESENT** | `domain/market/quality.py:52` called at `application/market_data_service.py:168`; a `BLOCKED` verdict quarantines and returns before insert (`:185-189`) |
| 3 | Symbol / clock | **PRESENT** | `market_data_service.py:110` (`_guard`), `:82` (`_apply_clock`), MAD ≤ 2 s at `:102` |
| 4 | Storage | **PRESENT** | `storage/market_store.py:106,184`; revisions preserved at `:171-174`; quota per chunk `:199-208` |
| 5 | Closed bars | **PRESENT** | `application/signal_service.py:126`; second refusal in `domain/strategy/ema_cross.py:56`. Note: the *collector* stores the forming bar too (`copy_rates_from_pos(start_pos=0)` at `adapters/mt5_market.py:173`) — the gate is on consumption, not capture |
| 6 | Strategy | **PRESENT** | `domain/strategy/ema_cross.py:36`, `Decimal` EMA 20/50, strictly increasing bars required |
| 7 | Signals | **PRESENT** | `signal_service.py:167`; idempotent, conflicting recomputation raises (`:239-244`) |
| 8 | Risk | **ABSENT as a stage** | `domain/risk/sizing.py:71` has **no caller outside tests**; `RiskDecision` is never constructed; `risk_decisions` never written |
| 9 | Firewall | **ABSENT** | The string appears once, in a docstring: `contracts/schemas.py:180` |
| 10 | Audit | **PARTIAL** | `audit/evidence.py:16-33` hashes; `audit_events` gets only `QUARANTINE_APPLIED`/`LIFTED` (`market_store.py:249,281`); `write_run_manifest` (`:36`) is never called |

**The path is terminal at `signals`.** Nothing consumes `Signal`; there is no producer of
`RiskDecision`; there is no firewall; there is no order path. A signal is persisted and never read
again (`SELECT … FROM signals` occurs only in `signal_service.py:162` for the idempotency check).

### 2.3 Research system (root): `Data → SMA → Backtest → Costs → Report`

`cli.run_pipeline` (`src/xauusd_research/cli.py:40-84`) is the only executable path:
5 hard-coded MA specs (`strategies.py:15-22`), long-only, signal on close, fill at next bar open
(`backtest.py:66-72`), identical timing in the streaming engine (`stream.py:55-61`), costs from a
broker profile, trades/summary/manifest writers.

Dead or orphaned: `ml_engine/`, `meta_labeling.py`, `fracdiff.py`, `validation/splits.py` are
imported **only by tests**; `validation/verdict.py` only through `strategy_generator`, itself only
called by tests; `ui/server.py` is real and wired.

---

## 3. Inspection coverage and unverifiable paths

| Area | Coverage |
|---|---|
| Guardian source | all 25 modules read at line level; import graph computed by AST over `src/`, `scripts/`, `tests/` |
| Guardian scripts/migrations/configs | all 11 scripts, 4 migrations, `configs/config.toml`, both lock files |
| Root research | every in-scope `.py` under `src/xauusd_research/` read (all < 450 LOC); `tests/`, `validation/`, `config/`, `scripts/` surveyed |
| Evidence | all 98 files under Guardian `evidence/` inventoried with size + SHA-256; 22/22 sidecars recomputed |
| Approvals | all 7 records; hash chain reimplemented and recomputed |
| Docs | ~30 status/handoff/decision documents read; D-022/D-024/D-027/D-028/D-032 reconstructed from the remote blob |
| Tests | both suites executed; JUnit XML retained |

**Could not be verified (explicit):**

| Path / item | Why |
|---|---|
| Behaviour of `58878fd` | remote-only; inspected read-only via `git show`, never executed or checked out |
| CI at `a121855` | commit is not on any remote (GitHub API → HTTP 422). It has never been built |
| `gov-drift.yml` daily cron outcome | runs against `main`, not these branches |
| Inspector identity behind the F1 report (`DESKTOP-2NLF7CP\GuardianInspector`) | attested by the report only; harness artefacts live outside the repository |
| Coverage figures (99.69 %, 95.58 %, 94.92 %) | coverage runs write into the tree; forbidden under the freeze. Also the gate itself only measures 38.1 % of executable lines |
| Terminal-dependent adapter behaviour | no MT5 connection permitted or attempted |
| `legacy/source/**` | quarantined; not read as code, not imported, not executed |

---

## 4. Tests, commands, environment, exit codes

Environment: Windows 10, PowerShell 5.1. PATH `python` is the vendor **3.13.15**, which has **no
pytest** (`ModuleNotFoundError`, exit 1) — so the root suite was run with `C:\Python311\python.exe`
(3.11.8, pytest 9.2.0), clearly labelled as a substitution. Guardian used its own venv (3.11.8).
Every run used `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`; `compileall`/`py_compile` were
avoided deliberately (they write `.pyc` into the frozen tree) and replaced by an in-memory
`ast.parse` sweep.

| # | Suite | Command (abridged) | Exit | Collected | Passed | Failed | Skipped |
|---|---|---|---:|---:|---:|---:|---:|
| A | Guardian | `.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q` | **0** | 361 | **361** | 0 | 0 |
| B | Root, as specified | `python -m pytest …` (3.13.15) | **1** | — | — | — | — | runner absent |
| B′ | Root, substitute | `C:\Python311\python.exe -m pytest -p no:cacheprovider -q` | **1** | 120 | 118 | **2** | 0 |
| C | Encoding gate | `python scripts\check_encoding.py` | **0** | — | — | — | — | `files with mojibake: 0` |
| D | Syntax sweep | `ast.parse` × 67 files (Guardian) | 0 | 67 | 67 parsed | 0 | — |

The two root failures are `tests/test_a4_pipeline.py::test_at_a4_03_ten_recorded` and
`::test_at_a4_04_verdict_never_none`, both:

```
xauusd_research.schema.SchemaError: input file not found: data\sample_300k.tsv
src\xauusd_research\schema.py:109
```

`data/` contains only `.gitkeep`, and market data is gitignored by design (project rule 4). This is
an **environmental** failure, not a regression — but the suite is **not green**, and two documents
assert or imply that it is.

Test-count reconciliation (counted three independent ways — per-file collection, `git grep` of
`def test_`, JUnit `testcase` elements): **120 today**. `vault/STATUS.md` says 34, `docs/AI_HANDOFF.md`
says 86 — both were accurate on 2026-10-25 and were never updated; neither matches the tree.

Guardian: HEAD's own `tests/conftest.py` excludes `unit/test_stageB_leakage.py` and
`unit/test_research_features.py` from collection (6 test functions, need pandas/sklearn, tied to
D-019). Pre-existing, not introduced here, and reported rather than quietly accepted.

No test was skipped, deselected, weakened or edited. `skipped=0` in both JUnit reports.

---

## 5. What is actually implemented in the ML / research layer

**It does not learn.** There is no fitted model, no persisted parameter set, no training entrypoint
and no inference path.

- Only subcommand: `run` (`cli.py:24-37`). `pyproject.toml:6` → `dependencies = []`.
- Zero occurrences of `fit`/`predict`/`train`, `sklearn`/`torch`/`numpy`/`pandas`/`joblib`/`pickle`
  in `src/`, `scripts/`, `config/`, `validation/`. No `*.pkl|joblib|pt|onnx|model` artefact outside
  the virtualenv.
- `ml_engine/regime_tree.py` calls itself a "Decision Tree … calibrated on empirical gold market
  dynamics" (`:44`) but is three hard-coded thresholds (`1.85`, `0.0015`, `-0.15`) and a chain of
  `if/elif`. Its `risk_multiplier` values (`0.0`, `1.0`, `0.4`) are constants.
- `ml_engine/feedback_loop.py` nudges `AdaptiveParameters`, which **nothing reads**: no strategy,
  backtester or CLI consumes `atr_stop_multiplier`, `min_trend_confidence`, `chop_size_reduction` or
  `lockout_in_shock`. There is no stop loss in the backtester at all (`backtest.py:66-85`).
- `meta_labeling.py` and `validation/splits.py` are real code — and dead code: imported only by tests.
  Their latent defects still matter for whoever wires them up:
  same-bar TP-before-SL priority (optimistic bias, `:41-54`); right-censored events labelled as
  losses (`:37-39`); `point_size`/horizon hard-coded instead of taken from the broker profile.
- The DSR/PBO/PSR/bootstrap statistical layer named in the charter and quoted in `DECISION_LOG.md`
  (`DSR=0.0071`, `PBO=0.729`) **has no implementation anywhere**; the project's own `docs/DELIVERY.md:17`
  says it is "not built". Those numbers are `UNVERIFIED` and should not be cited as results.
- The coverage gate that is reported as a quality metric globs only the top level
  (`scripts/quality.py:54` `glob("*.py")`), so it measures **38.1 %** of executable lines and cannot
  see `indicators/`, `ml_engine/` or `ui/` at all.

Clean findings in this layer: no look-ahead in the executable path (signal on close, fill next open,
same delay in both engines); indicators are non-repainting and unused; timezone conversion implements
EU DST with explicit refusal of the spring gap and autumn overlap; duplicate/out-of-order bars are
fatal.

---

## 6. Security and governance

### 6.1 Safety boundary — holds, verified in code

| Check | Result |
|---|---|
| LIVE mode / override | **None.** `ExecutionMode` = `DRY_RUN`, `SIMULATED`, `DEMO` (`schemas.py:23-28`); loader allows only the first two (`config/settings.py:23`), rejects `DEMO` unless approval A-05 exists (`:345-348`), and A-05 does not exist. Shipped config is `DRY_RUN`. Independently, the account gate refuses any terminal whose `trade_mode` is not `DEMO` (`:365-367`) |
| Order path | **None.** Zero `order_send`/`order_check`/`order_calc_*`/trade-request call sites; the strings appear only in tests as forbidden-name assertions and in one docstring |
| `MetaTrader5` confinement | **Holds.** Three dynamic import sites, all under `adapters/` (`mt5_readonly.py:34,59`, `mt5_market.py:77`); no static import anywhere |
| Account financial fields | **Holds.** The single `account_info()` read (`mt5_readonly.py:138`) returns `trade_mode, server, company, currency, leverage` only. Nuance: `leverage` *is* an account field read from the terminal — not one of the four forbidden ones, but worth naming |
| Secrets | **None found.** `configs/config.toml` carries a terminal path, broker/server names and risk limits. Note the environment's own output layer masks any key ending in `_token`; the masked value is the string `Spot Metals`, a symbol-path marker, not a credential (verified by `tomllib` and by character dump) |
| Network egress | **None from runtime code.** The only HTTP import is the loopback UI server, bound to `127.0.0.1`. One build-time `pip download` in `build_wheelhouse.py` |
| Destructive DDL | **Gated.** Down-migrations only, whitelisted statement types, `revert_migration` always refuses and emits SQL for a human (`db.py:819`) |
| Applied migrations edited | **None** |

### 6.2 Evidence layer

- 98 files, all tracked, none modified. **22/22 sidecars recompute exactly** (4 of them carry a BOM
  before the digest — a parser nit, not an integrity failure).
- **58 of 76 payload files have no sidecar at all** — the early Phase-2/A2 probes. Provenance gap by
  omission.
- **No evidence file pins `a121855`.** The 17 that pin a commit pin ancestors 6–21 commits back; one
  (`baseline-20261105T103857Z.txt`) pins `82ab8b56…`, which **does not exist in this repository**
  (`git cat-file` → 128).
- 54 of 98 files entered via a single *export* commit (`78cd69d`), not via the runs they describe.
- One genuine defect, remote-only: the `58878fd` copy of `d008-closure-20261122T163504Z.txt` carries a
  corrupted `packaging` hash (tail of the `iniconfig` hash spliced on) plus a BOM. The `a121855` copy
  is correct. Two different artefacts share one filename.

### 6.3 Approvals

Chain `GENESIS → A-01 → A-02 → A-03 → A-06 → A-07 → A-08` recomputes 6/6 on both `record_sha256`
and `prev_sha256`. `A-09` (one-time DEMO execution) exists only on `58878fd`, where its chain also
recomputes. Problems: `approvals/README.md` indexes only A-01…A-05 and omits A-06/A-07/A-08;
**A-03's granted scope — "local repo, no remotes" — is not satisfiable**, since the Guardian tree is
a subdirectory of a repository with a remote; and the README's A-05 wording was softened on the
local side relative to the remote.

### 6.4 CI

| Commit | Result |
|---|---|
| `58878fd` (Phase-5 branch head, PR #8) | **4/4 check-runs success** (2026-11-24T19:56Z) |
| `e48729c` (earlier PR head) | 4/4 success |
| `a121855` (audited HEAD) | **never built** — the commit is unknown to GitHub (HTTP 422). Static inspection says `ci.yml` *would* fail: it runs root pytest, and the two `test_a4_pipeline` tests need the gitignored dataset |

Governance gap: `guardian-ci.yml` installs from `requirements.lock` with neither `--require-hashes`
nor `--no-index`, so CI does not exercise the D-008 hash-pinned path at all.

### 6.5 Documentation state

The documentation is a layered record of *superseded* states, not a description of the current one.
Representative contradictions (full table in
[`evidence/docs-history-reconciliation.md`](evidence/docs-history-reconciliation.md)):

- Guardian `README.md:30-31` — "Phase 3 … in progress … Phase 4 and later are not authorized",
  while D-022 (2026-11-20) and D-024 (2026-11-21) accepted both.
- Guardian `README.md:34-35` — "the handoff snapshot and `evidence/` are authoritative": inverted;
  `HANDOFF/01` is a 2026-11-15 snapshot that predates an accepted phase.
- `PROJECT_STATE.md:15` — Phase 4b "acceptance pending (D-026)", while **the same checkout's**
  `docs/agent-log/2026-11-21-s11-inspection.md:9` records `VERDICT: PASS`, and D-027 accepts it on
  the remote.
- `PROJECT_STATE.md:200` vs `:125`: ticket `PHASE2-CLOCK-RECHECK-1` carries both a PASS and a BLOCKED
  note, while D-032 calls it OPEN. Three incompatible statuses; no decision explains it.
- Root: `vault/STATUS.md:17` claims 99.69 % coverage that its own cited file computes as 94.92 %;
  `AI_HANDOFF.md:8` says branch `main`, `:9` names a different folder, `:20` says 22 decisions (31),
  `:89` says the next step is A2.3 while the charter and `AI_MEMORY` say A2.5, and `:99` instructs
  "push to `main`".
- `DECISION_LOG.md` DEC-2026-033 records `graph.json` as 1837 nodes at `built_at_commit=1d489dde`;
  the file actually holds 2762 nodes / 5783 links with `built_at_commit=15a210a` — stale relative to
  `a121855`, which is why this audit used source search rather than the graph.

**Authority is now stated once**: Guardian state = `PROJECT_STATE.md` + `DECISIONS_LOG.md` +
`evidence/` + `approvals/`; root state = `docs/CURRENT_STATE.md` + `DECISION_LOG.md` +
`OPEN_ISSUES.md`; `HANDOFF/00,01,03` are historical. Root `AI_MEMORY/`, `docs/AI_HANDOFF.md` and
`vault/STATUS.md` are **not** authoritative for Guardian and describe a separate project.

---

## 7. Phase and gate status (verified against records, not asserted from a table)

| Gate | Status | Basis |
|---|---|---|
| Phase 1 foundation | PASS (provisional) | three audit passes, no must-fix open |
| Phase 2 market data | **ACCEPTED** (A-08, 2026-11-05) | approvals chain + `reports/` |
| Phase 3 analysis | **ACCEPTED** (D-022, 2026-11-20) | named inspector token, write-denied snapshot, ACL 146/0, junit 302/0/0 |
| Phase 4 risk | **ACCEPTED** (D-024, 2026-11-21) | inspector run on `15a210a`, six/six probes DENIED, junit 331/0/0, contract probe 31/31 |
| Phase 4b Monte Carlo | **ACCEPTED on the remote** (D-027) / "pending" locally | S11 PASS exists **in this checkout**; D-027 is not in the local log |
| D-008 offline closure | **CLOSED-CANDIDATE** | wheelhouse 8/8 hashes match on disk; lock and manifest agree; "no independent PASS" by its own text |
| Phase 5 entry (D-032) | **gate closed** (2026-11-24) | preflight 9/9, independent review `PHASE5_ENTRY_READY`; explicitly *not* an F-gate |
| **F1 firewall** | **0/10, no acceptance decision** | implementation + 408-line test exist on `58878fd` only; two BLOCK reviews, then a PASS on `e48729c`, then no decision |
| F2–F8 | **NOT STARTED** (0/100) | no implementation, no acceptance |
| PR #8 | open, unmerged | head `58878fd`, base `cc106b5` |

The F1 story in one paragraph: PR #8's head was `e48729c` when the F1 report was written; four
docs-only commits later it moved to `58878fd`, and the F1 source and test blobs are byte-identical
across that move (`firewall.py` = `0a3a8fb8…`, `test_firewall_contracts.py` = `9377100d…`), so the
inspection PASS transfers to the PR head for the code. What did **not** transfer is an acceptance
decision: the remote records "0/10, pending" and gives as its reason that the declared digest could
not be recomputed. **That reason is now false** — `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` is
present in this workspace and recomputes to exactly `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854`,
matching its sidecar. The file is **untracked**, and the sidecar was written 27 s after the report, so
this proves correspondence, not authorship. But it removes the stated barrier, which means the
withholding now needs a different, explicit reason.

---

## 8. Ranked defects and the exact remaining work

| # | Severity | Defect | Evidence | Fix |
|---|---|---|---|---|
| 1 | **Blocker** | Audited checkout is 85 commits behind the Phase-5 branch; F1/firewall absent locally | `git rev-list --count a121855..58878fd` = 85; `contracts/` has 3 files, no `firewall.py` | Human decides the branch; then re-audit **that** tree |
| 2 | **Blocker** | Root suite red (118/120, exit 1) while docs imply green | JUnit `junit-root-py311.xml`; `schema.py:109` | Restore `data/sample_300k.tsv` (or mark those 2 tests as environment-gated — a human decision, not a silent skip) |
| 3 | **Blocker** | Evidence does not pin the audited HEAD; one pin cites a non-existent commit | 17 pins, 0 = `a121855`; `82ab8b56` → exit 128 | Regenerate gate evidence at the audited commit |
| 4 | **Blocker** | F1 has no acceptance decision; the recorded reason is now false | `DECISIONS_LOG.md:517,519` @58878fd; digest `f8b8ae53…` recomputed here | Record the decision, or state a new valid reason |
| 5 | High | `PROJECT_STATE.md` contradicts an S11 PASS that exists in the same checkout | `PROJECT_STATE.md:15` vs `docs/agent-log/2026-11-21-s11-inspection.md:9` | Reconcile; D-027 is missing locally |
| 6 | High | Guardian `README`/`HANDOFF` carry inverted authority + dead phase status | `README.md:30-31,34-35` | Done for the *guidance* (banners); the underlying text still needs one authoritative rewrite at human sign-off |
| 7 | High | Risk layer is an unwired library; `RiskDecision` never constructed; `risk_decisions` never written | `sizing.py:71` fan-in = tests only; grep = 0 constructions | Either wire risk into a real producer or delete the unused contracts |
| 8 | Medium | `MarketDataError` is never defined → `NameError` on the unattached-adapter path | `adapters/mt5_market.py:115-118` | Import a real exception; add a test |
| 9 | Medium | Series-level quarantine is write-only: `quarantined_series` has no reader | `market_store.py:225-232` vs `:24` | Enforce it in read predicates, or drop the table |
| 10 | Medium | `quarantined_series`/`risk_decisions`/`symbol_snapshots` schema ahead of code | `migrations/0001_init.sql:4,32`; grep | Document as planned, or remove |
| 11 | Medium | ML naming overstates capability; labels carry three defects (in dead code) | `regime_tree.py:44`; `meta_labeling.py:37-54` | Rename, or fix labels before any wiring |
| 12 | Medium | Coverage gate measures 38.1 % of executable lines | `scripts/quality.py:54` `glob("*.py")` | `rglob` |
| 13 | Medium | Approvals README stale; A-03 scope unsatisfiable | `approvals/README.md:24-28`; no `.git` inside Guardian | Rewrite index; re-scope A-03 |
| 14 | Medium (remote) | Corrupted `packaging` hash + BOM in the `58878fd` D-008 evidence | two branches, one filename | Correct on the phase-5 branch only; never rewrite the local one |
| 15 | Low | `bench_upsert.py` missing `sys.path` bootstrap; `research_edge.py` needs absent pandas/sklearn | `scripts/bench_upsert.py:6-8`; `requirements.lock:11-18` | Fix or mark non-runnable |
| 16 | Low | `pyvenv.cfg` says `include-system-site-packages = false`; D-008 describes `--system-site-packages` | `pyvenv.cfg` | Record which is intended |
| 17 | Low | Mojibake in `PROJECT_STATE.md` (Persian text) and in `pyvenv.cfg`'s `command =` line | visible in file | Re-encode from a clean source; `check_encoding.py` only scans `*.md` |
| 18 | Low | `graphify-out/graph.json` stale (`built_at_commit=15a210a` ≠ HEAD) | graph metadata | `graphify update .` when permitted |
| 19 | Info | 6 Guardian tests excluded from collection by `conftest.py` (D-019) | `tests/conftest.py` | Owner decision |

**To reach an accept-able state (in order):** settle the branch question (1) → restore the dataset or
gate those tests (2) → regenerate evidence at the real HEAD (3) → record the F1 decision (4) →
reconcile `PROJECT_STATE` (5) → decide the fate of the risk layer (7, before any firewall: a firewall
over a stage that does not exist would repeat the exact docstring-only pattern this audit flags).

---

## 9. Protocol installation and synchronisation

### 9.1 What was installed (8 files, all documentation)

| File | Change | SHA-256 (after) |
|---|---|---|
| `AI_WORK_PROTOCOL.md` | **new** — repository identity, snapshot discipline, git rules, safety boundary, verdict vocabulary, independence conditions, stop conditions | `7f183eda36b4ddb6265345208667d142d598e135f9b7ea6c70857a4a7ea2f3c2` |
| `AGENTS.md` (root) | + rule 10 referencing the protocol | `717b52e526e5aa85fdb5fb89aecf9a85181c81680db4a950325c8cb98bb9b9ea` |
| `ایجنت/xauusd-guardian/AGENTS.md` | + "Shared protocol" and "Current-state warning" sections, incl. an explicit reconciliation of the stale "other user projects" sentence | `e0fd56dec1f1e2bfb488e85831f1000c9b97c26926d8a44cb4c544e44aee2566` |
| `ایجنت/xauusd-guardian/README.md` | + current-status banner superseding the stale Status paragraph | `eedbe675d89e70c49a4d616f61757f6d09e7c47775500a926f13537241be6aea` |
| `HANDOFF/00_READ_ME_FIRST.md` | + superseded banner (state, gate, test count, interpreter, branch sync) | `d62ec0bf2de98d58398ba41e24453f8f2314222197137ff0c53157928a25546a` |
| `HANDOFF/01_STATE_SNAPSHOT.md` | + historical-snapshot banner | `2c06aef28481088bc042efcf67b24612a94659d3a71bb52c33cebdf301f7be7c` |
| `HANDOFF/03_AGENT_PROTOCOL.md` | + partially-superseded banner (default branch, sync claim, test count) | `4859bd5418b077a18757557a57b05e7af2eef09c34c438af5203c987fdc88ee4` |
| `.gitignore` | **not mine** — pre-existing, mtime 2026-11-19 (Graphify rule) | unchanged by this audit |

No historical content was deleted anywhere: every correction is an appended or prepended banner.
The four Graphify documents (`docs/ADL.md`, `docs/AI_HANDOFF.md`, `docs/DECISION_LOG.md`,
`docs/PROJECT_CHARTER_V3.md`) are pre-existing uncommitted user work and were **not touched**.

### 9.2 Two corrections made during the audit

Worth recording because they were caught by another stream, not by the author:
the protocol originally repeated the "21 commits on the phase-5 branch" error (corrected to 85/21 as
two distinct comparisons), and the `HANDOFF/01` banner originally justified itself by claiming
`PROJECT_STATE.md` asserts authority over that snapshot — it does not; `README.md` says the reverse.
Both fixed before S1a was frozen, and the S0→S1a delta confirms nothing else moved.

### 9.3 Scope reconciliation (declared, not silent)

Workspace rule 9 requires a dual agent-log entry for every task; the audit brief's §9 lists a
narrower set of permitted changes. Resolution taken: the audit report and its evidence are the §9
deliverables, and the rule-9 entries are added as documentation-only files, declared here and
included in the post-inspection snapshot S2 rather than smuggled into S1a. `vault/STATUS.md` was
**not** updated: rule 5 triggers on a stage/status change, and no stage changed. Its staleness is
recorded as finding 6.2 instead.

### 9.4 Synchronisation — **not performed**

Nothing was committed, staged, pushed or merged. No branch was switched. Reasons: (a) the brief makes
sync conditional on an independent PASS, and the inspector returned `INDEPENDENCE_NOT_ESTABLISHED`;
(b) three unpushed local commits and 5 pre-existing uncommitted documents belong to the user;
(c) pushing to the wrong base of a divergent history is exactly the kind of irreversible act that
requires explicit human instruction. Local deliverables are complete and preserved.

---

## 10. Independent inspection

| Requirement (§11) | Result |
|---|---|
| Separate identity / context | **Partial.** Separate agent instance, fresh context, no access to the developer conversation, report or evidence folder until after sealing (`INSPECTOR_VERDICT.md` §1). Same OS account `desktop-2nlf7cp\icfixer.ir`, same host, same checkout |
| Read-only access to the frozen snapshot | **Not demonstrated.** Nothing prevented writes; the inspector *did* write (inside `inspector/` only), which proves the ACL does not deny |
| No ability to modify source/tests/config/evidence/approvals | **Not demonstrable** — capability exists; non-use is verifiable, incapability is not |
| Independently reproduced manifest hashes | **Yes.** `S1a-project` reproduced three times: 5 061 entries, `392ba239…5873`, with the serialisation file hashing to the same value, an independent file census agreeing, and 5/5 random entries re-hashed |
| Independent verification of architecture, code paths, tests, evidence | **Yes.** Firewall/order-path absence, mode whitelist, MT5 confinement, risk wiring and the absence of model fitting were all re-derived from source; both suites re-run (Guardian 361/0 exit 0; root 120/2 exit 1); 22/22 sidecars recomputed |
| Inspection of permitted documentation changes | **Yes.** Diff = 11 `.md` + `.gitignore`; mtimes place the `.gitignore` and the four Graphify documents before the audit window |
| Verdict sealed before reading developer conclusions | **Yes** — `FULL_AUDIT.md` did not exist at seal time (`Test-Path` → False) |

**Inspector verdict: `INDEPENDENCE_NOT_ESTABLISHED`** (`inspector/INSPECTOR_VERDICT.md`,
sealed 2026-11-26T13:11:49Z). Its own words: procedural independence is real but unverifiable by a
third party; claiming PASS would imply a separation it cannot prove.

The inspector also contributed two findings this report adopts: the whole-tree hash is dominated by
the virtualenv (answered by the code-surface instrument in §1.2), and S0 is not reproducible from Git
(answered in §1.2 — a dirty pre-audit tree has no commit representation; the retained manifest is the
record).

**Therefore no gate is declared accepted by this audit.** A future PASS needs an inspector with an
enforced read-only view (ACL deny or a read-only mount), an attested identity distinguishable from the
implementer's, and a snapshot whose hash it reproduces before and after.

---

## 11. Verdict and handoff

```
VERDICT: BLOCKED
INSPECTOR: INDEPENDENCE_NOT_ESTABLISHED
```

Both lines are load-bearing. The audit is blocked on facts that no amount of care in the report can
clear; and the independent inspection, though genuinely independent in procedure, cannot be offered
as an acceptance instrument.

**Final handoff**

```
HEAD      a12185544473a57e565a0efde513f7be1d92d3f9 on fix/w1-timezone-validation (dirty; NOT the Phase-5 branch)
SNAPSHOT  S1a-project 392ba239faf519356a9ed5b24b3a52ef88a76b3c5f3242180ee084fe1e3c5873 (5061 entries)
          S1a-code    a581a02cc9ebde59dcbe40b21167e2d4f726f65a101ee4ff156183f0c68f1ca9 (412 entries)
AUDIT     docs/audit/2026-11-26T122358Z/FULL_AUDIT.md
INSPECTOR INDEPENDENCE_NOT_ESTABLISHED — inspector/INSPECTOR_VERDICT.md
TESTS     Guardian 361/361 exit 0 · root 118/120 exit 1 (2 environmental: data/sample_300k.tsv absent) · encoding 0
BLOCKERS  1) checkout is 85 commits behind the Phase-5 branch; F1 absent  2) root suite red vs docs
          3) evidence does not pin the audited HEAD  4) F1 acceptance undecided, stated reason now false
SYNC      not performed — awaits human authorization; 3 unpushed local commits + 5 user-owned dirty docs preserved
NEXT      human decision on the branch, then: restore dataset -> regenerate evidence at the real HEAD ->
          record the F1 decision -> reconcile PROJECT_STATE -> decide the risk layer before any firewall
```

**Stop.** No F2 work, no phase acceptance, no development was started, and nothing here authorizes
subsequent work.

---

### Appendix A — evidence index (`docs/audit/2026-11-26T122358Z/evidence/`)

| File | Contents | SHA-256 |
|---|---|---|
| `manifest.py`, `filter_manifest.py`, `compare_manifest.py`, `source_surface.py`, `append_md.py`, `replace_md.py` | snapshot instruments (read before use; stress-tested by the inspector) | see `EVIDENCE.sha256` |
| `S0_manifest.txt` / `S1a_manifest.txt` / `S*_code_surface.txt` | canonical manifests (path, type, size, sha256 per file) | as listed in §1.2 |
| `S0_to_S1a_code_delta.txt` etc. | delta proofs at each scope | — |
| `guardian-architecture.md` | 25-module table, import graph, 10-stage trace, safety matrix, 9 defects | `1880f32b…` |
| `research-ml-audit.md` | chain trace, ML verdict, label defects, test census, claim table | `8739e806…` |
| `docs-history-reconciliation.md` | 42-row document→claim→reality table, D-chain, authority map | `7ec390f1…` |
| `governance-evidence-audit.md` | 98-file evidence inventory, 22 sidecars, approvals, CI, git reconciliation | `772631a4…` |
| `test-execution.md` + `.log` + `junit-*.xml` | commands, interpreters, exit codes, JUnit counts | `f9d77432…` / `53693a4e…` |
| `S0_git.json` | identity/status record at capture time | `799b4a8a…` |

### Appendix B — commands used (representative, all read-only)

```powershell
git rev-parse --show-toplevel; git remote -v; git rev-parse --abbrev-ref HEAD; git rev-parse HEAD
git status --porcelain=v1
git branch -vv; git ls-remote --heads origin
git merge-base 58878fd a121855                 # 8a33cdd
git rev-list --count a121855..58878fd          # 85
git rev-list --left-right --count origin/fix/w1-timezone-validation...HEAD   # 21  3
git diff --stat 58878fd a121855                # 45 files, +311 -2118
git cat-file -e 82ab8b56…                      # exit 128 — absent
python docs\audit\2026-11-26T122358Z\evidence\manifest.py --root . --exclude docs/audit/2026-11-26T122358Z
python docs\audit\2026-11-26T122358Z\evidence\source_surface.py --in <manifest>
$env:PYTHONDONTWRITEBYTECODE='1'
ایجنت\xauusd-guardian\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q
C:\Python311\python.exe -m pytest -p no:cacheprovider -q
python scripts\check_encoding.py
```
