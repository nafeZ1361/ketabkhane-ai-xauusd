# Phase 5 F1 — Independent Inspection Report

**Inspection ID:** PHASE5-F1-INSPECTION-e48729c
**Verdict:** **PASS**
**Target repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Target commit:** `e48729cbd92df86b63d3941d67fdcb8635210bf9`
**Scope:** `ایجنت/xauusd-guardian/` — F1 firewall contracts only
**Inspection date:** 2026-11-24

## 1. Independence and identity

| Item | Value |
|---|---|
| Inspector account | `DESKTOP-2NLF7CP\GuardianInspector` |
| SID | `S-1-5-21-1658039738-1563145307-1783916748-1004` |
| Logon ID | `S-1-5-5-0-1400877506` |
| Session | 24 |
| Integrity level | Medium |
| Administrator | No |
| Critical privileges | None (`SeTakeOwnership`/`SeRestore`/`SeBackup`/`SeDebug`/`SeSecurity`/`SeLoadDriver` absent) |
| Execution | Actual separate Windows token via one-time password; Developer PASS not used |

The inspection harness was launched with `Start-Process -Credential` for the GuardianInspector account. The identity values above are from `whoami` inside the inspection process, not from a Developer shell.

## 2. Frozen target and snapshot

| Item | Value |
|---|---|
| Target commit | `e48729cbd92df86b63d3941d67fdcb8635210bf9` |
| Parent / code commit | `b546d402b3768ce7901723e4c2238ac21506e802` |
| Previous inspected HEAD | `40250a6de884d5e490b2223996de1dac27e440f5` |
| PR #8 ref | `refs/pull/8/head` = target |
| Commit tree | `230290e1c9538b30304635ec551e6aeeccf6d078` |
| Snapshot path | `C:\GuardianVerify\f1-e48729c-snapshot` |
| Tracked files | 409 |
| Snapshot status before | 0 (clean) |
| Snapshot status after | 0 (clean) |
| Manifest SHA-256 | `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95` |
| Manifest before/after | Identical |

The final docs commit `e48729c` does not change F1 source or tests: `git diff b546d40..e48729c -- <source> <test>` is empty.

### Hash representation

The commit is checked out with `core.autocrlf=true`. To avoid ambiguity, both byte representations are recorded:

| File | Git blob SHA-256 (commit bytes) | Worktree SHA-256 (CRLF checkout; GI manifest) |
|---|---|---|
| `src/guardian/contracts/firewall.py` | `0a3a8fb88b5c4ef6cdbd9849f792114540d71d30eb0aa2ed77f34e8180c505c8` | `e5170e3030971a81b3e74770788ab4ac764650587515baecc8a5c9390c8d2bb9` |
| `tests/unit/test_firewall_contracts.py` | `9377100d74fe660ae38e5e5b86dae5f7c6b36cc5e3fb8a122a27681ea62ddc08` | `d6ffac45c791f2992d6bc606b20669bab1cbe5bd983183d611fb2842fbb29ef2` |

This Git-blob vs worktree-CRLF distinction is the known D-4 byte-representation residual; it is not an F1 code difference. The manifest is the frozen worktree identity; the blob hashes are the commit-content identity.

## 3. Approved Python environment

| Item | Value |
|---|---|
| Interpreter | `C:\GuardianVerify\preflight-20261123T194012Z\venv\Scripts\python.exe` |
| Version | Python 3.11.8 |
| Test runner | pytest 9.2.0 |
| Environment | Hermetic D-008 venv used for the independent test run |
| CI at exact HEAD | Project workflows green (Python 3.11 / requirements.lock) |

## 4. Test and CI results

Commands executed under the GI token in the frozen project directory:

```text
python -m pytest -o addopts= -q -p no:cacheprovider tests/unit/test_firewall_contracts.py
python -m pytest -o addopts= -q -p no:cacheprovider
python -m compileall -q src scripts tests
```

| Check | Result | Raw output |
|---|---|---|
| Focused F1 tests | **66 passed**, exit 0 | `C:\GuardianVerify\f1-e48729c-final\review\pytest-f1.log` |
| Full suite | **443 passed**, exit 0 | `C:\GuardianVerify\f1-e48729c-final\review\pytest-full.log` |
| compileall | exit 0 | `C:\GuardianVerify\f1-e48729c-final\review\compileall.log` |
| GI harness | **102 / 102 PASS**, 0 FAIL, exit 0 | `...\review\REVIEW-REPORT.md`, `...\review\review-result.json` |

Exact-HEAD CI (GitHub Actions, commit `e48729c`):

- `45452649612` — guardian-ci, pull_request — success
- `45452649554` — CI — Test & Evidence Gate, pull_request — success
- `45452630790` — guardian-ci, push — success
- 4/4 check-runs success
- guardian-ci `Tests` and `Compile` steps success

## 5. F1 inspection and adversarial probes

The module under inspection is `src/guardian/contracts/firewall.py` (310 lines); tests are `tests/unit/test_firewall_contracts.py` (408 lines).

