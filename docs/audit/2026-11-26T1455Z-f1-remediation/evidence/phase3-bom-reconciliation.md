# Phase 3 BOM evidence file - byte-level digest reconciliation

Task: explain why `phase3-bom-correction-20261119T212414Z.txt` does not match its
recorded SHA-256, and whether the defect pre-exists on two commits.

Mode: read-only forensic. The target file and its sidecar were only read, never
written. No `checkout`, `restore`, `add`, `commit`, `stash` or `clean` was run.

Path notation: the top-level directory name is Persian and is written here as
`\u0627\u06cc\u062c\u0646\u062a` to keep this report ASCII; it is the literal path
component used in every command below. `$EV` below means
`<repo>/\u0627\u06cc\u062c\u0646\u062a/xauusd-guardian/evidence`.

## Verdict (short)

1. The recorded digest `99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388`
   is reproduced **exactly** by one tested byte string: the file as it exists on
   disk, 1454 bytes, mixed line endings, ending `0D 0A` (CRLF).
2. The git blob at both commits is 1453 bytes, pure LF, ending `0A`, and hashes to
   `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8`.
3. Blob and disk differ by exactly **one byte**: the final LF of the blob is CRLF on
   disk. No content byte differs.
4. Both commits store the **same blob object** `ab2593df0bd9bcef91727f8708d15c42fdaad146`,
   so the mismatch is byte-identical across them. It was introduced in `87084eb`
   (2026-11-21) and no commit has touched the file or its sidecar since.
5. There is no data corruption and no "wrong" hash. The sidecar records the digest of
   the **worktree (on-disk) bytes**; the audit computed the digest of the **blob bytes**.
   The one-byte EOL asymmetry is invisible to `git status` because `core.autocrlf=true`
   normalises the trailing CRLF in the clean filter.

## 1. Commit / blob inventory

Repository HEAD at inspection: `a12185544473a57e565a0efde513f7be1d92d3f9`
(branch `fix/w1-timezone-validation`). `core.autocrlf = true`.

| Rev | Path | Blob OID | Blob bytes | Blob SHA-256 |
|---|---|---|---|---|
| `58878fd86af837f37a4c6e1947d1d6f94eee64ff` | `$EV/phase3-bom-correction-20261119T212414Z.txt` | `ab2593df0bd9bcef91727f8708d15c42fdaad146` | 1453 | `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8` |
| `a12185544473a57e565a0efde513f7be1d92d3f9` | same | `ab2593df0bd9bcef91727f8708d15c42fdaad146` | 1453 | `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8` |
| `8a33cdd` (merge base) | same | `ab2593df0bd9bcef91727f8708d15c42fdaad146` | 1453 | (same object) |
| `87084eb2cce11ef1fd1e8676ee67c65c81087f3d` (introducing commit) | same | `ab2593df0bd9bcef91727f8708d15c42fdaad146` | 1453 | (same object) |

Sidecar object, identical at both target commits:
`0be9a32e6b13d0180bba17965050237aa5ddb086`, 109 bytes.

Blob object integrity check (independent of git): SHA-1 over `"blob 1453\0" + bytes`
= `ab2593df0bd9bcef91727f8708d15c42fdaad146`, which equals the stored OID. The object
is intact; the digest difference is not object-store corruption.

Ancestry: `git merge-base --is-ancestor 58878fd a121855` exit code 1 - `58878fd` is
**not** an ancestor of `a121855`. They are divergent branches that share the blob:

- `58878fd` is contained in `origin/work/guardian-phase5-entry-20261123` and `pr8/head`.
- `a121855` is the local branch `fix/w1-timezone-validation`.
- `87084eb` is an ancestor of both (exit 0 for each).

## 2. Sidecar recorded line (verbatim)

From blob `0be9a32e...` (109 bytes, LF, no BOM, first byte `0x39` = "9"):

```
99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388  phase3-bom-correction-20261119T212414Z.txt
```

Two spaces between digest and filename; one trailing LF. It matches the
`99762d78de8e9bf9...` value in the task brief and in
`$EV/phase3-blockers-20261119T212810Z.txt` line 13.

The sidecar file on disk is 110 bytes (its own trailing LF was EOL-converted to CRLF).
That conversion does not alter the recorded digest line and is not part of the defect.

## 3. Variant table

Base bytes: blob `ab2593df...` (1453 bytes, 33 LF, 0 CR, begins `EF BB BF`, ends `0A`).
Recorded target: `99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388`.

