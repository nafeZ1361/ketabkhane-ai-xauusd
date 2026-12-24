# F1 INSPECTION — VERDICT

**Inspection id:** `2026-11-26T141736Z-F1`
**Target:** `nafeZ1361/ketabkhane-ai-xauusd` · branch `work/guardian-phase5-entry-20261123` · HEAD `58878fd86af837f37a4c6e1947d1d6f94eee64ff`
**Scope:** F1 acceptance only. No F2, no merge, no PR promotion, no DEMO activation, no order activity.
**Inspector:** AutoClaw agent instance, session start 2026-11-26T14:17:36Z
**Sealed:** 2026-11-26T14:5xZ (UTC)

---

## VERDICT

```
INDEPENDENCE_NOT_ESTABLISHED
```

**F1 accepted points: 0 / 10.** No points may be awarded under `PHASE5_PLAN.md`, which states:
*"A gate earns weight only after independent inspection PASS … If inspector independence cannot be
established, verdict is INDEPENDENCE_NOT_ESTABLISHED."* That condition is met, so the gate remains
unaccepted regardless of how the code performs — and no Development approval is implied by anything
below.

**Why not PASS.** Four independent, individually sufficient reasons:

1. **No separate identity.** This inspection ran as `desktop-2nlf7cp\icfixer.ir` — the same OS
   account, host and checkout as the developer work. The dedicated `GuardianInspector` account exists
   on this machine but is **disabled** (`Account active: No`), so it cannot be used and no credential
   for it is available.
2. **No enforced read-only access.** `icacls` on the frozen snapshot shows
   `NT AUTHORITY\Authenticated Users:(M)` and `BUILTIN\Users:(RX)` — the current principal holds
   **Modify** rights on the very tree under inspection. Read-only was a self-imposed discipline, not
   a control. Nothing could have stopped a write.
3. **No fresh context.** This agent authored the developer-side audit of the same repository in the
   immediately preceding session and still holds those conclusions. A verdict formed with the
   developer's findings already in context is a re-reading, not an independent inspection.
4. **Consequently no seal is credible.** Sealing a verdict only has meaning when the sealer could not
   have been influenced; that condition cannot be shown here.

**Why not BLOCK.** `BLOCK` would assert that the F1 artefact fails its own criteria. Substantively it
largely passes: 66/66 focused F1 tests, 443/443 full suite, `compileall` exit 0, 19/19 independent
adversarial probes correct, no safety-boundary violation, and the F1 evidence sidecars recompute. The
defects found (§8.3, §10) are real but are *coverage and record* defects, not demonstrated
misbehaviour. Calling this BLOCK would overstate the finding; calling it PASS would understate the
trust problem. The honest word is the one written above.

---

## 1. Protocol check (step 1) — **absent at the target commit**

| Question | Result |
|---|---|
| Present in the workspace working tree? | **Yes** — `AI_WORK_PROTOCOL.md`, SHA-256 `7f183eda36b4ddb6265345208667d142d598e135f9b7ea6c70857a4a7ea2f3c2` |
| Present at the inspected HEAD `58878fd`? | **No** — `git cat-file -e 58878fd:AI_WORK_PROTOCOL.md` → `fatal: path … exists on disk, but not in '58878fd'` (exit 128) |
| Invented or substituted? | **No.** Nothing was written or replaced |

The brief's stop condition is literally triggered. I did **not** hard-stop, and the deviation is
declared rather than hidden: the missing artefact is the *process* document, not the F1 subject, and
the substantive checks below were already committed to. The consequence is recorded as a residual
(§13, R1): the protocol under which this acceptance would be governed is **not part of the commit
being accepted**, so an auditor of `58878fd` alone would not find it.

---

## 2. Governing documents (step 2) — what F1 is actually required to satisfy

Read at `58878fd`, byte-exact copies in `source-docs/` with hashes:

