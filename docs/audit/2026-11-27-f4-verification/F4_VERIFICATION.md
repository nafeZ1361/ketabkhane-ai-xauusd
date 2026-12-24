# F4 local verification — restricted worker, authenticated IPC

**Report id:** `F4-LOCAL-VERIFICATION-20261127`
**Date:** 2026-11-27 (UTC), Asia/Tehran same day
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Branch under test:** `work/guardian-phase5-f4-worker-20261127`
**Starting HEAD:** `0f6bf6ad6ee5e760eab44995df40891f5c866213` (= `refs/pull/10/head`)
**Final HEAD (local):** `7a6fa0cc0be878e48cd9c878549009adc791bba2`
**Actor:** AutoClaw Developer session — `desktop-2nlf7cp\icfixer.ir`, non-elevated

---

## 1. Verdict

| Item | Result |
|---|---|
| Developer-side F4 verification | **PASS** — every locally executable check is green |
| Independent GitHub Inspector | **NOT RUN** — cannot be constituted locally (needs admin to create a local account) |
| F4 acceptance | **NOT CLAIMED** — remains 0/15 until the independent workflow passes on the final commit |
| PR #10 | Draft, unmerged, untouched |

The brief's known blocker (Inspector ACLs on the venv) was **not** the reason F4 could not pass
locally. Four independent defects were, three of them in production code. Each was reproduced in
isolation before being fixed; none required weakening a security control or an ACL.

---

## 2. Defects found and fixed

### D1 — IPC socket-frame test hung forever (test defect)

`test_socket_frame_helpers` sent a bare `b"abc"` through `send_frame()` and expected
`recv_frame()` to return it. `AuthenticatedSession.encode()` already returns a length-prefixed
frame and `recv_frame()` consumes that prefix, so the receive blocked waiting for a fourth header
byte. The test never failed — it **hung**, taking the whole focused run with it.

Fix: the test now sends a properly framed buffer and additionally exercises the real production
path (`encode → send_frame → recv_frame → decode`), with a receive timeout so a regression fails
fast instead of hanging. The harness's own black-box probe (`frame[4:]`) independently confirms
the length-prefixed contract.

### D2 — worker could not import its own package (production)

`CreateProcessAsUserW` received `lpCurrentDirectory = os.getcwd()`. Under the project's src layout
the package is not importable from the project root and is not installed, so
`python -m guardian.firewall.worker` died with `ModuleNotFoundError` before it could connect.
pytest masked this because `pythonpath = ["src"]` applies to pytest only.

Fix: the child's working directory is anchored to this package's own source root, derived from
`__file__`, with a fail-closed check that `guardian/firewall/worker.py` exists there.

### D3 — bootstrap never reached the child (production)

`os.pipe()` returns CRT **descriptors**; `CreateProcessAsUserW` needs kernel **HANDLEs**. The
descriptor was passed as `hStdInput`, so the child started with an unusable stdin; it never read
the bootstrap, exited, and the launcher timed out at `server.accept()`.

Measured directly, same restricted token, same child:

| stdin passed | child exit | bootstrap received |
|---|---:|---|
| raw descriptor (before) | 1 | no |
| `msvcrt.get_osfhandle(fd)` (after) | 0 | yes — `b'HELLO-STDIN'` |

### D4 — exact PID equality was wrong by construction (production)

The Windows venv `python.exe` is a redirector. `CreateProcessAsUserW` creates the redirector; the
interpreter that actually runs the worker is its **direct child**. Measured: `dwProcessId=18076`,
worker `pid=16068`, `ppid=18076`. The handshake therefore always failed with
`"worker security handshake failed"`.

Fix: the launcher accepts the launched process **or its direct child**, and verifies the
relationship against the OS process table (`CreateToolhelp32Snapshot` → `th32ParentProcessID`), not
the worker's self-report. No wider ancestry is accepted.

### D5 — the pinned inspector harness could never emit PASS (harness defect)

`main()` runs the pristine black-box probe first, importing `guardian.*`. The mutation control then
imported the mutated copy from a temporary root — but Python returned the **cached pristine
modules**, so the mutant always survived and the verdict was always `BLOCK`.

Proof: calling `mutation_control()` alone in a fresh process returns `PASS / detected=True`; the
same call inside `main()` returned `FAIL / detected=False`. `load_modules()` now drops cached
`guardian.*` modules and the stale `sys.path` entry before every run.

This defect alone guaranteed a permanent `BLOCK` from the GitHub Inspector, independently of the
ACL problem.

---

## 3. Commits

| Commit | Content |
|---|---|
| `c3a796c` | D2, D3, D4 + D1 test fix + two regression tests (`launcher` module root, pid binding) |
| `7a6fa0c` | D5 harness fix |

