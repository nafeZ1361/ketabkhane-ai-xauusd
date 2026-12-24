# Phase 5 F1 — Remediation, Candidate Freeze and Gate Verdict

**Report id:** `PHASE5-F1-REMEDIATION-AND-GATE-20261126`
**Date:** 2026-11-26 (UTC), Asia/Tehran same day
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Developer:** AutoClaw Developer session — `desktop-2nlf7cp\icfixer.ir`, Medium integrity, non-elevated
**Target:** `58878fd86af837f37a4c6e1947d1d6f94eee64ff` = `refs/pull/8/head` = `work/guardian-phase5-entry-20261123`
**Frozen candidate:** detached worktree `C:\GuardianF1\cand-f1cov-20261126`, snapshot
`80ef41b0e1ec011ad7153215c788c63f02f4b041b347b0ad2966eb932d6318a0` (410 entries)
**Evidence:** `docs/audit/2026-11-26T1455Z-f1-remediation/` (digests in `EVIDENCE.sha256`)

---

## 1. Verdict

| Item | Result |
|---|---|
| F1 gate | **`INDEPENDENCE_NOT_ESTABLISHED`** |
| F1 accepted points | **0 / 10** |
| Phase 5 completion | **0 / 100** (weights F1 10, F2 12, F3 12, F4 15, F5 15, F6 15, F7 13, F8 8) |
| Developer remediation | Complete; every local check green |
| F2–F8 | **Not started** — `PHASE5_PLAN.md` forbids dependent phases before prerequisite acceptance |

The gate is not blocked by the code. It is blocked by the absence of an independent inspecting
principal, which `PHASE5_PLAN.md` and D-028 define as a zero-credit outcome rather than an error to be
worked around. I did not manufacture the missing independence, did not issue myself a PASS, and did not
advance to F2.

---

## 2. Baseline actually verified (not assumed)

| Item | Verified value |
|---|---|
| Git root | `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` |
| Remote | `origin` = `https://github.com/nafeZ1361/ketabkhane-ai-xauusd.git` |
| Checked-out branch / HEAD | `fix/w1-timezone-validation` / `a12185544473a57e565a0efde513f7be1d92d3f9` |
| Working tree at start | 11 modified, 28 untracked — user work, untouched |
| `refs/pull/8/head` | `58878fd…` (confirmed by `git ls-remote`, not by documentation) |
| F1 code commit inside that history | `b546d402b3768ce7901723e4c2238ac21506e802` |
| `src/guardian/contracts/firewall.py` in the local checkout | **absent** — the checkout is 85 commits behind the phase-5 branch |

Consequence retained throughout: the locally checked-out tree is **not** the phase-5 state, and
`58878fd` is not the same object as `a121855`. No acceptance is transferred between them.

The immediately preceding inspection (`docs/audit/2026-11-26T141736Z/`, same day) had already reached
`INDEPENDENCE_NOT_ESTABLISHED` on this same commit, with substantive F1 results largely green. This
session treats that as a finding to close, not as a verdict to inherit.

---

## 3. Findings disposition

| Id | Finding | Disposition | Basis |
|---|---|---|---|
| **F1-COV-1** | M4 (UTC offset), M5 (non-finite floats), M6 (empty object keys) had no test that fails when the guard is removed | **CLOSED** | Three negative tests added; all three mutants now die (M4 1, M5 3, M6 2 killed); guards restored byte-exactly |
| **EVD-1** | `evidence/phase3-bom-correction-20261119T212414Z.txt` does not match its recorded digest | **RECONCILED — not corruption** | Recorded digest pins the 1,454-byte working-tree bytes; the commit stores 1,453 LF bytes. One byte, final EOL. Identical blob on both commits. No file rewritten |
| **PROTO (R1)** | `AI_WORK_PROTOCOL.md` is not in the inspected commit | **OPEN** | `git cat-file -e 58878fd:AI_WORK_PROTOCOL.md` → exit 128. Workspace copy `7f183eda…f3c2` unchanged. Committing it needs authority I do not hold |
| **R2 IDENT** | No separate inspector identity | **OPEN — blocking** | Same principal as the implementer; `GuardianInspector` disabled |
| **R3 READ-ONLY** | No enforced read-only on the snapshot | **OPEN — blocking** | `Authenticated Users:(M)` inherited; a write-open probe on an existing file and a create-new probe both returned **ALLOWED** (probe file removed; candidate hash unchanged) |
| **R6 F1-CAP** | No size bound on `request_id`, `message_type`, payload values | Disclosed, non-blocking | 1 MB accepted; must be bounded at transport in F4 |
| **R7 F1-TYPE** | `dict` subclasses accepted, `list` subclasses rejected | Disclosed, info | Inconsistent, harmless |
| **R8 F1-WIRE** | `contracts.firewall` has no importer | Disclosed, info | Correct for F1; earns no integration credit |