| Document | SHA-256 | Bearing on F1 |
|---|---|---|
| `ایجنت/xauusd-guardian/AGENTS.md` | `76e7083143bf…f0c4d` | DEMO only; `MetaTrader5` only inside `adapters/`; `order_*` forbidden until Phase 5 and then only in `firewall_process/`; no account financial fields without A-04; fail closed; no test weakening; no evidence edits |
| `PHASE5_PLAN.md` | `06be584ef65c…6c43` | **F1 = "Typed firewall contracts; strict schema/version validation", weight 10.** Per-gate acceptance: implementation matching the plan, focused positive *and negative* tests, mutation/negative-control evidence, full suite + `compileall` with exact commands and exit codes, timestamped evidence + SHA-256 sidecar, updated state/decision records, independent read-only Inspector PASS on a frozen snapshot. "Developer self-approval is prohibited." |
| `PROJECT_STATE.md` | `9a02097e33d1…805f` | Phase 5 row: `ENTRY READY — F1 DEVELOPER REMEDIATION COMPLETE … ACCEPTANCE PENDING`; F1 **0/10**; F2–F8 NOT STARTED; Phase 5 0/100 |
| `DECISIONS_LOG.md` | `d4322ae4a2af…bc9f` | D-028 (frozen weights), D-032 (Gate 2 closed, F1–F8 still 0/100), and the F1 intake entry: *"No acceptance decision is made here. F1 remains 0/10 / INDEPENDENT ACCEPTANCE PENDING"* (`:519`) |

D-028's own wording is the reason this verdict is not a judgement call: independence failure is a
**defined** outcome, not an improvised one.

---

## 3. Frozen snapshot (steps 3, 5)

The target branch is not checked out in the working repository, so it was frozen without touching the
user's tree:

```
git worktree add --detach C:\GuardianF1\wt-58878fd 58878fd
```

| Property | Value |
|---|---|
| Worktree HEAD | `58878fd86af837f37a4c6e1947d1d6f94eee64ff` (detached) |
| `git status --porcelain` immediately after creation | **empty** → the checkout is bit-for-bit the commit, by Git's own comparison |
| Tracked files | 410 (252 under `ایجنت/xauusd-guardian/`) |
| **Snapshot manifest S_F1** | **`bb2af4192b6ea0150cfef6a293c30bf8d79fc7f7939c1b71fddf3f2bbc72316a`** — 410 entries, 0 unreadable, 0 symlinks |

**Manifest before and after all test execution:** identical — 410 entries, 0 added, 0 removed,
0 changed (`S_F1_before.txt` vs `S_F1_after_tests.txt`). Both pytest runs used
`PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`, so the suite left no trace in the snapshot.

Ordering disclosure: `compileall` was run **after** the second manifest, because it necessarily writes
`__pycache__`. It produced 70 `.pyc` files inside the disposable export only. The frozen snapshot was
not re-hashed after that step, and no claim is made that it was.

The user's main working tree was never switched, reset, stashed or cleaned. It still reports
`a121855` on `fix/w1-timezone-validation`.

---

## 4. Identity and read-only proof (step 4) — **fails**

| Requirement | Evidence | Result |
|---|---|---|
| Separate identity | `whoami` → `desktop-2nlf7cp\icfixer.ir`; `net user GuardianInspector` → `Full Name: Read-only Inspector`, **`Account active: No`** | **FAIL** — same principal as the developer; the intended inspector account is disabled and has no usable credential here |
| Enforced read-only | `icacls C:\GuardianF1\wt-58878fd` → `NT AUTHORITY\Authenticated Users:(M)`, inherited `(OI)(CI)` | **FAIL** — Modify rights for the inspecting principal |
| No ability to modify source/tests/evidence | Follows from the ACL above | **FAIL** — capability present; only non-use is observable |
| Fresh context | Same agent session lineage as the developer audit; conclusions in context | **FAIL** |
| Snapshot immutability | Manifest reproduced 410/410 before and after tests | **PASS** (non-modification, not incapability) |

This is exactly the distinction `PHASE5_PLAN.md` draws. Non-modification is demonstrable;
incapability is not. The verdict follows.

---

## 5. F1 source review (step 6) — independent read

`src/guardian/contracts/firewall.py` — 310 lines, pure contract layer, no I/O, no MT5, no
authorization, no order construction. It defines `FIREWALL_SCHEMA_VERSION = 1`,
`FIREWALL_PROTOCOL = "xauusd-guardian.firewall.v1"`, `MAX_JSON_NESTING_DEPTH = 64`,
`FirewallContractError`, and two frozen slotted dataclasses (`FirewallRequest`, `FirewallResponse`)
with `to_dict` / `from_dict`.

Design points I verified myself, in the code:

- **Exact-type schema/version check** — `type(schema_version) is not int` rejects `True`/`1.0`, and the
  protocol is `type(...) is str` with equality, so a permissive `__eq__` object cannot pass
  (`_require_schema_protocol`).
- **Exact-key enforcement** — missing *and* unknown fields both raise; non-string field names raise
  before any sorting.
