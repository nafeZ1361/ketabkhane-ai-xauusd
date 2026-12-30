# Guardian D-060 / D-064 / D-066 / D-067 / D-070 — Acceptance Status Record (G-R2)

- **Purpose:** precise, evidence-cited acceptance status for the five Guardian
  remediation decisions D-060, D-064, D-066, D-067, D-070, so that a genuinely
  independent Inspector can execute acceptance without reconstructing state.
- **Compiled:** 2026-12-30 by the audit recorded in
  `docs/GUARDIAN_AUDIT_2026-12-30.md` (Part II). This record **grants no
  acceptance**; it compiles in-repo recorded evidence only. The compiler is not
  the Inspector and does not self-approve anything.
- **Scope:** branch `delivery/guardian-audit-20261229` @ `973901e`
  (2026-12-29 23:42 +0330), subtree `ایجنت/xauusd-guardian`, read-only.
  Windows CPython 3.11.8 Guardian CI is the recorded test authority.
- **Global state (all five items):** `EXECUTION_AUTHORITY = NONE`;
  A-04 NOT GRANTED; numeric hybrid risk policy NOT APPROVED;
  `inspector_pass()` returns `False`
  (`scripts/phase12_gate.py:218-227`); attestation contract is
  `DESIGN BASELINE ONLY`. No item below is accepted, and no item below may be
  merged to `main`, connected to MT5 trading, or used for DEMO/LIVE execution
  on the basis of CI alone.

## Per-item recorded status

### D-060 — Market revision payload integrity (storage)

- **What changed (per evidence):** migration `0005_bar_revision_payloads.sql`
  sidecar; legacy payloads `LEGACY_UNKNOWN` except exact-current-revision
  `CAPTURED` recovery of `spread_points`/`real_volume`; duplicate-timestamp
  batch rejection; joint rollback of bar+revision+payload writes.
  (Clarified by D-061: strict duplicate-batch rejection. D-062:
  exact-current-revision CAPTURED recovery only.)
- **Exact tested commit:** `2aa8a11f4c2c4861c8e614ba1f09965f65ff3e48`
  (`evidence/d060_storage_ci_20261229.md`)
- **CI:** `guardian-ci` run `52580369903`, job `162695436420`,
  Windows `windows-latest`, CPython 3.11.8 x64 —
  **1,261 passed, 0 failed, 0 skipped**; `compileall` SUCCESS.
- **Recorded evidence:** `evidence/d060_storage_ci_20261229.md`;
  DECISIONS_LOG D-060…D-063 (D-063 records CI PASS, evidence digest `08449f6a…`).
- **Acceptance status:** IMPLEMENTATION CANDIDATE / GUARDIAN CI PASS /
  **INDEPENDENT F5 INSPECTOR PENDING**. Phase 8 re-acceptance also pending
  (PROJECT_STATE header, 2026-12-29).

### D-064 — Kill-switch marker-loss hardening

- **What changed (per evidence):** a missing marker no longer lets a standalone
  canonical `CLEAR` be trusted; standalone canonical `ACTIVE` still denies;
  regression = delete marker after ACTIVE→CLEAR recovery, fresh store must
  read active via both `read().active` and `is_active()`. Narrow F5 slice of
  PR #40; no unrelated PR #40 changes merged/cherry-picked.
- **Exact tested commit:** `0e8cc753cde8b79cb4af76d968d346a270e5f7b8`
  (`evidence/d064_killswitch_marker_loss_ci_20261229.md`)
- **CI:** run `52581419418`, job `162699039347`, Windows / CPython 3.11.8 —
  **1,262 passed, 0 failed, 0 skipped**; `compileall` SUCCESS.
- **Recorded evidence:** `evidence/d064_killswitch_marker_loss_ci_20261229.md`;
  DECISIONS_LOG D-064/D-065 (D-065 records CI PASS, evidence digest `88de7b66…`).
- **Acceptance status:** IMPLEMENTATION CANDIDATE / GUARDIAN CI PASS /
  **INDEPENDENT F5 INSPECTOR + PHASE 8 RE-ACCEPTANCE PENDING**.

