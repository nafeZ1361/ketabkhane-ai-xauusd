# 2026-11-26 — F1 mutation-coverage remediation and candidate freeze (Guardian Phase 5)

- ROLE: Developer · ACTOR: AutoClaw Developer session; Windows token `desktop-2nlf7cp\icfixer.ir`,
  Medium integrity, non-elevated (`Administrators` deny-only)
- SCOPE: Allowed — read phase-5 history read-only; create a detached candidate worktree at `58878fd`;
  add three negative tests to the F1 test file **inside that worktree**; run focused/full suites and
  `compileall`; run six single-point mutation controls on a disposable copy; write audit evidence under
  `docs/audit/2026-11-26T1455Z-f1-remediation/`; publish the inspector's sealed entry text unchanged.
  Forbidden and honoured — any edit to the user's working tree, any branch switch/reset/stash/clean,
  any commit/push/merge, any edit to `firewall.py`, any approvals/migrations/account/MT5/order
  contact, any deletion of inspection artifacts or historical evidence.
- BASE: main worktree HEAD `a12185544473a57e565a0efde513f7be1d92d3f9` on `fix/w1-timezone-validation`,
  11 modified / 28 untracked at session start (42 untracked at end: the delta is audit evidence and the
  three records this entry belongs to; no tracked file was touched).
  Target `58878fd86af837f37a4c6e1947d1d6f94eee64ff` (`refs/pull/8/head`, also
  `work/guardian-phase5-entry-20261123`) frozen in detached worktree
  `C:\GuardianF1\cand-f1cov-20261126`. Candidate snapshot
  `80ef41b0e1ec011ad7153215c788c63f02f4b041b347b0ad2966eb932d6318a0`, 410 entries, identical before
  and after the verification run. Manifest instrument validated by reproducing the prior audit's
  published digest `bb2af4192b6ea0150cfef6a293c30bf8d79fc7f7939c1b71fddf3f2bbc72316a` byte-exactly.
- CHANGED (one file in the candidate worktree; production module untouched):
  - `ایجنت/xauusd-guardian/tests/unit/test_firewall_contracts.py` — worktree SHA-256
    `b00585cd8ddc6ccdac8a1c38c65ec2ca54fccb9340377383e33285050070809a` (14,356 B, CRLF worktree
    form). Pristine tracked blob `9377100d74fe660ae38e5e5b86dae5f7c6b36cc5e3fb8a122a27681ea62ddc08`
    (12,832 B). Patch `49c547303f0cc7524c73d468f4674bdc0541f3c27fe7cfe89469a296ed8289be` (3,378 B).
  - `src/guardian/contracts/firewall.py` — **unchanged**:
    `e5170e3030971a81b3e74770788ab4ac764650587515baecc8a5c9390c8d2bb9` (equal to the frozen
    candidate and to the pre-work hash; every mutation was restored byte-exactly, `restored=True` for
    all six).
  - Three negative tests added: `test_request_non_utc_aware_timestamp_is_rejected`,
    `test_request_non_finite_payload_float_is_rejected` (nan/inf/-inf), and
    `test_request_empty_payload_key_is_rejected` (top-level and nested empty key).
- TESTS:
  - `.venv\Scripts\python.exe -m pytest -o addopts= -q -p no:cacheprovider tests/unit/test_firewall_contracts.py`
    → exit **0**, **72 passed**, 0 failed (baseline 66 + 6 new cases)
  - `.venv\Scripts\python.exe -m pytest -o addopts= -q -p no:cacheprovider` (full Guardian suite)
    → exit **0**, **449 passed**, 0 failed (baseline 443 + 6)
  - `.venv\Scripts\python.exe -m compileall -q src scripts tests` (disposable copy) → exit **0**
  - Mutation controls, one instrument, two sources: pristine 66-test suite → M1 9, M2 2, M3 1,
    **M4 0, M5 0, M6 0** = **3/6 killed**; remediated 72-test suite → M1 9, M2 2, M3 1, **M4 1, M5 3,
    M6 2** = **6/6 killed**. `unkilled = 0` after remediation.
  - Wrong-reason control: 7/7 rejected cases return the guard's own message
    (`issued_at_utc must use UTC`, `payload.level contains non-finite float`,
    `payload...contains an invalid object key`), not an incidental error.
- VERDICT: `INDEPENDENCE_NOT_ESTABLISHED` — Gate F1 remains **0 / 10 accepted points**. The Developer
  work is complete and green, but no independent Inspector can be constituted in this session: the
  inspecting principal is the implementing principal (`desktop-2nlf7cp\icfixer.ir`), the
  `GuardianInspector` account is **disabled** and has no usable credential, the session is
  non-elevated so the account cannot be enabled or re-keyed, and a write-open plus create-new probe on
  the frozen candidate both returned **ALLOWED** (no enforced read-only; probe file removed, candidate
  hash unchanged at `80ef41b0…318a0`). Per `PHASE5_PLAN.md`/D-028 an
  independence failure is a defined outcome, so no points may be awarded and F2 must not start.
- EVIDENCE: `docs/audit/2026-11-26T1455Z-f1-remediation/` — per-file digests in
  `EVIDENCE.sha256`; consolidated report `docs/PHASE5-F1-REMEDIATION-AND-GATE-20261126.md`;
  candidate freeze `evidence/cand-freeze-before.files.sha256` =
  `evidence/cand-freeze-after.files.sha256` (`80ef41b0…318a0`).
- REMAINING: (1) R2/R3 independence + enforced read-only — blocking, needs an owner capability
  (enable `GuardianInspector` with a one-time password, or a second machine / attested human session);
  (2) the candidate is a frozen worktree, **not a commit** — commit authority was not granted and is
  not implied by acceptance-pending work; (3) `PROJECT_STATE.md`/`DECISIONS_LOG.md` cannot be advanced
  because they live on the phase-5 branch, which is not checked out and must not be switched to;
  (4) `AI_WORK_PROTOCOL.md` (`7f183eda…f3c2`) is still absent from `58878fd`; (5) F1-CAP (no payload
  size bound), F1-TYPE (`dict` subclass accepted vs `list` subclass rejected) and F1-WIRE (no importer)
  remain disclosed, non-blocking; (6) worktree `C:\GuardianF1\cand-f1cov-20261126` and disposable copy
  `C:\GuardianF1\mut-20261126` are outside the repository and their removal awaits owner authorization.
