# RELEASE MANIFEST — 2026-12-10

Session UTC `2026-12-09T22:13:09Z` · Asia/Tehran `2026-12-10T01:43:09+03:30`
Branch `fix/w1-timezone-validation` · HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged).
No commit, push, merge, branch switch or file under `src/` was touched.

## 1. Deliverable

`RELEASE_MANIFEST_20261210.json` — a machine-readable inventory of every project artefact with its
byte size and SHA-256, tied to the exact commit, produced because Phase 9 §11 of the directive in
force requires a versioned release manifest and G10 requires "artefacts, tests, documentation,
hashes, and reproduction instructions".

Scope of the hash set: Guardian governance files, `approvals/`, `reports/` (including every patch),
`scripts/`, `tests/`, all mirrored agent logs, all `docs/evidence/`, plus the two repository-level
governance files. Excluded by design: `.venv`, caches, `data/`, `artifacts/`, `.git`.

| Property | Value |
|---|---|
| artefacts hashed | **218** |
| missing on re-verification | **0** |
| hash mismatches on re-verification | **0** |
| body hash reproduces | **true** |
| commit recorded | `fa642b724cd3b5cc0d83e59b608dae646fde81b5` |

The manifest carries its own `body_sha256` — the canonical hash of everything except the timestamp
and that field — so a later edit is detectable. `generated_at_utc` is deliberately outside the body
hash, the same split the A6 harness uses.

External artefacts are recorded separately and are **not** part of the hash set, because they are
gitignored and must never be committed: the research database
(`2cb882e6…f2f6`, 1,252,122,624 B) and the raw broker feed (`7556a810…34af`, 196,632,168 B).

Verification method: a second, independent pass re-read every file, recomputed its SHA-256 and size,
recomputed the body hash, and compared all three against the manifest. Result: 218 checked, 0 missing,
0 mismatched, body hash reproduced.

## 2. Blocker found — the desktop backup location does not exist as a separate path

The directive's mandatory mirror rule (§1.4) requires applying every change to "the desktop folder
`ایجنت/`" as a repository backup, byte-comparing both copies and recording both hashes, and requires
stopping before claiming completion if that location cannot be identified.

Measured this session:

| Candidate path | Exists |
|---|---|
| `C:\Users\icFixer.ir\Desktop\ایجنت` | **no** |
| `C:\Users\icFixer.ir\Desktop\ketabkhane-ai-xauusd` | **no** |
| `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` | yes — and it **is** the Git root (`git rev-parse --show-toplevel` returns exactly this path) |
| `C:\Users\icFixer.ir\Desktop\پروژه ایجنت\ایجنت` | yes — but it is a subdirectory of that same repository |

There is therefore no second location to mirror into: the repository and the desktop folder are the
same directory. The only dual location that exists is the internal one the project defines —
`docs/agent-log/` ↔ `ایجنت/agent-log/` — and that mirror is verified byte-identical (71 files each,
0 mismatches) on every session.

**Blocked claim:** "desktop backup matches the repository" cannot be asserted, because no separate
backup exists to compare against. **Required owner input:** either name the real backup path, or
confirm that the intended backup is a copy this agent should create (which would be a new, large
write outside the repository and needs explicit authorization).

This is recorded as **B-07**.

## 3. Conflict between the two directives supplied this turn — not silently resolved

The second prompt describes a **different project**: a crypto-market analysis and prediction system
with `ccxt`, DuckDB/polars, PyTorch models, a Reflexion self-improvement loop, on-chain whale
detection and a `PROJECT_SUMMARY.md` roadmap. It shares no module, dataset, broker or objective with
XAUUSD Guardian.

Executing it here would:

- replace the repository's stated purpose (XAUUSD research on Aron Markets data) with another domain;
- require new dependencies and network data collection, which the Guardian charter forbids without
  approval, and which `AGENTS.md` explicitly rules out ("No new dependency without written
  justification and human approval");
- contradict the first directive in force, which says "Do not start Brain2/AURORA… Finish Guardian
  first" and "Do not restart, redesign, or expand the project";
- produce a second, competing `PROJECT_SUMMARY.md` in a repository whose authority files already have
  a defined precedence.

**It was not executed.** Not because of preference, but because doing so would violate the
repository's own rules and the directive that governs this session, and because it cannot be undone
by deleting a file once it becomes part of the project's records.

**Recommended resolution:** if that crypto system is wanted, it belongs in its own repository with its
own charter, its own evidence chain and its own trading-authorization boundaries. Mixing the two in
one tree would make every hash, gate and approval in this repository meaningless.

If the owner decides otherwise, that is an explicit scope-change decision and must be recorded as a
new decision (D-063) with the Guardian charter explicitly superseded — not inferred from a pasted
prompt.

## 4. Registry and state verification (directive §16)

| Item | Result |
|---|---|
| T-014 (project-state reconciliation) | **COMPLETE** — `PROJECT_STATE.md` phase table rebuilt under D-062, every row cites a decision ID and the tree that holds it. No unfinished deliverable remains in T-014 |
| T-012 canonical decision | preserved: `5afffc2` canonical, `d8cda47` superseded (D-061); not reopened |
| T-012 tests | **not repeated** — the four gap tests already exist in `docs/evidence/T012-GAP-TESTS-20261210.patch`; T-027 was withdrawn as a duplicate in the previous session |
| Duplicate task IDs | 0 new; registry tally 27 tasks: 17 PASS, 1 TESTED, 5 BLOCKED, 2 NOT_RUN, 2 DUPLICATE |
| Next unblocked deliverable | this release manifest (Phase 9 §11 / G10). After it, **no unblocked engineering deliverable remains** |

## 5. State after the deliverable

| Dimension | Status |
|---|---|
| Engineering completion | 6 of 7 locally solvable deliverables (86 %); Pine is the exception (B-03) |
| Data validity | structural integrity verified; timestamp semantics UNVERIFIED (B-02) |
| Strategy parity | NOT ESTABLISHED (B-03) |
| Scientific validation | NOT DONE (depends on B-02) |
| Risk readiness | fail-closed machinery tested; policy values absent (B-06) |
| Independent inspection | attempted once — content PASS 9/9, **`INDEPENDENCE_NOT_ESTABLISHED`** (B-01) |
| Formal acceptance | 0 of 10 gates ACCEPTED |
| Release readiness | manifest exists; gates blocked |
| Operational readiness | NOT ESTABLISHED |
| Trading authorization | **NONE** |

## 6. Blockers (finite)

`B-01` independent inspection with a genuinely separate identity/environment ·
`B-02` dated broker documents (offset, DST, sessions, commission, swap) ·
`B-03` Pine v5 source file · `B-04` read-only CI token · `B-05` signed approvals ·
`B-06` owner risk policy · **`B-07` desktop backup path (new, this session)** ·
`B-08` scope decision on the crypto prompt (new, this session) — see §3.

## 7. Next actionable

Only owner inputs remain. The cheapest one to close is **B-07**: state the backup path (or authorize
creating one), which is a single sentence and unblocks the last unverifiable item in the delivery
checklist.


## Addendum — final figures

The manifest was regenerated after this report and the session log were written, so that it covers
them. Final state of `RELEASE_MANIFEST_20261210.json`:

| Property | Final value |
|---|---|
| artefacts | **220** (218 + this report + the session log) |
| missing / mismatched on re-verification | 0 / 0 |
| body hash | recorded in the manifest itself as `body_sha256` |
| file SHA-256 | recorded in `RELEASE_MANIFEST_20261210.json.sha256` |

Quoting a hash inside a file that the manifest covers is self-referential: any edit to this report
changes both hashes. The authoritative values therefore live **outside** this file — `body_sha256`
inside the JSON, and the file hash in the adjacent `.sha256` sidecar, both regenerated together. The figure "218" in §1 is the count
before this report and the log existed; both numbers are correct for what they measured.