---

## 4. Mutation coverage — resolving the 4/6 versus 3/6 question

Both rows below were produced **by the same instrument**, on the same production module
(`firewall.py`, `e5170e30…d2bb9`, unchanged throughout), differing only in which test file was present.
Each mutant disables exactly one guard; the focused file runs; the module is then restored and its
SHA-256 re-verified (`restored=True` in all twelve cases).

| Mutant | Guard disabled | Pristine `58878fd` tests (66) | Remediated candidate tests (72) |
|---|---|---:|---:|
| M1 | exact `int` type check on `schema_version` | 9 killed | 9 killed |
| M2 | JSON nesting-depth bound | 2 killed | 2 killed |
| M3 | payload re-freeze to `MappingProxyType` | 1 killed | 1 killed |
| M4 | UTC-offset requirement | **0 killed** (exit 0) | **1 killed** |
| M5 | non-finite float rejection | **0 killed** (exit 0) | **3 killed** |
| M6 | empty object-key rejection | **0 killed** (exit 0) | **2 killed** |
| | **total** | **3 / 6** | **6 / 6 — unkilled 0** |

**Reconciliation.** A search of the repository, both audit directories and every agent log for
`4/6`, `4 of 6` or `four of six` returns no mutation-coverage record. The only reproducible figures are
**3/6 killed before remediation** and **6/6 after**, each with raw pytest output preserved
(`mutation-results-pristine.json`, `mutation-results.json`, and the per-mutant `*.pytest.log` files).
The `4/6` figure is therefore **retired as unsupported** rather than reconciled by adjusting evidence.
This also corrects the external report's implied coverage claim: its "102/102 harness PASS" did not
cover these three rules, exactly as the prior inspection found.

Wrong-reason control: all seven newly rejected inputs are rejected **by the guard under test**, with
the guard's own message — `issued_at_utc must use UTC` (constructor and parser paths),
`payload.level contains non-finite float` (nan, inf, -inf),
`payload…contains an invalid object key` (top-level and nested). A test that passed for an incidental
reason would have shown up here.

---

## 5. Frozen candidate

| Property | Value |
|---|---|
| Commit | `58878fd86af837f37a4c6e1947d1d6f94eee64ff`, detached |
| Worktree | `C:\GuardianF1\cand-f1cov-20261126` |
| `git status --porcelain` | one line: `M ایجنت/xauusd-guardian/tests/unit/test_firewall_contracts.py` |
| Files in snapshot | 410 |
| Manifest | `80ef41b0e1ec011ad7153215c788c63f02f4b041b347b0ad2966eb932d6318a0` |
| Manifest before == after verification | **yes**, identical (`cand-freeze-before.files.sha256` = `cand-freeze-after.files.sha256`) |
| Production module | **unchanged**: `e5170e30…d2bb9` |
| Test file (worktree form) | `b00585cd…809a`, 14,356 B (pristine blob `9377100d…dc08`, 12,832 B) |
| Patch for the owner | `evidence/candidate.patch`, `49c54730…89be`, 3,378 B |

The manifest instrument was validated before use: run over a `__pycache__`-free reconstruction of the
pristine worktree it reproduces the prior independent audit's published digest
`bb2af4192b6ea0150cfef6a293c30bf8d79fc7f7939c1b71fddf3f2bbc72316a` byte-exactly (410 entries, 51,249 B).
A first, self-invented manifest convention was discarded for that reason and its two output files are
marked superseded in `evidence/README.md`.