| Probe | Expected | Observed |
|---|---|---|
| Direct constructor `schema_version` `True`/`1.0`/`2` | reject | `FirewallContractError` (request and response) |
| Non-string `protocol` object with permissive `__eq__` | reject | `FirewallContractError` (request and response) |
| Direct non-Mapping payload | reject | `FirewallContractError` |
| `from_dict` hostile top-level `Mapping` | fail closed | `FirewallContractError` (`cannot be read safely`) |
| Hostile payload `Mapping` in constructor | fail closed | `FirewallContractError` (`cannot be read safely`) |
| Hostile payload `Mapping` injected before `to_dict()` | fail closed | `FirewallContractError` (`invalid contract state`) |
| Non-string/empty/nested-invalid payload keys | reject | `FirewallContractError` (`invalid object key`) |
| Non-string top-level envelope key | reject before sorting | `FirewallContractError` (`field names must be strings`) |
| `tzinfo` returning `None` | reject | `FirewallContractError` |
| `tzinfo` raising | reject | `FirewallContractError` |
| `tzinfo` returning wrong type | reject | `FirewallContractError` |
| Stateful `tzinfo` (0 first, +1h later) | freeze after one read | accepted, stored `timezone.utc`, `calls=1`, serialized `...Z` |
| `datetime` subclass | reject | `FirewallContractError` |
| Naive/non-UTC/non-string timestamps | reject | `FirewallContractError` |
| `X`/space date-time separator | reject | `FirewallContractError` |
| `Z` and `+00:00` timestamps | accept | accepted, normalized to UTC |
| `object.__setattr__` injection of every request/response field | reject in `to_dict()` | all rejected with `FirewallContractError` |
| Payload object injection | reject | `FirewallContractError` |
| Input mutation after construction | isolated | contract payload unchanged |
| Top-level/nested payload mutation | immutable | `TypeError`/`AttributeError` |
| `to_dict()` nested mutation | detached | contract payload unchanged |
| 65-level nesting | reject | `FirewallContractError` (max depth 64) |
| Cyclic payload | reject | `FirewallContractError`, not `RecursionError` |
| Container subclass (`list` subclass) | reject | `FirewallContractError` |

No MT5, order, account, network, filesystem, authorization or credential code is imported or called. Source imports are stdlib-only (`dataclasses`, `datetime`, `types`, `typing`).

## 6. Findings

**No blocking finding.** All previous F1 code defects are closed and all adversarial probes failed closed.

Notes (non-blocking):

- `-00:00` is treated as zero offset/UTC; the instant is UTC and no offset shift occurs.
- Reduced-precision ISO forms such as `12:00Z` are rejected by the parser's 20-character floor; this is fail-closed, not a bypass.
- The Git-blob/worktree-CRLF hash distinction in section 2 is the known D-4 residual.

## 7. Evidence and hashes

| Artifact | Path | SHA-256 |
|---|---|---|
| GI report | `C:\GuardianVerify\f1-e48729c-final\review\REVIEW-REPORT.md` | `bf102191d796b2c6afee6d096ac330dffa0731e4474018797275f4f4c6e4fd0a` |
| GI result JSON | `...\review\review-result.json` | `183b1d892044e843d1c3f858efff73cdea402ff8070dd3104d70032d4a0433d9` |
| Focused pytest log | `...\review\pytest-f1.log` | `9b8957d73b4c32e8ec75471167f7a6ea2e672d4804631238352845efe0b182b7` |
| Full pytest log | `...\review\pytest-full.log` | `feeac86c8c84a7668b0bfb12d4acf46858ed1f0f8cc9daeb4e9c3d05b66606a9` |
| compileall log | `...\review\compileall.log` | `7eb70257593da06f682a3ddda54a9d260d4fc514f645237f5ca74b08f8da61a6` |
| Harness stdout | `...\review\child.out.log` | `43a67dc9dc6f2a07869c7f05a9453c8637212f5bfb6c18784aa28fd8fd0c76fb` |
| Harness stderr | `...\review\child.err.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty) |
| Manifest before | `...\review\manifest-before.txt` | `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95` |
| Manifest after | `...\review\manifest-after.txt` | `95f0f354e0e77c166f2cf351a597581a2708b66d93e97c8cb5f65e5601f16e95` |
| CI snapshot | `C:\GuardianVerify\f1-e48729c-final\inputs\ci.json` | `8b3e94a90f1786a427c6d1013dc6602f0e07d8f278d09766e7ccb5887acc158b` |
| Harness | `...\inputs\inspect_f1_e48729c.py` | `3893f6ddf9fdb272d4e7d8fb5083a764c14ccf90a315f07924262ee33fbb2ceb` |
| Evidence sidecar 1 | `...\evidence\phase5-F1-remediation-20261124T1741Z.txt.sha256` | matches raw blob `8adaf28f65f0cde0dabb004a55d8da0d8b004342c39e3b5f46dd696567d7c711` |
| Evidence sidecar 2 | `...\evidence\phase5-F1-remediation-round2-20261124T1747Z.txt.sha256` | matches raw blob `de194ce1567b8bc75e9eeb197e9e83ca948cb06328b06d480d1204e229e8e973` |

## 8. Governance status and attestation

**Governance status:** F1 remains `INDEPENDENT ACCEPTANCE PENDING` / **0/10 accepted points** in `PROJECT_STATE.md`; F2–F8 remain NOT STARTED. This report is inspection evidence only. The inspector did not update acceptance records, merge, enable DEMO/LIVE, or send orders.

**Attestation:** I, `DESKTOP-2NLF7CP\GuardianInspector` (SID `S-1-5-21-1658039738-1563145307-1783916748-1004`, logon ID `S-1-5-5-0-1400877506`, session 24, Medium integrity), attest that I executed this inspection under my own Windows token, read-only, on the frozen snapshot at `e48729cbd92df86b63d3941d67fdcb8635210bf9`. The checks, test outputs, CI metadata and hashes recorded here were produced in that session. No Developer PASS was relied upon and no file in the inspected snapshot was modified.

This is a hashed attestation. A detached `.sha256` sidecar accompanies this report; no private-key signature material was available in the workspace, so the hash is the signature-of-record.

**Report digest:** see `PHASE5-F1-INSPECTION-REPORT-e48729c.md.sha256`.