| # | Transformation applied to the blob | Bytes | SHA-256 | Matches recorded |
|---|---|---|---|---|
| a | none (raw blob bytes) | 1453 | `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8` | no |
| b | UTF-8 BOM stripped (3 bytes) | 1450 | `2a33b3aefdcb356381bb6c8278c537e011c7a09229f6e4f9fe8af4ef4e959845` | no |
| c | BOM stripped + all LF -> CRLF | 1483 | `7694fc653f1db5d1c1944c4778783368dbf4bb0fe9fe9f6040c017a23ea8a314` | no |
| d | all LF -> CRLF (autocrlf checkout form) | 1486 | `54fc3bae96e8e81d56da85886160d13aa5605eaef8d5776127fb50c709aff0d4` | no |
| e | CRLF -> LF | 1453 | `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8` | no (no-op: blob has 0 CR) |
| f | trailing LF added | 1454 | `b448c044a2aa73ad727b15a194fa66efca7d28f80509eaaed77a46f65f4bd7d7` | no |
| g | trailing LF removed | 1452 | `2b821815b9ce15c6938226c6ce3a2075022fae5d32c6e97e5b4a86ac26650019` | no |
| h | trailing CRLF appended | 1455 | `fe5fe17c9c984aa7467dad069d7257c9bf52f69f22db4f12156d3df7f18028e6` | no |
| i | BOM stripped + trailing LF added | 1451 | `340276632a06e8e96c113948b1599ae749f2e46188da7cde1bde9e4e177dcebc` | no |
| j | BOM stripped + final LF -> CRLF | 1451 | `8adab9aaad3fb48ba58f17d5d0c6ccb7331bb0fcae4b0a5693dd032b127727d0` | no |
| k | **final LF only -> CRLF** | **1454** | **`99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388`** | **yes (exact)** |
| l | worktree bytes as found on disk | 1454 | `99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388` | yes (identical to k) |

Variant k and variant l are the same byte string, produced two ways: by editing the blob
in memory, and by reading the file on disk.

Any BOM-stripped variant cannot match by construction: the recorded digest covers
BOM-present bytes, so a digest over bytes starting at `23 20 43 6f` ("# Cor") is a
different message. The BOM is present (`EF BB BF`), and the rewrite of the blob is a
single end-of-line byte, not a BOM change.

## 4. Blob bytes vs worktree bytes

| Property | Blob (both commits) | Worktree file |
|---|---|---|
| Size | 1453 | 1454 |
| First 3 bytes | `EF BB BF` (UTF-8 BOM) | `EF BB BF` |
| Last 4 bytes | `75 65 0A` ... (`e`, `0A`) | `75 65 0D 0A` (`e`, CR, LF) |
| Count of `0x0D` | 0 | 1 (at offset 1452) |
| Count of `0x0A` | 33 | 33 |
| Differing byte offsets | - | 1452 only: blob `0A` vs disk `0D`; disk has one extra `0A` at 1453 |
| SHA-256 | `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8` | `99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388` |

So: disk = blob with the final LF replaced by CRLF. Everything before offset 1452 is
byte-identical, including the BOM.

Git's own view of this file:

- `git ls-files --eol` -> `i/lf  w/mixed  attr/` (index LF, worktree mixed, no attribute)
- `git status --porcelain -- <path>` -> empty (clean)
- `git check-attr -a -- <path>` -> empty (no `.gitattributes` rule; the only rule in
  the repo is `legacy/source/** -text`)

The clean filter under `core.autocrlf=true` removes the CR before the final LF, so the
worktree bytes normalise to the blob exactly. That is why a 1454-byte file and a
1453-byte blob are simultaneously "the same file" to Git and two different messages to
SHA-256.

## 5. Identical across the two commits

Yes - identical, at the object level:

- Same blob OID `ab2593df0bd9bcef91727f8708d15c42fdaad146`, hence byte-identical by
  definition; re-hashed from both revisions, both give
  `8cba4d32280dc5218b6c2dc019e11cac81ae716eaf3f33767d4c995c8eb9f8e8` at 1453 bytes.
- Same sidecar blob `0be9a32e...` at both revisions, so the recorded line is identical.
- History: `git log --all -- <txt>` and `git log --all -- <txt>.sha256` each return a
  single commit, `87084eb` ("guardian(phase3): persist verified post-acceptance state",
  2026-11-21 19:23:53 +0330). The merge base `8a33cdd` already carries the same blob.

Verdict: the defect **pre-exists both commits**. It was created when the sidecar was
authored in `87084eb`, and both `58878fd` and `a121855` inherit it unchanged. Neither
commit introduced it and neither fixed it; they are on divergent branches but carry the
same bytes.

