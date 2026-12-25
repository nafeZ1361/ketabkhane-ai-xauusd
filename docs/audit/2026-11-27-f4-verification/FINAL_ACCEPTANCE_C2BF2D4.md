# F4 final acceptance — documentation commit and re-inspection

**Record id:** `F4-FINAL-ACCEPTANCE-c2bf2d4`
**Date:** 2026-11-27 (UTC), Asia/Tehran same day
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Final HEAD:** `c2bf2d455dc8ea7351260f3fdb88778404f2d274`
**Previously inspected source:** `4e43e360351b5886720825234941cb454d6374ff`
**Inspector run:** [46059893081](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46059893081)
**Verdict:** **F4 ACCEPTED — 15/15**, Phase 5 = **49/100**

---

## 1. Documentation-only commit

`c2bf2d4` — `docs(guardian): record F4 independent acceptance (D-041)`

| File | Change |
|---|---|
| `ایجنت/xauusd-guardian/PROJECT_STATE.md` | +14 / −2 |
| `ایجنت/xauusd-guardian/DECISIONS_LOG.md` | +11 / −0 |

`git diff 4e43e36..c2bf2d4` touches exactly those two files. A path-limited diff over `src/`,
`tests/`, `configs/` and `migrations/` is **empty**: no production code, test, configuration,
migration, approval or evidence file changed. The records add D-041, mark F4 ACCEPTED 15/15,
Phase 5 49/100, name the inspected source, the run and job identifiers, state that there is no merge,
and leave F5 unstarted.

## 2. Re-inspection of the final HEAD

The push triggered the Inspector on the new tip, because `PROJECT_STATE.md` and `DECISIONS_LOG.md`
are inside `ایجنت/xauusd-guardian/**`.

| Step | Value |
|---|---|
| Run conclusion | **success** |
| `Freeze exact F4 source` (job `140711326527`) | **success** |
| `Independent F4 inspection` (job `140711401452`) | **success** |
| `run-summary.json` target | `c2bf2d455dc8ea7351260f3fdb88778404f2d274` — the final HEAD |
| Frozen source archive | `464ea06b4a9c2fdf2075ea729a63815c5884ab7587ac0c36b6aa69f842de281b` |
| Harness commit | `ce48e5994970d133f38633b171ce1b2037445a57` |
| Verdict | **PASS** |

`guardian-ci` on the same commit: run `46059899565`, **success**.

## 3. Independence

| Requirement | Evidence |
|---|---|
| Harness not taken from the inspected branch | workflow `ref: ce48e59…`; `git merge-base --is-ancestor ce48e59 c2bf2d4` → **false** |
| Harness is the tip of the harness branch | `refs/heads/work/guardian-f4-inspector-python-acl-20261127` = `ce48e59` |
| Separate OS identity | `identity-probe.log` → `GuardianF4Inspector`; SID differs from the runner account |
| Identity removed afterwards | `Remove Inspector identity` step runs under `always()` |
| Read-only target | Inspector reads the extracted archive; write capability is not granted on it |

## 4. Checks on the final source

| Check | Result |
|---|---|
| Focused F4 | **12 tests**, exit 0 |
| Full suite | **518 tests**, exit 0 |
| `compileall -q src scripts tests` | exit 0 (CI and local rerun) |
| Black-box probes | 6/6, 0 failures, 0 errors |
| Mutation control | **detected** |
| Static boundary findings | **0** |
| Frozen manifest | 266 files, stable before/after |
| Archive stability | unchanged before/after |

## 5. DEMO-only boundary

| Boundary | Result |
|---|---|
| Order construction/submission (`order_send`, `order_check`, `order_calc_*`, `TRADE_ACTION`) | none — one docstring prohibition only |
| `MetaTrader5` import outside `adapters/` | none |
| LIVE execution mode | none |
| Account financial reads | unchanged pre-existing identity gate only; no new read introduced |
| Credentials, broker connection | none created or used |

## 6. Governance state

| Item | State |
|---|---|
| F4 | **ACCEPTED — 15/15**, inspected at `c2bf2d4` |
| Phase 5 | **49/100** (F1 10 + F2 12 + F3 12 + F4 15) |
| F5–F8 | NOT STARTED |
| PR #10 | **OPEN, Draft, MERGEABLE, `mergedAt: null`**, head `c2bf2d4` |
| PR #8 | unchanged at `58878fd` |
| Merge | not performed |
| F5 | not started |

## 7. Evidence hashes

Directory: `docs/audit/2026-11-27-f4-verification/evidence/ci-run-46059893081/`

| File | SHA-256 |
|---|---|
| `run-summary.json` | `35f4d9bec098ccb376ed74c81c60217fb42aab2e5d51742ac2a6056e1898d968` |
| `f4-inspector-result.json` | `6a19ae1593533300cf83024a2774db1072cc8de1ed99e091130f55b7033c775d` |
| `focused-pytest.log` | `4208f92aa778c742c7655af90b8e57da8220901a67e852bb157f327d7f189aa3` |
| `full-pytest.log` | `165f2fd409f15f0aa37623df3de85e8f068f96ea2da5d343ba943f0b7fed2a9a` |
| `compileall.log` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `*.exit-code.txt` (all three) | `13bf7b3039c63bf5a50491fa3cfd8eb4e699d1ba1436315aef9cbe5711530354` |
| `identity-probe.log` | `eb676e8368f31826a9ec2bb45c8b927e3fff64630ec9a2292c352529653a3cb5` |
| `restricted-python-launch-diagnostics.txt` | `fd96b9d873808710556892772ad468cddd58c7c9ef5b82bce53865a0b8c4fbb1` |

Frozen source archive: `464ea06b4a9c2fdf2075ea729a63815c5884ab7587ac0c36b6aa69f842de281b`
(recorded in `run-summary.json` and reproduced as `archive_sha256_before == archive_sha256_after`).
