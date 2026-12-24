# External F1 Inspection Report - Recomputational Verification

**Verification ID:** 2026-11-26T1455Z-f1-remediation / external-report-verification
**Verifier role:** read-only verification worker (no state-changing git, no network, no signature authentication)
**Date of run:** 2026-11-26
**Subject:** `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` (external inspection report, verdict PASS, target commit `e48729cbd92df86b63d3941d67fdcb8635210bf9`)
**Claimed raw artifacts:** `C:\GuardianVerify\f1-e48729c-final\review\`

## 0. Method

- SHA-256 recomputed with PowerShell 5.1 `Get-FileHash -LiteralPath <p> -Algorithm SHA256`, lowercased to 32-byte lowercase hex.
- Byte size taken from `(Get-Item <p>).Length` and cross-checked with `[IO.File]::ReadAllBytes(<p>).Length`; both agreed for every file.
- Manifest identity checked by `[IO.File]::ReadAllBytes` element-wise comparison, not by hash alone.
- Text artifacts read as raw bytes with `[IO.File]::ReadAllText`, quoted verbatim below.
- Expected values are taken only from section 7 ("Evidence and hashes") of the subject report and the task brief. No expected value was inferred from the artifacts themselves.

Scope note on path spelling: workspace paths are given workspace-relative (`docs/...`). Absolute workspace paths contain non-ASCII directory names and are therefore not reproduced here in order to keep this file ASCII.

## A. Artifact table

Primary set = the report itself, its sidecar, and the nine files in `C:\GuardianVerify\f1-e48729c-final\review\`.

| # | Artifact | Expected (report sec. 7) | Computed SHA-256 | Bytes | Classification |
|---|---|---|---|---|---|
| 1 | `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` | `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` | `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` | 9958 | **MATCH** |
| 2 | `PHASE5-F1-INSPECTION-REPORT-e48729c.md.sha256` (sidecar) | none published (sidecar itself is not a section-7 row) | `693bf8ece8275a923e154137f836f2f1d679d655fdfcd8497508d1cd679bd853` | 105 | **NOT_IN_TABLE** (content verified, see F) |
| 3 | `review\REVIEW-REPORT.md` | `bf102191d796b2c6afee6d096ac330dffa0731e4474018797275f4f4c6e4fd0a` | `bf102191d796b2c6afee6d096ac330dffa0731e4474018797275f4f4c6e4fd0a` | 9034 | **MATCH** |
| 4 | `review\review-result.json` | `183b1d892044e843d1c3f858efff73cdea402ff8070dd3104d70032d4a0433d9` | `183b1d892044e843d1c3f858efff73cdea402ff8070dd3104d70032d4a0433d9` | 4305 | **MATCH** |
| 5 | `review\pytest-f1.log` | `9b8957d73b4c32e8ec75471167f7a6ea2e672d4804631238352845efe0b182b7` | `9b8957d73b4c32e8ec75471167f7a6ea2e672d4804631238352845efe0b182b7` | 103 | **MATCH** |
| 6 | `review\pytest-full.log` | `feeac86c8c84a7668b0bfb12d4acf46858ed1f0f8cc9daeb4e9c3d05b66606a9` | `feeac86c8c84a7668b0bfb12d4acf46858ed1f0f8cc9daeb4e9c3d05b66606a9` | 601 | **MATCH** |
| 7 | `review\compileall.log` | `7eb70257593da06f682a3ddda54a9d260d4fc514f645237f5ca74b08f8da61a6` | `7eb70257593da06f682a3ddda54a9d260d4fc514f645237f5ca74b08f8da61a6` | 2 | **MATCH** |
| 8 | `review\child.out.log` | `43a67dc9dc6f2a07869c7f05a9453c8637212f5bfb6c18784aa28fd8fd0c76fb` | `43a67dc9dc6f2a07869c7f05a9453c8637212f5bfb6c18784aa28fd8fd0c76fb` | 6862 | **MATCH** |
| 9 | `review\child.err.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | **MATCH** (digest is the empty-input SHA-256 and the file is 0 bytes) |
| 10 | `review\manifest-before.txt` | `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95` | `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95` | 47479 | **MATCH** |
| 11 | `review\manifest-after.txt` | `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95` | `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95` | 47479 | **MATCH** |

Counts for the primary set: **11 checked, 10 MATCH, 0 MISMATCH, 0 MISSING, 1 NOT_IN_TABLE** (the sidecar, whose content is correct but which the table does not enumerate).

Secondary set = additional section-7 rows that point outside the review directory. These were not required by the brief; they were checked because they are part of the same table.