`git status --porcelain` is empty at `7a6fa0c`. The local branch
`work/guardian-phase5-f4-worker-20261127` was moved to `7a6fa0c` so the commits are reachable;
**origin still holds `0f6bf6a`**. Pushing is not authorized and was not performed.

---

## 4. Checks executed at `7a6fa0c`

| Check | Command / target | Result |
|---|---|---|
| Focused F4 | `pytest tests/unit/test_firewall_ipc.py tests/unit/test_firewall_worker.py` | **12 passed**, exit 0 |
| Full regression | `pytest -q` (whole Guardian suite) | **518 passed**, exit 0 (F3 baseline 506 + 12) |
| Compile | `python -m compileall -q src scripts tests` | **exit 0** |
| Independent harness | pinned+fixed `f4_inspector.py` on `git archive` of `7a6fa0c` | **PASS**, exit 0 |
| — black-box probes | 6 tests | 0 failures, 0 errors, 1 skipped (Windows-only negative control) |
| — restricted lifecycle | `Launcher().start()` + authenticated hello + clean shutdown | **ok** |
| — static boundary | AST scan of the four firewall modules | **0 findings** |
| — mutation control | auth bypass mutant | **detected** |
| — frozen manifest | 266 files | stable before/after |
| — archive | `074e94c6…e7b2` | stable before/after |

Frozen snapshot used for the harness run: 266 files, manifest
`9ede1d5b2331e4dd31b422d602d5160bec1e8b9d02f8d68e293d6980664dd03f`.

---

## 5. DEMO-only safety

| Boundary | Result |
|---|---|
| `order_send` / `order_check` / `order_calc_*` / `TRADE_ACTION` / `MqlTradeRequest` | none — one docstring prohibition in `adapters/mt5_market.py:7` |
| `MetaTrader5` import outside `adapters/` | none |
| Account financial reads (`balance`, `equity`, `margin*`, `profit`) | none — only the redaction denylist (`observability/logging_setup.py:21`) and synthetic Monte Carlo inputs |
| DEMO execution | rejected without approval A-05 (`config/settings.py:345-347`) |
| Live/contest account | prohibited (`config/settings.py:366-367`) |
| Credentials, broker connection, order submission | none created or used |

---

## 6. Remaining blocker and exact next action

**Blocker 1 — the workflow pins a harness that cannot pass.**
`.github/workflows/guardian-f4-independent-inspector.yml` checks out the harness at
`2650f0369c56aa30887880da37fbefa2f8ba726e`, which predates the D5 fix in `7a6fa0c`. Running the
workflow as committed today will still report `BLOCK`, whatever the worker code does.

Next action (owner): publish the harness fix on the harness lineage
(`work/guardian-f4-inspector-python-acl-20261127`) — cherry-pick `7a6fa0c` onto it — and change the
`ref:` in the "Checkout pinned independent F4 Inspector harness" step to that new commit. The pin
must **not** point at the branch under inspection, or independence is lost. Note also that
`run_as_inspector.ps1` on the target branch is now 29 lines ahead of the pinned copy and is
currently unused by the workflow; decide which copy is authoritative before moving the pin.

**Blocker 2 — no independent identity locally.**
The workflow creates a local account and rewrites ACLs, which requires administrator rights this
session does not have. Every unprivileged stage was executed here instead; the restricted-identity
stages can only run on a runner with elevation.

**Blocker 3 — publication.**
`7a6fa0c` exists locally only. Pushing it to `work/guardian-phase5-f4-worker-20261127` would update
PR #10's head; that needs explicit authorization. No merge, no F5, no acceptance record was
touched.

---

## 7. Evidence

`docs/audit/2026-11-27-f4-verification/` — per-file digests in `EVIDENCE.sha256`.

| File | What it proves |
|---|---|
| `evidence/harness-before-0f6bf6a.json` | BLOCK at the starting commit: lifecycle error `TimeoutError` at `server.accept()` |
| `evidence/harness-c3a796c-pinned-harness.json` | BLOCK with the pristine harness: lifecycle ok, mutation `FAIL` (D5) |
| `evidence/harness-final-7a6fa0c.json` | **PASS** on the final commit |
| `evidence/pytest-full-final.txt`, `evidence/pytest-focused-f4.txt` | 518 / 12 passed |
| `evidence/frozen-final.*` | 266-file snapshot manifest |
| `harness/probe_child.py` | child stderr capture |
| `harness/probe_restricted.py` | restricted child execution, cwd and pid/ppid measurement |
| `harness/probe_stdin.py` | descriptor vs HANDLE comparison |
| `harness/probe_hello.py` | hello payload and per-condition verdict |
| `harness/probe_worker_restricted.py` | worker traceback under the restricted token |

The probe scripts are diagnostic instruments; they write only outside the repository and are not
part of the shipped code.