Corroboration that the 1454-byte form is the original authored artifact and not a later
local edit: the worktree checkpoint copy
`artifacts/worktree-checkpoint-20261121T154956Z/$EV/phase3-bom-correction-20261119T212414Z.txt`
is 1454 bytes, 1 CR, ends `0D 0A`, SHA-256
`99762d78de8e9bf9932d37175d52bb9f8aaf1614fc6f2b0ed1197b13c0fc5388` - identical to the
current disk file and to the recorded digest, dated 2026-11-21, five days before the
2026-11-26 audits.

## 6. What the file is

The file is an English-language correction record about a BOM claim, not a data artifact.
It begins with a UTF-8 BOM (`EF BB BF`), then:

First 120 characters (decoded as UTF-8; `\uFEFF` is the BOM, `\u2014` is an em dash
encoded `E2 80 94`, `<LF>` is one `0A`):

```
\uFEFF# Correction record \u2014 the "BOM restored" claim (Phase 3, 20261119T212414Z)<LF><LF><LF>Status: SUPERSEDES the statements below. O
```

Rendered as plain ASCII (em dash shown as `--`): `# Correction record -- the "BOM
restored" claim (Phase 3, 20261119T212414Z)` followed by three newlines and
`Status: SUPERSEDES the statements below. O` (the last `O` is the first letter of
"Original"). Total decoded length 1449 characters.

Content in brief: it withdraws the Phase 3 claim that a UTF-8 BOM had been "restored" at
`tests/unit/test_migration_reversal.py`, reports that the worktree file starts
`22 22 22` (no BOM) while the HEAD blob starts `EF BB BF`, states that no file bytes were
altered to fit the claim, and lists preserved-original hashes for
`gate-verify-20261119T195437Z.txt`.

Note for readers: the file's own closing line "sidecar matches content: True" refers to
that *other* file (`gate-verify-20261119T195437Z.txt`), not to itself. It is not evidence
about this mismatch.

## 7. Root cause

The mismatch is a one-byte end-of-line asymmetry at EOF, amplified by an unstated
convention about which byte string a sidecar covers - not corrupted or tampered content.
The committed blob ends with a single `0A` and contains no CR; the file on disk ends with
`0D 0A` and is otherwise byte-identical, giving 1453 vs 1454 bytes. Because
`core.autocrlf=true` and no `.gitattributes` rule applies to this path, Git's clean filter
strips the CR when the worktree is compared with or added to the index, so the blob stores
LF while the worktree keeps CRLF: `git status` stays clean and `git diff` stays empty,
permanently hiding the one-byte divergence from every ordinary check. The sidecar
`99762d78...` was computed over the on-disk bytes (1454, mixed EOL) - confirmed three
ways: it equals the SHA-256 of the current file, of the 2026-11-21 worktree checkpoint
copy, and it is the value published in the same-day evidence file
`phase3-blockers-20261119T212810Z.txt`. An audit that hashes the git blob necessarily
gets `8cba4d32...` over 1453 LF bytes. Both digests are correct for the byte string they
describe; the defect is that the evidence convention never states whether a sidecar covers
blob bytes or worktree bytes, and in this one file those differ by exactly one CR that no
size- or hash-level check could reconcile without a byte diff. Nothing was rewritten to
make the numbers agree, and nothing needed to be: the recorded digest is fully
reproducible as the mixed-EOL disk variant (variant k/l).

Scope note on mechanism: the bytes prove *that* only the final line ending is CRLF, not
*why*. The most economical explanation is that the authoring tool wrote LF internally and
terminated the last line with CRLF (or an editor added a final CR), after which
`git add` normalised only that one CRLF into the stored blob. The exact producing tool or
command is not recorded anywhere I inspected, so that part is inference, not finding.

## 8. Systemic observation (supporting, bounded)

Scan of the 22 `.sha256` files in `$EV` against HEAD (`a121855`):

- 20 of 22 recorded digests equal the **worktree** file hash and not the blob hash.
- 2 of 22 (`phase2-clock-recheck-20261121T171004Z.txt`, `phase3-docfix-20261120T1045Z.txt`)
  match both, because their worktree and blob bytes are identical (0 differing bytes).
- In all 19 mismatching cases except the target, the worktree file is **uniformly** CRLF
  (number of CR bytes equals number of lines; e.g. `d008-closure...txt`: 3091 blob bytes,
  44 CR, 3135 worktree bytes), i.e. the ordinary autocrlf checkout form.
- The target file is the **only** one in the set whose worktree is mixed EOL
  (`w/mixed`, 1 CR against 33 lines), which is exactly why its blob-vs-worktree delta is
  a single byte instead of 33.

So the digest convention ("hash the worktree file") is repo-wide; the target is merely the
case where that convention and a blob-based audit diverge by the smallest possible amount.

## 9. Evidence tiers

