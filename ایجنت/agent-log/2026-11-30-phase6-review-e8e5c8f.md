# 2026-11-30 — Phase 6 review of e8e5c8f (BLOCK)

- ROLE: attempted Inspector; executed as Developer principal (`desktop-2nlf7cp\icfixer.ir`, non-elevated)
  because no GuardianInspector identity is obtainable here. This entry is therefore **not** an
  Inspector verdict; the BLOCK below rests on reproducible evidence, not on the executor's authority.
- SCOPE: Allowed — read the candidate, freeze it, run focused/full/compileall, run mutation probes on a
  disposable copy, write audit evidence. Forbidden and honoured — source edits, merge, Draft-state
  change, approvals/secrets, MT5/broker/account/order, LIVE/DEMO, destructive Git.
- BASE: PR #19 head `e8e5c8f4923ee3ba12b00b19e844d917053917b1`, branch
  `work/guardian-phase6-backtest-20261130`, PR OPEN/Draft/unmerged
- INDEPENDENCE: **not established**. Local `GuardianInspector` account Enabled=False, password unknown,
  no elevation to change it. `guardian-phase6-independent-inspector.yml` and `phase6_inspector.py` are
  absent at `e8e5c8f` (404) and on `main`, so the GitHub Inspector cannot be dispatched at this SHA. The
  outdated harness was not used, per instruction and because compatibility could not be verified.
- SNAPSHOT: archive `d52141c206ec243cfcc29783f4153ab2664e7b38906810c085ceef68eb5c6461`;
  280 files; manifest `e36a9160fc1dd5ad5969dc35c3e0b9778df780a83138ac3446c6b9bf15bf8c71`
  **identical before and after** the review; mutation copy isolated at `C:\GuardianP6\mut`.
- TESTS: focused `tests/unit/test_backtest.py` → exit 0, **18 passed**; full suite → exit 0,
  **567 passed**; `compileall -q src scripts tests` → exit 0.
- MUTATIONS (10, every restore hash-verified): killed M1 timestamps (2 tests), M2 forming bar,
  M3 OHLC, M6 source revision, M7 quarantine, M10 lookahead. **Survived M4 stop-first collision,
  M5 long gap-stop fill at open, M9 opposite-signal exit, M8 `ORDER BY rowid` (equivalent)**.
- FINDINGS: **P6-COV-1 (blocking)** — no test references gaps, collisions, stops, targets or
  opposite-signal exits; three PnL-changing mutants survive. **P6-COV-2 (info)** — `ORDER BY rowid`
  not proven necessary; equivalent under `NOT INDEXED`. Observation — `NOT IN` excludes NULL-`run_id`
  bars (fail-closed, implicit).
- VERDICT: **BLOCK**. Not a test failure: 18/18 and 567/567 pass. The block is that the exit semantics
  the gate claims to cover have no negative test, so the evidence cannot support acceptance. No
  independent PASS exists and none is claimed.
- EVIDENCE: `docs/audit/2026-11-30-phase6-inspector/INSPECTION_VERDICT.md`; `evidence/mutation-results.json`;
  `evidence/manifest-before|after.files.sha256`; `evidence/M*.pytest.log`; `harness/mutate_p6.py`
- REMAINING: add the three exit-path tests, then re-review at the new commit under a genuinely separate
  identity (or restore the Phase 6 inspector harness/workflow to the candidate). PR #19 stays Draft and
  unmerged; no source file, approval or secret was touched.