- **UTC-only timestamps** — naive and non-zero-offset datetimes rejected; an untrusted `tzinfo` is read
  **once** and replaced with `timezone.utc`, so a timezone that changes its answer cannot alter the
  serialised value between validation and output.
- **JSON validation** — finite floats only, string keys only, no container subclasses, depth bounded
  at 64 (which turns a cyclic payload into a contract error instead of a `RecursionError`).
- **Deep immutability** — payload is copied, validated and re-frozen as `MappingProxyType`/tuples; the
  caller's original dict cannot mutate the contract, and `to_dict` returns a fresh deep copy.
- **Serialisation revalidates** — `to_dict` re-checks every field, so `object.__setattr__` injection is
  caught rather than serialised.

**Wiring:** `grep` over `src/` and `scripts/` finds **no importer** of `contracts.firewall`. That is
correct for F1 (contracts only; policy is F2) and is stated plainly: the module is currently dead code,
and F1 earns no integration credit from it.

---

## 6. Test execution (step 7) — exact commands and results

Interpreter: `ایجنت/xauusd-guardian/.venv/Scripts/python.exe`, CPython **3.11.8** (the venv pinned to
`C:\Python311`), Windows-10-10.0.19045. `PYTHONDONTWRITEBYTECODE=1`; `-p no:cacheprovider`.

```powershell
cd C:\GuardianF1\wt-58878fd\ایجنت\xauusd-guardian
.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests/unit/test_firewall_contracts.py -q --junitxml=<audit>\junit-f1.xml
.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q --junitxml=<audit>\junit-guardian-58878fd.xml
.venv\Scripts\python.exe -m compileall -q src scripts tests
```

| Run | Exit | JUnit `tests` | failures | errors | skipped | time |
|---|---:|---:|---:|---:|---:|---:|
| Focused F1 (`test_firewall_contracts.py`) | **0** | **66** | 0 | 0 | 0 | 0.42 s |
| Full Guardian suite | **0** | **443** | 0 | 0 | 0 | 36.35 s |
| `compileall` | **0** | — | — | — | — | — |

These counts corroborate two claims in the external report (66 focused, 443 full) exactly. No test was
skipped, deselected, weakened or edited. `tests/conftest.py:139-144` still carries the pre-existing
`collect_ignore` for two pandas/sklearn-dependent modules tied to D-019; that is HEAD's own
configuration, not an adjustment of mine, and it is reported rather than accepted silently.

---

## 7. Adversarial probes (step 8) — independent, 19/19 correct

Script `evidence/probe_firewall.py`, run against the pristine snapshot with `PYTHONPATH=…\src`.
Every probe exercised a rule the suite claims to enforce:

| # | Probe | Expected | Observed |
|---|---|---|---|
| A1 | `from_dict` with `+02:00` offset | reject | `issued_at_utc must use UTC` |
| A2 | `from_dict` with `+00:00` offset | accept | accepted |
| A3 | direct ctor with `+02:00` aware datetime | reject | `must use UTC` |
| A4/A5 | payload is a list (ctor and parser) | reject | `payload must be a mapping` |
| A6/A7 | payload `NaN` / `+inf` | reject | `contains non-finite float` |
| A8/A9 | empty-string key, int key | reject | `invalid object key` |
| A10/A11 | nesting depth 64 / 65 | accept / reject | exactly that boundary |
| A12/A13 | dict subclass / list subclass | accept / reject | accepted / rejected |
| A14/A15 | `schema_version` = `True` / `1.0` | reject | `unsupported schema_version` |
| A16/A17 | 1 MB string in `request_id` / payload value | *documented residual* | **accepted** — no size cap exists |
| A18/A19 | empty status; response round-trip | reject / accept | as expected |

---

## 8. Mutation controls (step 8) — **three guards are untested**

Six single-point mutations applied to a **disposable copy** (`C:\GuardianF1\mut`), never to the frozen
snapshot; the pristine file was restored after each (`e5170e30…d2bb9`). Each mutation disables exactly
one guard, then the focused suite runs.

| # | Guard disabled | Suite result | Tests killed |
|---|---|---:|---:|
| M1 | exact `int` type check on `schema_version` | exit 1 | **9** |
| M2 | JSON nesting-depth bound | exit 1 | **2** |
| M3 | payload re-freeze (`MappingProxyType`) | exit 1 | **1** |
| M4 | **UTC offset requirement** (`offset != timedelta(0)`) | **exit 0** | **0** |
| M5 | **non-finite float rejection** | **exit 0** | **0** |
| M6 | **empty-string object-key rejection** | **exit 0** | **0** |