VERIFIED (measured this run):

- Blob OIDs, blob sizes and SHA-256 per commit; SHA-1 object integrity check.
- Sidecar recorded line, its byte layout, and that it is identical at both commits.
- Full variant table, including the exact reproduction of the recorded digest.
- Single-byte disk-vs-blob diff at offset 1452; BOM present; 33 LF, 0 CR in blob; 1 CR on
  disk; `i/lf w/mixed`, `status` clean, no attributes.
- History: one commit touches each path; `87084eb` is an ancestor of both target commits;
  `58878fd` is not an ancestor of `a121855`.
- Checkpoint copy digest equals the recorded digest.
- 20/22 sidecar-vs-blob scan.

INFERRED (consistent with the bytes, not directly evidenced):

- That the authoring tool emitted a final CRLF into an otherwise LF file, and that the
  sidecar was generated from the just-written worktree file at authoring time. The
  same-day citation in `phase3-blockers-20261119T212810Z.txt` and the checkpoint copy
  make this the only economical explanation, but no generator log was found.

NOT KNOWN:

- Which specific script, editor or command produced the file or the sidecar.
- Whether the sidecar convention is documented anywhere outside this repository.

## 10. Commands run (all read-only) and exit codes

| Command (via PowerShell 5.1) | Exit | Result used |
|---|---|---|
| `git -C <repo> rev-parse HEAD` | 0 | `a12185544473a57e565a0efde513f7be1d92d3f9` |
| `git -C <repo> config --get core.autocrlf` | 0 | `true` |
| `git -C <repo> ls-tree -r <rev>` (both revs) | 0 | blob OIDs, identical |
| `git -C <repo> ls-tree 8a33cdd -- <path>` | 0 | same blob at merge base |
| `git -C <repo> cat-file blob <oid>` (binary stdin/stdout, in memory) | 0 | exact bytes for both targets and sidecar |
| `git -C <repo> cat-file -s <oid>` | 0 | 1453 / 109 |
| `git -C <repo> ls-files --eol -- <path>` | 0 | `i/lf w/mixed attr/` |
| `git -C <repo> status --porcelain -- <path>` | 0 | empty (clean) |
| `git -C <repo> check-attr -a -- <path>` | 0 | empty |
| `git -C <repo> merge-base --is-ancestor 58878fd a121855` | 1 | not an ancestor (expected) |
| `git -C <repo> merge-base --is-ancestor 87084eb <each target>` | 0, 0 | ancestor of both |
| `git -C <repo> log --all --oneline -- <path>` and `-- <path>.sha256` | 0 | single commit `87084eb` each |
| `git -C <repo> branch -a --contains <rev>` | 0 | branch assignment per commit |
| SHA-256 / SHA-1 computed with `System.Security.Cryptography` over bytes held in memory | n/a | all digests quoted above |

No blob was ever written to disk for hashing; the bytes were streamed into memory, so no
temp file exists inside the repository. One probe failed for an unrelated reason:
`git status --porcelain | head -40` returned "head is not recognized" under PowerShell 5.1;
it produced no data and was replaced by PowerShell-native filtering.

Constraint compliance: the target file and sidecar were opened read-only; HEAD, index and
worktree for that path are unchanged (`status` empty before and after). No state-changing
git command was run.

## 11. Follow-ups (out of scope, not performed)

1. Make the convention explicit in the evidence format: state per sidecar whether it
   covers "git blob at commit X" or "worktree file", ideally with the commit id in the
   sidecar line.
2. Prevent the class of mismatch rather than this instance: for evidence directories use
   `*.txt text eol=lf` in `.gitattributes` (or audit with `core.autocrlf=false`), so
   worktree bytes and blob bytes are the same byte string.
3. If a canonical blob-digest sidecar is wanted, add it in a **new** commit and keep the
   existing sidecar as historical evidence; do not rewrite `99762d78...` in place.
4. Add a checker that reports, for each sidecar, `matches_blob` / `matches_worktree`
   separately, so a one-byte EOL delta is surfaced as such instead of as a bare mismatch.

## 12. Governance note (conflict reported, not silently resolved)

Project rule 9 asks for a dual agent-log entry (`docs/agent-log/` and
`\u0627\u06cc\u062c\u0646\u062a/agent-log/`) and rule 5 for a `vault/STATUS.md` update. This task's boundary allows
exactly one new file (this report) and is otherwise read-only, so neither entry was
written. That is a deliberate, reported deviation, not an omission. The orchestrator
should record this task in the agent logs if the read-only boundary is lifted.

Report scope: one target file, two commits, byte-level only. The `\u0627\u06cc\u062c\u0646\u062a/` project code was
not imported, executed or edited.
