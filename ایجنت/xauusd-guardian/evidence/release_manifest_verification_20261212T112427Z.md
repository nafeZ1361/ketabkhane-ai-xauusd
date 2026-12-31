# Release Manifest verification — 2026-12-12

- ROLE: Developer · ACTOR: AutoClaw agent session (this workspace)
- SCOPE: Verify the Release Manifest blocker on
  `work/guardian-indicator-port-phase11-accepted-20261210` at
  `c6cfe80e00b5f36e887d8042fd6cd2865dadde3d`, add the missing regression
  coverage, and record reproducible evidence. Out of scope: merging, branch
  deletion, independent Inspector approval, broker/MT5/account/DEMO/LIVE
  operations.
- BASE: `c6cfe80e00b5f36e887d8042fd6cd2865dadde3d` — "fix(manifest): split Git
  NUL-delimited paths correctly"; parent `488495bba0da6d1df4be2192404492a36372be89`
  ("fix(manifest): handle non-UTF8 Windows console paths").
- ENVIRONMENT: Microsoft Windows NT 10.0.19045.0; git 2.50.1.windows.1;
  Python 3.11.8 (C:\Python311\python.exe); pytest 9.2.0; console forced to
  ASCII through `PYTHONIOENCODING=ascii`.

## 1. Defect reproduction

The pre-fix script used `raw_paths.split(b"\\0")` — a two-character literal
instead of the NUL byte — so all tracked paths stayed in one blob and the first
path comparison failed. Re-running that exact variant against a synthetic
repository (fix reverted, committed so the dirty-worktree guard cannot mask the
result) produced:

```
BLOCKED: ValueError: Tracked path is missing or not a regular file: <persian-root>/xauusd-guardian/a.txt
exit code 2
```

The current implementation (`raw_paths.split(b"\0")`) builds the manifest and
reproduces byte-identically. Raw run: `evidence/release_manifest_matrix_20261212T112427Z.txt`.

## 2. Verification matrix

Synthetic throwaway repositories, `PYTHONIOENCODING=ascii` on every run.

| # | Case | Expected | Result |
|---|---|---|---|
| 1 | Pre-fix NUL split (defect reproduction) | exit 2, BLOCKED | PASS |
| 2 | Build manifest | exit 0 | PASS |
| 3 | Rebuild is byte-identical | same bytes | PASS |
| 4 | `--check` on unchanged tree | exit 0, `PASS:` | PASS |
| 5 | Persian tracked filename present in manifest | exit 0, path listed | PASS |
| 6 | `--check` with Persian path under ASCII console | exit 0 | PASS |
| 7 | Modified tracked file, uncommitted | exit 2, dirty guard | PASS |
| 8 | Modified tracked file, committed | exit 1 | PASS |
| 9 | Deleted tracked file, uncommitted | exit 2, dirty guard | PASS |
| 10 | New tracked file committed | exit 1 | PASS |
| 11 | Empty tracked-file set | exit 2, `No tracked files` | PASS |
| 12 | Symlink refusal | exit 2 | NOT_RUN — `WinError 1314`, the session lacks the Windows privilege to create symlinks; the code path was not exercised |

Summary: 11/11 executable checks PASS; 1 NOT_RUN (environment limitation).

## 3. Test suite

| Command | Result |
|---|---|
| `py -3.11 -m pytest tests/unit/test_build_release_manifest.py -v` | exit 0 — 8 passed (4 pre-existing + 4 added) |
| `py -3.11 -m pytest` | exit 0 — 1132 passed in 223.52s |
| `py -3.11 -m compileall -q src scripts tests` | exit 0 |

Pre-change baseline on the same machine: 1123 passed for `tests/unit`
(1132 = 1123 unit + 4 new + 5 `tests/security` after the change).

Raw logs: `evidence/release_manifest_focused_pytest_20261212T112427Z.txt`,
`evidence/release_manifest_fullsuite_pytest_20261212T112427Z.txt`.

## 4. Added regression tests

`tests/unit/test_build_release_manifest.py`:

- `test_missing_tracked_file_is_blocked` — deleted tracked file ⇒ exit 2.
- `test_unexpected_tracked_file_fails_check` — new committed file ⇒ exit 1.
- `test_empty_tracked_set_is_blocked` — no tracked files under Guardian root ⇒ exit 2.
- `test_non_ascii_paths_survive_ascii_console` — Persian filename survives an
  ASCII console, is listed in the manifest, and `--check` passes.

## 5. Verdict and limits

- Local verification verdict: **PASS** for the manifest builder at `c6cfe80`
  plus the four added tests.
- Not claimed: GitHub CI on the new head, independent Inspector approval,
  formal acceptance, or any DEMO/live capability.
- The earlier green `guardian-ci` run `48849726143` covers `c6cfe80`, not the
  commit produced by this work.