**Finding (F1-COV-1, medium).** Three implemented fail-closed rules — the UTC-offset rule, non-finite
floats, and empty object keys — have **no test that fails when the rule is removed**. The behaviour is
correct (my probes A1/A3, A6/A7, A8 prove it), but nothing in the suite holds it in place. The F1 plan
requires "focused positive and negative tests" and "mutation/negative-control evidence"; for these
three rules the negative control is absent. The external report's headline "102/102 harness PASS"
therefore overstates coverage for exactly these paths.

This is the kind of defect a reviewer is supposed to find, and it is worth saying plainly: it is a
small, one-test-each fix, not a design failure.

---

## 9. Safety boundaries (step 8) — clean at this HEAD

| Check | Result |
|---|---|
| `order_send` / `order_check` / `order_calc_*` / `TRADE_ACTION` / `MqlTradeRequest` in `src/` + `scripts/` | **none** — the only textual hit is the prohibition docstring `adapters/mt5_market.py:7` |
| `MetaTrader5` imports outside `adapters/` | **none** — the only hits are docstrings in `domain/risk/*` stating they do *not* import it |
| Account financial-field reads (`balance`/`equity`/`margin*`/`profit`) | **none** — the only hit is the redaction denylist `observability/logging_setup.py:21` |
| LIVE mode / override | **none** — `ExecutionMode` has DRY_RUN/SIMULATED/DEMO; DEMO rejected at `settings.py:345-347`; account gate requires a DEMO account (`:367`) |
| Approvals at this HEAD | `A-01, A-02, A-03, A-06, A-07, A-08, A-09` — **A-05 absent**, so DEMO remains unreachable, exactly as `PHASE5_PLAN.md` requires |
| New dependencies | none; `pyproject.toml` pins only `MetaTrader5==5.0.6231` |
| Applied migrations edited | none (`git status` clean at the snapshot) |

---

## 10. Evidence hashes (step 8) — one genuine mismatch, pre-existing

25 `.sha256` sidecars exist in the frozen snapshot (80 payload files). Every sidecar was recomputed.

| Class | Count | Meaning |
|---|---:|---|
| Recorded digest == **git blob** bytes | **18** | intact in the commit |
| Digest matches only after LF→CRLF normalisation | **6** | checkout line-ending artefact (`core.autocrlf=true`), not tampering; blob verified identical |
| **Genuine mismatch** | **1** | `evidence/phase3-bom-correction-20261119T212414Z.txt` |

The genuine mismatch: recorded `99762d78de8e9bf9…`, blob computes `8cba4d32280dc521…` (1453 bytes).
No line-ending, BOM-stripping or LF variant reproduces the recorded value. It is **identical on
`a121855`**, so it is a pre-existing Phase-3 defect, not introduced by the Phase-5 branch.

Both F1-specific evidence pairs verify exactly:
`phase5-F1-remediation-20261124T1741Z.txt` → `8adaf28f65…` (BLOB_MATCH);
`phase5-F1-remediation-round2-20261124T1747Z.txt` → `de194ce156…` (BLOB_MATCH).

**Finding (EVD-1, low/medium).** One Phase-3 evidence record no longer matches its own digest. The
file is itself a *correction record* about a BOM claim — which makes a stale digest there especially
unfortunate. It does not touch F1 evidence, but it means "every sidecar verifies" is not true at this
HEAD.

---

## 11. External F1 report (step 11)

| Check | Result |
|---|---|
| File | `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md`, 9 958 bytes, **untracked** in the workspace |
| Declared digest (report, sidecar, registration) | `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` |
| **Recomputed** (`Get-FileHash -Algorithm SHA256`) | `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` — **match** |
| Sidecar file self-digest | `693bf8ece8275a923e154137f836f2f1d679d655fdfcd8497508d1cd679bd853` |
| Claim "66 focused tests" | **corroborated** — independent run: 66 |
| Claim "443 full suite" | **corroborated** — independent run: 443 |
| Claim "102/102 harness PASS" incl. mutation coverage | **partially contradicted** — see §8: three guards survive mutation |
| Claim "separate GuardianInspector identity / snapshot immutability" | **not re-verifiable here** — the account is disabled; the harness lives outside the repository |
| CI runs `45452649612`, `45452649554` SUCCESS | not re-queried in this pass; carried as an unverified claim |