### D-066 + D-067 — Persisted kill-switch integration boundary (single CI run)

- **What changed (per evidence):** `IntegrationRequest` carries a
  `KillSwitchStore`, not a caller-supplied `KillSwitchState`;
  `INTEGRATION_SCHEMA_VERSION` = 2; store re-read on entry (generation pin)
  and **after** backtest computation; caller-constructed CLEAR rejected;
  ACTIVE is the dominant deny reason; stale generation on CLEAR stays
  `KILL_SWITCH_GENERATION_MISMATCH`.
- **Exact tested commit:** `fb2f11d1b4460685a58c90eaef4d3163279d7695`
  (`evidence/d066_persisted_killswitch_integration_ci_20261229.md`)
- **CI:** run `52582537594`, job `162702915382`, Windows / CPython 3.11.8 —
  **1,265 passed, 0 failed, 0 skipped**; `compileall` SUCCESS.
  (One run/commit covers both D-066 and D-067; there is no separate D-067
  evidence file.)
- **Recorded evidence:** `evidence/d066_persisted_killswitch_integration_ci_20261229.md`;
  DECISIONS_LOG D-066/D-067/D-068 (D-068 records CI PASS, evidence digest
  `859f8ead…`).
- **Acceptance status:** IMPLEMENTATION CANDIDATE / GUARDIAN CI PASS /
  **PHASE 8 RE-ACCEPTANCE + INDEPENDENT F5/PHASE 12 INSPECTOR PENDING**
  (the evidence file itself states it is *not* Phase 8 re-acceptance, *not* a
  distributed execution lock, and *not* proof of fail-closed behavior under
  total storage failure).

### D-070 — Combined kill-switch activation-failure remediation

- **What changed (per recorded evidence):** activation path invalidates and
  flushes an existing CLEAR marker before attempting ACTIVE marker
  replacement; combined-failure regression asserts a fresh store reads ACTIVE
  after both marker replacement and canonical fallback fail; Phase 8
  regression asserts an ACTIVE persisted switch blocks before `run_backtest`.
- **Exact tested commit:** `957bfca734d3bcd3573c9a02695972d4ea9667fe`
  on `delivery/guardian-audit-20261229`
  (`PROJECT_STATE.md:791-795`; `DECISIONS_LOG.md:1013-1023`)
- **CI:** run `52603263785`, job `162774360675`, Windows Server 2025 /
  CPython 3.11.8 x64 — Tests SUCCESS, Compile SUCCESS.
  **Full-suite numeric count: `NOT_VERIFIED`** — the retained job log exposes
  no numeric pytest summary and the run produced no artifacts. The
  "25/25 focused" figure in the remediation report is an author claim, **not**
  independent Inspector evidence (`DECISIONS_LOG.md:1021`).
- **Acceptance status:** IMPLEMENTATION CANDIDATE / GUARDIAN CI PASS /
  **INDEPENDENT F5 INSPECTOR PENDING**. Ancestry of `957bfca…` to the delivery
  tip `973901e` was not re-verified when compiling this record; the Inspector
  must freeze and verify it (below).

## Cross-cutting blockers no Inspector PASS can waive

1. `inspector_pass()` is hard-`False` (`scripts/phase12_gate.py:218-227`);
   the positive attestation path is `DESIGN BASELINE ONLY`
   (`PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md`). An Inspector PASS
   therefore cannot flip Phase 12 authorization by itself.
2. A-04 (any financial-field read) NOT GRANTED; numeric hybrid policy values
   NOT APPROVED; D-003 pending. `EXECUTION_AUTHORITY = NONE` throughout.
3. Total durable-write failure remains a recorded residual: no global
   persistence guarantee is claimed by D-060…D-070.
4. PR #41's inspector workflow (head `2ff93a7…`) still loads candidate
   `kill_switch.py` **in-process**
   (`.github/guardian-inspector/f5_trusted_inspector.py:34-37`,
   `spec.loader.exec_module(mod)`) — the D-069 same-process trust defect.
   A PASS produced through that path alone is not independent acceptance;
   root `.github` changes need explicit owner approval.