| Artifact | Expected (report sec. 7) | Computed SHA-256 | Bytes | Classification |
|---|---|---|---|---|
| `C:\GuardianVerify\f1-e48729c-final\inputs\ci.json` | `8b3e94a90f1786a427c6d1013dc6602f0e07d8f278d09766e7ccb5887acc158b` | `8b3e94a90f1786a427c6d1013dc6602f0e07d8f278d09766e7ccb5887acc158b` | 8039 | **MATCH** |
| `C:\GuardianVerify\f1-e48729c-final\inputs\inspect_f1_e48729c.py` | `3893f6ddf9fdb272d4e7d8fb5083a764c14ccf90a315f07924262ee33fbb2ceb` | `3893f6ddf9fdb272d4e7d8fb5083a764c14ccf90a315f07924262ee33fbb2ceb` | 27828 | **MATCH** |

Section-7 rows **not checked** (they point at evidence sidecars elsewhere in the GuardianVerify tree, outside both the review directory and the brief): the two `...\evidence\phase5-F1-remediation-*.txt.sha256` rows. Their claimed raw-blob digests are `8adaf28f65f0cde0dabb004a55d8da0d8b004342c39e3b5f46dd696567d7c711` and `de194ce1567b8bc75e9eeb197e9e83ca948cb06328b06d480d1204e229e8e973`; these were **not recomputed** here.

## C. Manifest identity check

- `manifest-before.txt`: 47479 bytes, SHA-256 `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95`.
- `manifest-after.txt`: 47479 bytes, SHA-256 `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95`.
- Lengths equal (47479 == 47479). Element-wise `[IO.File]::ReadAllBytes` comparison over the full buffer: **no differing byte**; `byteIdentical = True`.
- Entry count: **409** lines, **409** non-empty lines, **409** `LF` and **0** `CR` for each file, i.e. one entry per line with no blank lines and no CRLF.
- First entry: `77d158764c1098b8d7bf1945632063b85ba8801247b27dc5f5ff4c1aa6ca32d1  .gitattributes`
- Last entry: `2ac02e3be1285d392ed682b976d37fd74b88f39322ff43743e4274a999465e54  <non-ASCII path>/tests/unit/test_upsert_bars_golden.py`
- The identical before/after pair also matches the report's section-2 claim `Manifest SHA-256 95f0f354...` and `Tracked files 409`, and `REVIEW-REPORT.md`'s row `manifest: 409 tracked files | PASS | 409/409`.

Verdict on C: the two manifests are byte-identical and contain 409 entries.

## D. Pytest summary lines (verbatim)

`review\pytest-f1.log` (103 bytes) in full:

```text
..................................................................       [100%]
66 passed in 0.59s
```

`review\pytest-full.log` (601 bytes), quoted in full (the file is short, so nothing is elided):

```text
........................................................................ [ 16%]
........................................................................ [ 32%]
........................................................................ [ 48%]
........................................................................ [ 65%]
........................................................................ [ 81%]
........................................................................ [ 97%]
...........                                                              [100%]
443 passed in 88.00s (0:01:27)
```

Exact summary lines:

- focused: `66 passed in 0.59s`
- full: `443 passed in 88.00s (0:01:27)`

Agreement with the report's section-4 claims (66 focused, 443 full): **agrees in both cases**. No `failed`, `error`, `skipped` or `xfail` token appears in either log. Progress-dot counts are internally consistent: 66 dot characters in `pytest-f1.log` (plus one decimal point in `0.59s` = 67 total `.` characters) and 443 in `pytest-full.log` (plus one in `88.00s` = 444 total), so the per-test dot before the summary equals the stated passed count in both files.

`review\compileall.log` is 2 bytes and contains only `CRLF` - consistent with `-q` output for a clean exit; the file carries no exit code of its own, so "exit 0" is not recomputable from it. `review\child.err.log` is 0 bytes.

## E. `review-result.json` verdict and totals

Parses as JSON (`ConvertFrom-Json` succeeded, 17 top-level keys: `review_verdict, commit, parent, code_commit, previous_head, pr8_ref, changed_files, numstat, file_sha256, tree, manifest, runtime, tests, ci, findings, notes, identity`).

Machine-readable verdict and totals, quoted:

- `"review_verdict": "PASS"`
- `"tests": { "f1_passed": 66, "full_passed": 443, "compileall_exit": 0 }`
- `"findings": []`
- `"manifest": { "sha256": "95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95", "files": 409 }`
- `"tree": "230290e1c9538b30304635ec551e6aeeccf6d078"`
- `"file_sha256"`: firewall.py `0a3a8fb88b5c4ef6cdbd9849f792114540d71d30eb0aa2ed77f34e8180c505c8`, test_firewall_contracts.py `9377100d74fe660ae38e5e5b86dae5f7c6b36cc5e3fb8a122a27681ea62ddc08`
- `"identity": { "user": "desktop-2nlf7cp\\guardianinspector", "sid": "S-1-5-21-1658039738-1563145307-1783916748-1004", "logon_id": "S-1-5-5-0-1400877506", "session_id": 24, "integrity": "Medium Mandatory Level" }`

