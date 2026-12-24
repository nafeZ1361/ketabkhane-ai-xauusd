# 2026-12-10 — T-012 independent inspection report for `5afffc2`

- ROLE: Inspector · ACTOR: AutoClaw (single working context) — **not an independent inspector**
- SCOPE: the final independent inspection report of `5afffc2` for T-012: baseline identity, short-exit
  engine path, the four T-012 tests and their evidence, criteria C1-C9, defects, missing evidence,
  independence, and the restrictions observed. Authorised: reading code/tests/history, writing this
  report and this log pair at the owner's instruction. Not authorised and not performed: test,
  backtest or engine execution; commit, push, branch/`HEAD` change, rebase, `reset`/`clean`/`stash`;
  merge, close, retarget or edit of any PR; any edit to a decision record, task registry or
  acceptance record; MT5 connection or order path; `legacy/source/` read-for-execution, import or edit.
- BASE: `fix/w1-timezone-validation` · HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) ·
  worktree dirty, 137 entries in `git status --porcelain` before the first write (138 after) ·
  snapshot: none — no manifest was built for this inspection (recorded as defect D-2).
- TARGET: `5afffc2deace83a943aa7128e71806d9cc46f62c` · parent `29629ee8a07587ef594ab7b3f47accc4add2ccb8`
  · tree `9bbdcc5895dd727381b3bf11ddabd1de941ba408` · engine blob `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910`
  · pre-fix engine blob `32634425aec945595c2cbb249ed8b5bf3aa58ebf` (= `e41a55d^`) · test blob
  `9fe82d44927109f4cff765f5c77f87d9741b499e` · ref `remotes/origin/fix/atr-short-ask-current-base-20261204` only.
- CHANGED (new files only; nothing else created, modified or deleted):
  - `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261209.md` — `d7eb842f01a35310a9456832e4fd4557a3ecddf805bade13e46c4dde380ebbcc` (42,098 B)
  - `docs/agent-log/2026-12-10-t012-independent-inspection.md` and the byte-identical copy
    `ایجنت/agent-log/2026-12-10-t012-independent-inspection.md` — new; a file cannot carry its own
    digest, so the shared digest of this pair is stated with the result of the same session and the
    two copies are identical by construction (written once, copied verbatim).
- TESTS: `NOT_RUN` — no test, backtest or engine call was executed for this report. The two recorded
  runs were re-read and are reproduced as recorded, not re-run:
  - `python -m pytest tests/unit/test_backtest.py tests/unit/test_backtest_risk_layer.py -q -p no:cacheprovider`
    → exit **4**, 0 passed / 0 failed; `Set-Location : Cannot find path '…\.work\t012-inspection\cand\ایجنت\xauusd-guardian'`
  - `python -m pytest tests/unit/test_backtest.py -q -k (4 T-012 tests) against the pre-fix engine`
    → exit **4**, 0 passed / 0 failed, `failed_tests: []` (and `-k (4 T-012 tests)` is not a valid
    pytest keyword expression, so the string is a description, not a runnable command)
  - both logs: 109 B each, byte-identical, sha256 `e2fb11f3c2159e92d49439b7c11beac83539dde6b37d928979510f6941e8e284`
  - environment check: `python scripts/check_encoding.py` → exit **0**, `files with mojibake: 0`;
    interpreter on this machine is Python 3.13.15 with no importable `pytest` (the quoted historical
    counts were produced on Python 3.11.8 / pytest 9.2.0)
- VERDICT: `INDEPENDENCE_NOT_ESTABLISHED` (log verdict) · technical verdict `NEEDS_EVIDENCE`
  (C1-C6, C8, C9 `PASS`; C7 `NEEDS_EVIDENCE`; three major and six minor defects; acceptable under
  T-012 in the narrow candidate-selection sense only — merge/G2/G9 unchanged)
- EVIDENCE: `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261209.md` —
  `d7eb842f01a35310a9456832e4fd4557a3ecddf805bade13e46c4dde380ebbcc` (42,098 B)
- REMAINING:
  - one real green run on the exact candidate tree (blobs `cb3d2b7c` / `9fe82d44`), with interpreter,
    exit code, counts and per-test identifiers;
  - one real red run of the same four tests on engine blob `32634425` (`d80e2a2` only after its engine
    blob is re-verified identical to `e41a55d^`);
  - a positive short take-profit test asserting `take_profit_price`, and a `bars_held` assertion on a
    short stop exit — owner/task decision on T-005/T-017 rows that currently overstate their evidence;
  - a frozen snapshot with manifest, so the next inspection has a read-only basis;
  - independence (separate identity, fresh environment, denied write access) before any verdict may be
    read as an independent one;
  - `vault/STATUS.md` and `docs/CURRENT_STATE.md` left unchanged on purpose: no stage or status changed.

## Persian summary

گزارش نهایی بازرسی مستقل T-012 روی `5afffc2` نوشته و در `docs/evidence/` ذخیره شد، همراه با این ورودی
لاگ در دو محل. هیچ آزمونی اجرا نشد و هیچ فایلی جز این گزارش و همین جفت لاگ نوشته نشد. نتیجه: منطق
خروج شورت درست است و هشت معیار از نه معیار `PASS` شد، اما معیار C7 (قرمز پیش از اصلاح، سبز پس از آن)
شاهد اجرایی ندارد — هر دو رکورد اجرا ۱۰۹ بایت و یکسان‌اند و فقط «فایل پیدا نشد» را در خود دارند. حکم
فنی `NEEDS_EVIDENCE` است، نه `FAIL`؛ حکم این ورودی `INDEPENDENCE_NOT_ESTABLISHED` است چون چهار شرط از
شش شرط استقلال برآورده نشد. پذیرش T-012 فقط در معنای «انتخاب نامزد مرجع» برآورده است و به معنای پذیرش
مهندسی، ادغام یا مجوز معامله نیست.
