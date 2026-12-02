# Phase 11 — Control Evidence Matrix

Status: SOURCE/TEST INVENTORY COMPLETE; CI execution evidence is linked below. This matrix is not a Phase 11 Inspector verdict or acceptance.

## Existing control test inventory

The following are pre-existing tests in the Phase 10 accepted runtime/test tree. They are not new Phase 11 tests. Their execution is evidenced by the Guardian CI workflow; ordinary CI does not prove a separate Inspector identity or a live environment.

| Control | Test file | Existing test functions | Verified coverage from test names/assertions |
|---|---|---:|---|
| Kill switch | `tests/unit/test_firewall_kill_switch.py` | 8 | Missing/corrupt/non-canonical state fails ACTIVE; activation persists across restart; recovery is explicit; stale generation rejected; no auto-clear; persistence failure fails safe |
| Authorization | `tests/unit/test_firewall_policy.py` | 10 | Only policy status allowed; privileged/unknown operations denied; wrong phase/account denied; A-09 cannot authorize Phase 5 execution; payload/type/injection rejection |
| Risk arithmetic | `tests/unit/test_firewall_risk.py` | 13 | Exact max and smaller step-aligned size accepted; unsafe sizes, invalid equity/stop/lot inputs denied; immutable spec and deterministic result |
| Audit integrity | `tests/unit/test_audit_trail.py` | 9 | Hash-chain restart verification; redaction before serialization; tamper/deletion/reordering detection; append refuses tampered/sealed trails; no truncation |
| Redaction | `tests/unit/test_logging_redaction.py` | 11 | Credential/identifier masking; recursive sensitive-field scrubbing; formatter cannot disable redaction; nested lists/tuples and structured run_id redaction |
| Monitoring | `tests/unit/test_monitoring.py` | 38 | SQLite read-only; missing/stale/invalid worker state blocks; audit tampering blocks; clock/data/storage failures block or degrade; reports redact sensitive fields, verify integrity, and do not overwrite |
| Configuration/schema/version | `tests/unit/test_config.py` | 21 | Shipped config valid; unknown keys, missing config, DEMO/LIVE modes, disabled redaction, unsupported root and nested schema versions, invalid symbol policy, and unsafe settings fail closed |

Total: **110 existing test functions**. This count is an inventory of the current test source, not a count of newly authored Phase 11 tests.

## Relevant implementation contracts inspected

- `src/guardian/firewall/kill_switch.py`: invalid or unreadable state maps to ACTIVE; persistence uses a same-directory temporary file, fsync, atomic replace, and read-back verification; recovery requires the expected current generation.
- `src/guardian/firewall/policy.py` and `risk.py`: authorization and risk arithmetic are pure control logic; risk inputs require explicit equity and stop values. Phase 11 must supply only synthetic fixtures and must not source account financial fields.
- `src/guardian/config/settings.py`: root `schema_version` must equal `SUPPORTED_SCHEMA_VERSION`; nested symbol expectations schema must equal 1; unknown keys, DEMO execution, live account mode, missing files, and disabled fail-closed switches raise `ConfigError`. `tests/unit/test_config.py` contains 21 test functions covering these rejection paths. `src/guardian/contracts/schemas.py` pins `SCHEMA_VERSION = 2` for cross-process/storage contracts.\n- `MONITORING_OPERATIONS.md`: monitoring uses SQLite `mode=ro` and `PRAGMA query_only=ON`; audit and worker state are read-only; missing/invalid telemetry is BLOCKED/DEGRADED.

## CI evidence

Latest completed PR candidate before the final documentation/pin refresh:
- Candidate branch head: `dab3b92e230df6183e62ea72e41c8dba8174d5a0`.
- CI — Test & Evidence Gate: run `46913175050`; Python 3.10: 120 passed, 0 failed, 0 errors; Python 3.12: 120 passed, 0 failed, 0 errors; coverage 95.77% on both jobs. Artifacts `15624741389` (SHA-256 `9e3006bfdf2fedbc18d4c40bfac16f943568ece897f19f27d1cb524cb6ba34d5`) and `15622477485` (SHA-256 `a00e5bceb7c4ec7b327f7f92d9c771cd6586d80bd55c59c47337f98fa65b5209`).
- Guardian CI: run `46913174074`; Windows Python 3.11 test step succeeded and `python -m compileall -q src scripts tests` succeeded.
- Important limitation: these runs were completed on head `dab3b92...`; the matrix and subsequent plan-only update were committed afterwards. Fresh CI for the final PR head is still required. These runs are not an independent Inspector verdict.

## What this matrix does not prove

1. It does not show that all Phase 11 acceptance criteria are satisfied.
2. It does not replace a fixture execution report with exact command, exit code, environment and output hashes for each required control.
3. It does not authorize reading account financial fields or connecting to a broker.
4. It does not resolve Phase 1 provisional status pending legitimate human/owner sign-off.
5. It does not replace an independent, read-only Inspector PASS on the exact frozen Phase 11 snapshot.


## Latest Phase 11 focused fixture evidence

- PR head `8ce2235ba80a897435735cf3adb905393ac100d5`; synthetic merge candidate `8f319ce9d916d3c7159e4884b7d294fc77a892c6`.
- Dedicated workflow run `46916645771`: **157 passed**, exit 0; Python 3.11.8; pip check exit 0; compileall exit 0; source unchanged.
- Artifact ID `15624449052`; ZIP SHA-256 `64d9df8f0cff9e8d16bbeee4c11b780fc10d3b4e7db5136110f449fbf83d9c3e`.
- This run predates the final Inspector harness pin update and documentation refresh; it is not the final Phase 11 Inspector verdict.


## Final PR candidate validation

- Head `02f568521f46038d3a23b8d8a08587ac1d9b4cc5`; synthetic merge candidate `903b955b432a0eb34d9f0276d3287134352ac968`.
- Independent Inspector run `46917410073`: technical readiness PASS, acceptance BLOCKED solely by Phase 1 provisional owner sign-off; 286 focused, 647 full, 157 Phase 11 controls, 4/4 mutation probes, read-only 30/30 directories and 295/295 files denied, source unchanged.
- Inspector artifact `15627010175`; report SHA-256 `670942c40f60f370e26c908900b3b26b6602d9e2652ec254a5630c4c3532b3ef`.
- Supporting ordinary CI and focused fixture run IDs are recorded in `PHASE11_READINESS_GAP_REGISTER.md`.
