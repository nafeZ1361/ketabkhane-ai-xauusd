# 2026-12-10 — T-012 final inspection report for `5afffc2`

- ROLE: Inspector · ACTOR: read-only review in one working context on the owner's workstation — same
  Windows account and the same filesystem as the implementer, so the actor is **not separable** from
  the implementer and this is not an independent inspector.
- SCOPE: the final inspection report of `5afffc2deace83a943aa7128e71806d9cc46f62c` for T-012 — baseline
  identity, the short-exit engine path, the four T-012 tests, criteria C1–C9, confirmed defects,
  missing evidence, the two runs, and the restrictions observed. Authorised: reading code, tests,
  history and project records; writing this report, its SHA-256 sidecar and this log pair at the
  owner's instruction to keep the evidence in the repository and in the desktop project folder. Not
  authorised and not performed: any edit to source, tests, configuration, snapshots, decision records,
  task registry or acceptance records; commit, push, branch or `HEAD` change, rebase,
  `reset`/`clean`/`stash`; merge, close, retarget or edit of any PR; MT5 connection, demo or live
  trade, any order path or financial field; `legacy/source/` execution, import or edit.
- BASE: `fix/w1-timezone-validation` · HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) ·
  worktree 155 entries in `git status --porcelain` (13 modified, 142 untracked) at
  `2026-12-09T21:16:04Z`, read before the first write · snapshot: the two frozen trees under
  `.work/t012-inspection/` (404 files each), verified unchanged after all work — 404/404 paths, no
  `__pycache__`, no `.pytest_cache`, engine and test blobs still equal to the git objects.
- TARGET: `5afffc2deace83a943aa7128e71806d9cc46f62c` · tree
  `9bbdcc5895dd727381b3bf11ddabd1de941ba408` · parent `29629ee8a07587ef594ab7b3f47accc4add2ccb8` ·
  engine blob `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910` · pre-fix engine blob
  `32634425aec945595c2cbb249ed8b5bf3aa58ebf` (`d80e2a2`) · test blob
  `9fe82d44927109f4cff765f5c77f87d9741b499e` in both frozen trees · second candidate
  `d8cda47d4e6fd2077328c8613ba7b53a5c08693c` with the same engine blob · merge base
  `ad2c7dde014e6a105cb23c85020491584c4ee5d2` · ref
  `remotes/origin/fix/atr-short-ask-current-base-20261204` only.
- CHANGED (new files only; nothing else created, modified or deleted):
  - `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261210.md` —
    `75045d0259ce1b55224d44691248a549148cb68a4e044098b54b18de4fa03311` (37,974 B)
  - `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261210.md.sha256` — the digest line above
  - `docs/agent-log/2026-12-10-t012-final-inspection-report.md` and its byte-identical copy
    `ایجنت/agent-log/2026-12-10-t012-final-inspection-report.md` — written once and copied verbatim; a
    file cannot carry its own digest, so the shared digest is recorded in the sidecar
    `docs/agent-log/2026-12-10-t012-final-inspection-report.md.sha256` and its mirror.
- TESTS: `EXECUTED` — five runs, all inside the frozen trees, interpreter Python 3.11.8 / pytest 9.2.0
  from the working project's virtual environment, with `PYTHONDONTWRITEBYTECODE=1` and
  `-p no:cacheprovider` so neither tree gained a file:
  - candidate, `python -m pytest tests/unit/test_backtest.py tests/unit/test_backtest_risk_layer.py -q --collect-only -p no:cacheprovider`
    → exit **0**, 28 + 17 = 45 items collected (matches the 45 marks in the recorded green log)
  - candidate, the recorded green command `… -q -p no:cacheprovider` → exit **0**, one 79-character
    progress line, no count line — the shape and length of the 79-byte `green.log`; the missing count
    is `pyproject.toml:13-16` `addopts = "-q --strict-markers"` plus the command's own `-q` (verbosity −2)
  - candidate, same command with `-o addopts=` → exit **0**, `45 passed in 1.41s`
  - pre-fix tree, `python -m pytest tests/unit/test_backtest.py -q -p no:cacheprovider -o addopts= -k "<the four T-012 tests>"`
    → exit **1**, `4 failed, 24 deselected in 0.69s`
  - pre-fix tree, the four node identifiers passed explicitly → exit **1**, `4 failed`, assertion
    sites `tests/unit/test_backtest.py:243`, `:268`, `:291`, `:312`, identical to the recorded `red.log`
  - environment probe: the default interpreter on PATH is Python 3.13.15 with no importable `pytest`
    (`No module named pytest`, exit 1); nothing was installed
