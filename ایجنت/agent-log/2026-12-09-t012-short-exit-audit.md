# 2026-12-09 — T-012 short-exit tests audited against the pre-fix engine

- ROLE: Inspector (static, read-only) · ACTOR: independent audit context — separate from the
  implementer; no edit rights over the files under audit were exercised
- SCOPE: the four T-012 discriminator tests in
  `ایجنت/xauusd-guardian/tests/unit/test_backtest.py` at `5afffc2`, judged on their assertions
  and the numbers they encode, plus the three behaviours of fix `e41a55d` they must pin.
  Outside scope: executing the suite, `backtest_stops.py` / `run_stop_backtest`, PR and merge
  state, cost-model provenance. No commit, push, merge, branch switch, worktree change,
  `reset`/`clean`/`stash`, dependency install, MT5 call or order path.
- BASE: branch `fix/w1-timezone-validation` · HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5`
  (unchanged) · worktree `13 M / 0 staged / 122 ??` at 2026-12-09T20:34:59Z · target `5afffc2`
  · target parent `29629ee` · fix commit `e41a55d`
- CHANGED (new files only; nothing under audit was touched):
  - `docs/evidence/T012-SHORT-EXIT-TEST-AUDIT-20261209.md` —
    `c22dc13d6ca9b950c1c098808f55a37d40913ad1b2c2b3db3dfd2d5a3a5585c0` (16823 B)
  - `docs/agent-log/2026-12-09-t012-short-exit-audit.md` + byte-identical copy in
    `ایجنت/agent-log/`
- INPUTS (identified by hash, not by path claim):
  - pre-fix engine `basefile.zip` → blob `32634425aec945595c2cbb249ed8b5bf3aa58ebf`
    = `e41a55d^` (exact)
  - candidate engine `cand.zip` → blob `cb3d2b7c383f6e3206b9ad4938e9f497fcd70910`
    = `5afffc2` = `e41a55d` (exact)
  - frozen test file `5afffc2:…/tests/unit/test_backtest.py` → blob
    `9fe82d44927109f4cff765f5c77f87d9741b499e`; the `cand.zip` copy differs by one blank line
  - the brief's `tests.diff`, `commit.diff` and `cand/` do not exist in the pack; both diffs
    were reconstructed from the two archives and the git history
- TESTS: `NOT_RUN` — static audit by mandate. `python scripts\check_encoding.py` → exit 0,
  `files with mojibake: 0` (for this new evidence file only).
- VERDICT: `PASS` — all four tests are genuine discriminators; each fails on `e41a55d^`,
  established by recomputing every expected price from the fixture constants and the engine
  source. Coverage gaps are recorded in §6 of the evidence file and do not invalidate them.
  Independence: separate context, read-only access to a frozen snapshot, and every expected
  value computed before the implementer's conclusions were read — but no execution was
  performed, so the historical red/green counts are **not** reproduced here and remain
  `UNVERIFIED`.
- EVIDENCE: `docs/evidence/T012-SHORT-EXIT-TEST-AUDIT-20261209.md` —
  `c22dc13d6ca9b950c1c098808f55a37d40913ad1b2c2b3db3dfd2d5a3a5585c0`
- REMAINING:
  - no positive short `TAKE_PROFIT` assertion exists anywhere in the audited file; the short
    target level (`take_profit_price`) is never asserted in any of the three backtest test files.
  - `.work/t012-inspection/red.log` and `green.log` are the same bytes
    (`e2fb11f3c2159e92d49439b7c11beac83539dde6b37d928979510f6941e8e284`) and contain only
    `ERROR: file or directory not found: tests/unit/test_backtest.py` — no test ran in that
    pack, so it supplies no counts; the counts quoted in the earlier T-012 entries are
    unverified from this pack.
  - exit time and exit index are each pinned by a single data point; long/short symmetry and
    slippage magnitude are untested. Owner decision whether to close them before acceptance.
  - owner: `T-012` remains `TESTED`; acceptance still needs a separate execution-capable
    inspection and B-02/B-03/B-04.

## Persian summary

چهار آزمون تمایزدهندهٔ T-012 بازبینی شد و هر چهار واقعاً متمایزکننده‌اند: با محاسبهٔ دستی
روی موتور پیش از وصله (`e41a55d^`) هر چهار شکست می‌خورند. آزمون‌های ۱ و ۳ خروج Short را ثبت
می‌کنند، آزمون ۲ فقط اثبات می‌کند هدف فعال نشود، و آزمون ۴ معاملهٔ Long است. تنها آزمون ۳ شکاف
از روی حد ضرر را پوشش می‌دهد. شکاف‌ها: هیچ آزمونی Take-Profit سمت Short را اثبات نمی‌کند، سطح
هدف Short هیچ‌جا assert نمی‌شود، اسلیپیج و تقارن Long/Short پوشش کامل ندارند، و اندیس/زمان خروج
هر کدام فقط یک نقطهٔ داده دارند. دو فایل red.log و green.log بایت‌به‌بایت یکسان و هر دو فقط
خطای «فایل پیدا نشد» هستند؛ یعنی در آن بسته هیچ آزمونی اجرا نشده است.