**This candidate is not a commit.** It is a frozen worktree plus a patch, because commit authority was
not granted and cannot be inferred from acceptance-pending work. No history was rewritten, no branch was
switched, and the user's working tree was never touched.

---

## 6. Verification actually executed

| Check | Command (venv CPython 3.11.8, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`) | Result |
|---|---|---|
| Focused F1 | `python -m pytest -o addopts= -q tests/unit/test_firewall_contracts.py` | exit **0**, **72 passed**, 0 failed |
| Full Guardian suite | `python -m pytest -o addopts= -q` | exit **0**, **449 passed**, 0 failed |
| Syntax gate | `python -m compileall -q src scripts tests` (disposable copy) | exit **0** |
| Mutation sweep | `harness/mutate_f1.py` × 2 sources | **3/6 → 6/6**, all restorations hash-verified |
| Wrong-reason probe | 7 rejected inputs, messages asserted | **7/7** correct guard message |

No test was skipped, deselected, weakened or edited to obtain green. The pre-existing `collect_ignore`
for two pandas/sklearn modules (D-019) is HEAD's own configuration and is unchanged.

---

## 7. Evidence integrity of the external F1 report

Recomputed independently of any earlier statement:

| Claim | Recomputed |
|---|---|
| Report bytes, 9,958 B | `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` — **matches** its sidecar and the intake record |
| 9 files in `C:\GuardianVerify\f1-e48729c-final\review` | **9 / 9 match** the report's §7 table |
| 2 extra §7 rows outside that directory | **2 / 2 match** |
| `manifest-before.txt` vs `manifest-after.txt` | byte-identical, 47,479 B, 409 entries each |
| `pytest-f1.log` / `pytest-full.log` | `66 passed in 0.59s` / `443 passed in 88.00s` — counts corroborated |
| `review-result.json` | `"review_verdict": "PASS"`, f1 = 66, full = 443, `compileall_exit = 0`, findings empty |

So the *procedural* reason the intake originally withheld acceptance — bytes and sidecar unavailable,
digest not recomputable — **is now closed**. The *identity* barrier is not, and remains the sole
blocking reason for 0/10. Byte identity also cannot authenticate the claimed token: it proves the
artifacts are intact, not that a separate principal produced them.

---

## 8. Phase 3 BOM digest — reconciled without rewriting history

| Item | Value |
|---|---|
| Recorded in sidecar (and by the recovery pass) | `99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388` |
| Git blob at `58878fd` and at `a121855` | `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8`, 1,453 B, LF, with UTF-8 BOM |
| Blob object id, both commits | `ab2593df…d146` — identical; inherited from `87084eb` (2026-11-21) |
| Variant that reproduces the recorded digest | exactly one: the **1,454-byte on-disk form**, where only the final LF is CRLF |

Root cause: the file was written with a trailing CRLF; Git stores LF; `core.autocrlf=true` strips that
single CR on check-in, so `git status` stays clean while the two digests describe two different byte
strings. **One byte, not corruption, and not introduced by the phase-5 branch.**

Disposition: the historical file and its sidecar are untouched. The reconciliation is a new record
(`evidence/phase3-bom-reconciliation.md`). Recommended forward control, not applied retroactively:
generate evidence sidecars from committed bytes, and record the byte-representation convention (the
existing D-4 residual) so a sidecar and a blob can never disagree by a line ending again.

---

## 9. Dual agent-log requirement — resolved

Rule 9 demands every inspection be logged in `docs/agent-log/` **and** `ایجنت/agent-log/`. A read-only
inspector cannot satisfy that without writing into the tree it judges. Resolution:

1. The inspector's sealed draft is published **verbatim** to both locations as
   `2026-11-26-f1-inspection-58878fd.md`, under a clearly marked Developer publication banner that
   explains why the Developer, not the inspector, wrote the file, and that its "not published" note
   describes sealing time. Body verification: 0 of 41 draft lines missing.
2. The Developer entry `2026-11-26-f1-cov-remediation.md` is written to both locations.
3. Both pairs are **byte-identical**; hashes are in `EVIDENCE.sha256`.

No older entry was rewritten. No verdict is recorded without its evidence.

---

## 10. Independence — the blocking facts, and the exact capability that unblocks them

| Requirement (`PHASE5_PLAN.md`, `AI_WORK_PROTOCOL.md` §9) | Observed | Result |
|---|---|---|
| Separate identity | `whoami` → `desktop-2nlf7cp\icfixer.ir`; `GuardianInspector`: **Enabled = False**, `PasswordRequired = True`, password set 2026-11-24 22:54, last logon 22:52 | **FAIL** |
| Enforced read-only | `icacls` on the candidate: `NT AUTHORITY\Authenticated Users:(I)(M)`; a write-open probe on `AGENTS.md` and a create-new probe both returned **ALLOWED** | **FAIL** |
| Fresh context | same agent lineage as the developer work in this session | **FAIL** |
| Verifiable execution record | commands and exit codes recorded, but under the developer token | **FAIL** |

My token is non-elevated with `Administrators` **deny-only**, so I can neither enable the account nor
set a one-time password. Creating a second local account is likewise an administrator action. A
restricted token would give access separation but not identity separation, which the protocol
explicitly rules insufficient. There is no second machine available.

**Unblocking capability (owner action, one of):**
1. Elevate: enable `GuardianInspector`, set a one-time password with `/passwordreq:yes /passwordchg:no`,
   grant `(RX)` + explicit write-`Deny` on a fresh custody snapshot, run the inspection under that
   token, then disable and re-key. The setup plan for exactly this already exists in
   `GuardianInspector-Setup-Plan.md` (A1–A9, R1–R3) and was never executed.
2. Provide a second machine or isolated environment with its own verifiable identity and execution record.
3. An independent human inspector with a separately controlled environment.

Until one of these exists, every further F1 re-inspection will honestly return the same verdict, and
re-running it adds no information.

---

## 11. Progress

```
Overall % = 100 × (independently accepted approved tasks) / (total approved tasks)
          = 100 × 0 accepted points / 100 total weight
          = 0 %
```

F1: 0/10. F2–F8: 0 each, not started. Deferred owner decisions (D-019, D-2, D-3, D-4,
`PHASE2-CLOCK-RECHECK-1`) are tracked separately and do not change the denominator.

---

## 12. What remains, and what needs authorization

| # | Item | Needs |
|---|---|---|
| 1 | Independent inspection of the frozen candidate | Owner capability from §10 — **blocking** |
| 2 | Commit the candidate (one file) on `work/guardian-phase5-entry-20261123` | Explicit commit authorization; no history rewrite |
| 3 | Add `AI_WORK_PROTOCOL.md` to the branch so R1 closes | Same commit authorization |
| 4 | Advance `PROJECT_STATE.md` / `DECISIONS_LOG.md` on the branch | Commit authorization; the local copies are stale by design and were not edited |
| 5 | Push / PR promotion / merge | Explicit authorization per batch; none was given, none was used |
| 6 | Remove `C:\GuardianF1\cand-f1cov-20261126`, `C:\GuardianF1\mut-20261126`, and the earlier `wt-58878fd` / `mut` | Explicit authorization (deletion is destructive) |
| 7 | F2 — central fail-closed policy | Blocked until F1 is independently accepted |
| 8 | Bound payload sizes at transport (F1-CAP) | Design decision for F4 |

## 13. What was deliberately not done

No commit, push, merge, PR promotion, branch switch, reset, stash, clean, rebase or history rewrite.
No edit to `firewall.py`, approvals, migrations, applied evidence or accepted decisions. No MT5 import,
no broker connection, no order path, no account financial field. No dependency installed, no MCP
enabled, no network egress. No deletion of any artifact. No F2 work. `vault/STATUS.md` left unchanged
because the root research stage did not change; `docs/CURRENT_STATE.md` describes the root research
system and is not the authority for Guardian.

---

*Supporting records: `docs/audit/2026-11-26T1455Z-f1-remediation/` (harness, patch, manifests,
mutation JSON, two verification reports, `EVIDENCE.sha256`); agent logs
`docs/agent-log/2026-11-26-f1-cov-remediation.md` and
`docs/agent-log/2026-11-26-f1-inspection-58878fd.md`, each mirrored byte-identically under
`ایجنت/agent-log/`.*