## Independent Inspector execution checklist (per item, exact-head)

For each item's exact tested commit above, on Windows CPython 3.11.8:

1. Freeze: verify checkout HEAD == recorded commit and tree equality;
   record both digests. Verify ancestry to `973901e` (delivery tip).
2. Hygiene/encoding gates green; `compileall -q src scripts tests` exit 0.
3. Full `pytest` run with a **numeric** summary retained (this closes the
   D-070 `NOT_VERIFIED` count). Record passed/failed/skipped/errors.
4. Boundary suite re-run, incl. `test_no_forbidden_trade_calls_anywhere`,
   `test_guardian_source_has_no_order_api_calls`,
   `test_metatrader5_import_is_confined_to_adapters`; static proof of zero
   `order_send`/`order_check` under `src/`; `account_info()` identity-only.
5. Item-specific adversarial re-execution:
   - D-060: duplicate-batch injection; legacy-digest upgrade only on full
     payload match; forced persistence failure mid-batch → joint rollback.
   - D-064: ACTIVE→CLEAR recovery, delete only the marker, fresh-store read
     must deny via both read paths.
   - D-066/D-067: caller-constructed CLEAR rejected; activation after request
     construction detected; activation during backtest detected post-hoc;
     stale-generation CLEAR → `KILL_SWITCH_GENERATION_MISMATCH`.
   - D-070: marker-replacement failure **plus** canonical-fallback failure →
     fresh store reads ACTIVE; ACTIVE-before-`run_backtest` block.
6. Mutation spot-checks (neutralize one guard at a time; each must be killed
   by the suite — cf. `tests/unit/test_phase12_boundary_mutation.py`, which
   neutralizes 13 guards, each load-bearing).
7. Verify the cited CI run IDs/job IDs and counts against GitHub; verify the
   three `evidence/*_ci_20261229.md` files' commits match this record.
8. Record a per-item verdict (PASS/FAIL) with digests, in a new evidence
   file. Developer ≠ approver: the author of a candidate may not sign its
   acceptance. Any PASS is engineering acceptance only — it does not grant
   A-04, approve numeric policy, enable DEMO/LIVE, or authorize merge.

## Guardian file:line anchors (verified by this audit's line-read)

- `scripts/phase12_gate.py:218-227` — `inspector_pass()` → `False`.
- `src/guardian/firewall/worker_security.py:70` — `PROCESS_INFORMATION`
  defined only on Windows (Linux collection blocker for 2 test files;
  Linux re-run excluding them: 1,189 passed — not a substitute for the
  Windows counts above).
- `src/guardian/adapters/mt5_readonly.py:136` — `leverage` appears only in a
  prohibiting docstring; identity-only `account_info()`.
- `src/guardian/adapters/mt5_market.py:7` — order-API prohibition docstring;
  zero `order_send`/`order_check` anywhere under `src/` (grep-verified).
- `tests/conftest.py` — `collect_ignore` for `test_stageB_leakage.py` and
  `test_research_features.py` (pandas/sklearn ban, AGENTS rule 7).
- `.github/guardian-inspector/f5_trusted_inspector.py:34-37` (PR #41 head
  `2ff93a7…`) — candidate module `exec_module` in-process (D-069).
- `PROJECT_STATE.md:791-795`, `DECISIONS_LOG.md:1013-1023` — D-070 record.

## Limits of this record

Compiled 2026-12-30 from in-repo recorded evidence (DECISIONS_LOG,
PROJECT_STATE, three `evidence/*_ci_20261229.md` files) and this audit's
read-only line-read of the subtree @ `973901e`. Windows CI was **not**
re-run for this record; GitHub run/workflow states cited for D-060…D-070 are
as recorded in-repo. Full-suite counts for D-060/D-064/D-066+D-067 are
dot-counts from retained logs as recorded in the evidence files. This record
does not itemize every Guardian `src/`/`tests/` observation at file:line
granularity (only the load-bearing anchors above); that itemization remains
available as follow-up work.