- VERDICT: log verdict `INDEPENDENCE_NOT_ESTABLISHED` · technical verdict `PASS` (C1–C9 all `PASS`;
  two minor and three observational defects; acceptable under T-012 in the narrow candidate-selection
  sense only — G2 stays `IN_PROGRESS`, G9 stays `BLOCKED`)
- EVIDENCE: `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261210.md` —
  `75045d0259ce1b55224d44691248a549148cb68a4e044098b54b18de4fa03311` (37,974 B); sidecar
  `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261210.md.sha256`; this log pair is identical
  by construction (written once, copied verbatim) and its shared digest is recorded in the sidecar
  `docs/agent-log/2026-12-10-t012-final-inspection-report.md.sha256`
- REMAINING:
  - demonstrated independence (separate identity and environment, enforced read-only access,
    independently reproduced manifest) before any verdict is read as an independent inspection;
  - a run record that stands on its own — per-test output or a fresh-environment execution — and
    rebuilt run records with valid counters (the present `passed: 0` / `failed: 0` are unusable);
  - test coverage: `bars_held` and `exit_time_utc` asserted on the stop path, a LONG trigger test on
    BID, the exact target boundary (`<=`), and different spreads on the signal and trigger bars;
  - CI status of the candidate branch is still unavailable; no claim about it was made;
  - no merge and no close while D-061 stands; the five new files above remain uncommitted;
  - `vault/STATUS.md` and `docs/CURRENT_STATE.md` left unchanged on purpose: no stage or status changed.

## Persian summary

گزارش نهایی بازرسی T-012 روی `5afffc2` نوشته و در `docs/evidence/` ذخیره شد، همراه با sidecar هش و این
ورودی لاگ در دو محل. هر نه معیار C1..C9 با شاهد کد، گیت و اجرا `PASS` شد و در مسیر خروج شورت هیچ نقص
رفتاری پیدا نشد. برخلاف بازرسی پیشین، این بار اجرا انجام شد: چهار آزمون T-012 روی موتور پیش‌رفع
`4 failed` با exit 1 (همان خطوط ۲۴۳/۲۶۸/۲۹۱/۳۱۲) و روی نامزد `45 passed` با exit 0. حکم فنی `PASS` است،
اما حکم این ورودی `INDEPENDENCE_NOT_ESTABLISHED` می‌ماند: از شش شرط استقلال، دو شرط برآورده شد و
هویت/محیط جدا، محیط اجرای تازه، منع اثبات‌شدهٔ نوشتن و بازتولید manifest مستقل برآورده نشد. پذیرش T-012
فقط در معنای «انتخاب نامزد مرجع» است؛ G2 همچنان `IN_PROGRESS` و G9 همچنان `BLOCKED`. دو انحراف صریح
اعلام شد: اجرای آزمون‌ها داخل کپی‌های منجمد (به‌دلیل نبود شمارنده در رکوردهای ثبت‌شده) و نوشتن فایل، که
قاعدهٔ ۹ و درخواست مالک آن را لازم می‌کردند؛ هیچ فایل منبع/آزمون/شاهد/snapshot دست نخورد و هیچ اقدام
گیت انجام نشد.