Relation to the report: **corroborates**. `review_verdict` PASS matches report section 0; `f1_passed` 66 and `full_passed` 443 match section 4 and the two pytest logs; `manifest.files` 409 and `manifest.sha256` match section 2 and the recomputed manifest; `tree` and the two `file_sha256` values match section 2's Git-blob column; the three CI run IDs `45452649612`, `45452649554`, `45452630790` with status `success` and the four check-runs match section 4; the identity block matches section 1. Nothing in the JSON contradicts the report.

## F. Report sidecar

`docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md.sha256` is 105 bytes and reads exactly:

```text
f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854  PHASE5-F1-INSPECTION-REPORT-e48729c.md
```

It names the same digest that recomputation produces for the report (`f8b8ae53...29854`) and the same filename (two-space separator, single trailing newline). **Consistent.**

## G. Harness stdout cross-check (supports the 102/102 claim)

`review\child.out.log` has 105 lines: 1 `IDENTITY` line, 102 lines beginning `PASS `, 0 lines beginning `FAIL`, and a final `VERDICT PASS`. Leftover final element after the last `LF` is empty. This independently supports the report's section-4 claim of "GI harness 102 / 102 PASS, 0 FAIL". Note that this 102 figure lives only in `child.out.log`; `review-result.json` has no harness-check counter field, so the report's citation of `review-result.json` for that row is only partially supported by the JSON itself.

## H. Material present but not covered by the section-7 table

- `review\pycache\` - a directory whose literal name is `pycache` (no leading/trailing double underscores), containing **92** `.pyc` files under a mirrored subtree of the snapshot (e.g. `...scripts\collect.cpython-311.pyc`, `...src\guardian\contracts\firewall.cpython-311.pyc`, `...tests\unit\test_firewall_contracts.cpython-311.pyc`). All 92 were hashed during this run; none appears in section 7, and the directory as a whole is unlisted. This is consistent with `compileall` output being collected, and it is not a contradiction - but it is unnamed evidence.
- No other files exist directly in the review directory beyond the nine listed in section 7.

## I. Observations (not digest mismatches)

1. The report's section 6 lists three non-blocking notes (the `-00:00` handling, reduced-precision ISO rejection, and the D-4 Git-blob/worktree-CRLF residual). `REVIEW-REPORT.md` and `review-result.json` (`notes`) each carry only the first. This is a documentation-completeness delta between the report and its own raw artifacts, not a hash or count discrepancy.
2. The report's section-5 claim that `firewall.py` is 310 lines and `test_firewall_contracts.py` is 408 lines is echoed by `REVIEW-REPORT.md` (`source: 310 lines | PASS | 310`, `test: 408 lines | PASS | 408`), but was **not** recomputed here: the snapshot tree `C:\GuardianVerify\f1-e48729c-snapshot` exists but is outside the assigned scope.
3. `compileall.log` carries no exit status; "compileall exit 0" is an inference from an empty `-q` log, not a recomputed fact.

## J. Conclusion

Of the eleven artifacts in the assigned primary set (the report, its sidecar, and the nine files in `C:\GuardianVerify\f1-e48729c-final\review\`), **ten recompute exactly to the digests printed in the report's section 7 table and zero are mismatched or missing**; the single artifact without a published table digest is the `.sha256` sidecar, whose text names the correct filename and the correct `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854` report digest, so no internal inconsistency arises from it. Two further section-7 rows pointing outside the review directory (`inputs\ci.json`, `inputs\inspect_f1_e48729c.py`) also match exactly. The two manifests are byte-identical with 409 entries each, and the two pytest logs state `66 passed in 0.59s` and `443 passed in 88.00s (0:01:27)`, agreeing with the report's 66 and 443. `review-result.json` carries `"review_verdict": "PASS"` with `f1_passed` 66, `full_passed` 443, `compileall_exit` 0, `findings: []`, and a manifest block of 409 files at `95f0f354...f16e95`, all of which corroborate rather than contradict the report. **Mismatches, verbatim: none.** Nothing in this run shows the report and its claimed raw artifacts to be mutually inconsistent on any recomputable value. What this run does **not** establish: that the recorded test runs actually happened, that the recorded Windows identity was in force, or that the PASS verdict is governance-valid - only that the bytes on disk are exactly the bytes the report says they are.

## K. Limits of this verification

- No signature was authenticated (none exists as key material per the report; the hash is the stated signature-of-record). This run says nothing about signer authenticity.
- No governance question was assessed: whether a PASS verdict from this inspector is acceptable, and whether F1's acceptance points should move, are out of scope here.
- Hashes prove byte identity of files present on this machine at run time. They cannot prove that the files were produced by the process described, nor that the process ran under the claimed token.
- The report's section-2 worktree-CRLF hashes and the snapshot tree itself were not recomputed (outside scope).
- Read-only throughout: no file in `C:\GuardianVerify\` was written, and this file is the only output produced.