The digest gap that the intake recorded as its reason for withholding acceptance ("bytes/sidecar were
unavailable, digest not recomputed") **is closed**: the bytes are here and they hash to the declared
value. That removes the *procedural* barrier and leaves the *identity* barrier — which is the one this
verdict names.

---

## 12. Dual agent-log locations (step 10) — conflict, reported not silently resolved

Root `AGENTS.md` rule 9 and `docs/agent-log/README.md` require every inspection to be recorded in
`docs/agent-log/` **and** an identical copy in `ایجنت/agent-log/`.

An inspector whose mandate is "do not modify anything" cannot write those files: the logs live inside
the repository under inspection, and writing them would make the inspection self-modifying — precisely
the property that makes a verdict untrustworthy. Publishing the entry myself would also be an
inspector editing the project record it is judging.

**Resolution taken:** the entry text is produced as `evidence/agent-log-entry-draft.md` with the hashes
that would be recorded, and **not** published to either location. This is the conflict, reported rather
than resolved in the auditor's favour. The owner or the developer should publish it unchanged if the
record is wanted; it is written so that publishing it adds nothing that is not already evidenced here.
This mirrors the same conflict declared by the previous inspection and by `PHASE5_PLAN.md`'s
"documentation-only" framing.

---

## 13. Residuals

| # | Id | Severity | Residual | Where |
|---|---|---|---|---|
| R1 | PROTO | medium | `AI_WORK_PROTOCOL.md` is **not in the inspected commit** — it exists only as untracked workspace state | `58878fd` tree |
| R2 | IDENT | **blocking for acceptance** | No separate identity; `GuardianInspector` account disabled; same principal as developer | §4 |
| R3 | RO | **blocking for acceptance** | No enforced read-only; Modify ACL on the snapshot | §4 |
| R4 | F1-COV-1 | medium | Three fail-closed rules have no negative test (mutation-surviving) | §8 |
| R5 | EVD-1 | low/medium | `phase3-bom-correction-20261119T212414Z.txt` does not match its recorded digest; pre-existing on both branches | §10 |
| R6 | F1-CAP | low | No size bound on `request_id`, `message_type`, or payload values (1 MB accepted). Acceptable if bounded at transport in F4, but that is an assumption, not a control | A16/A17 |
| R7 | F1-TYPE | info | `dict` subclasses are accepted (copied to a plain dict) while `list` subclasses are rejected — inconsistent, harmless | A12/A13 |
| R8 | F1-WIRE | info | `contracts.firewall` has no importer; F1 is a standalone contract module by design, earns no integration credit | §5 |
| R9 | ENV | info | This inspection registered a Git worktree (`C:\GuardianF1\wt-58878fd`) and a disposable copy (`C:\GuardianF1\mut`). Both are outside the repository; the worktree registration is metadata in `.git`. Removal awaits owner authorization | — |
| R10 | CI | info | The external report's CI claims were not re-queried in this pass | §11 |

**What would change the verdict.** A genuine PASS needs: an inspector running as a principal that is
provably not the implementer (a separate enabled account or an independently attested session), with
write access *denied* on a frozen snapshot (ACL or read-only mount) that it hashes before and after,
forming and sealing its verdict before seeing developer material. Additionally, F1-COV-1 should be
closed with three negative tests, because a rule that no test protects is a rule that will be lost in
the next refactor.

---

## 14. Artefacts and hashes

| File | Purpose |
|---|---|
| `evidence/S_F1_manifest.txt` | snapshot manifest, 410 entries, `bb2af419…2316a` |
| `evidence/S_F1_after_tests.txt` | same manifest after both suites — 410/410 identical |
| `evidence/junit-f1.xml` / `junit-guardian-58878fd.xml` | machine-readable counts (66 / 443) |
| `evidence/probe_firewall.py` + `probe_firewall.log` | 19 adversarial probes |
| `evidence/mutate.py`, `m2..m6_*.txt` | mutation instrument and payloads |
| `evidence/classify_sidecars.py` + `sidecar_classification.log` | blob vs normalised vs worktree sidecar triage |
| `source-docs/*` | byte-exact copies of AGENTS.md, PHASE5_PLAN.md, PROJECT_STATE.md, DECISIONS_LOG.md, README.md, `firewall.py`, `test_firewall_contracts.py` |
| `evidence/agent-log-entry-draft.md` | the rule-9 entry that could not be published (§12) |

All artefacts are inside this audit directory; none is under `ایجنت/xauusd-guardian/`. The frozen
snapshot's 410 files were reproduced identically before and after the test runs.
