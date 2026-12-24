# 2026-12-09 — A2 engine: long-side BID/symmetry regression + bundle

- ROLE: Mother Agent + A2 (Backtest Engine) · ACTOR: AutoClaw — **not an independent inspector**
- SCOPE: add discriminating regression coverage for long-side stop evaluation and intrabar ordering.
  Not performed: commit, push, merge, close, rebase, branch switch, worktree change, dependency
  install, MT5 call, order path, any edit to the repository's `src/`.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) · work done in a disposable
  `git archive 5afffc2` snapshot.
- CHANGED:
  - `ایجنت/xauusd-guardian/reports/patches/T012-regression-tests-bundle.patch` — `29999abd811c41f42fcf5cc52c8f7640fb24eba58a3da20bd239d0e7b6b56fff` (4521 B, +65 lines, 2 tests)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — `T-022` added, denominator 22
  - `docs/agent-log/2026-12-09-a2-long-symmetry.md` + byte-identical copy in `ایجنت/agent-log/`
- TESTS (Python 3.11.8 / pytest 9.2.0, snapshot of `5afffc2`):
  - `pytest tests/unit/test_backtest.py tests/unit/test_backtest_stops.py tests/unit/test_backtest_risk_layer.py --tb=no` → **59 passed**, 0 failed, 0 skipped, 2.10 s, exit 0
  - `pytest tests/unit --tb=no` → **1226 passed**, 0 failed, 0 skipped, 67.99 s, exit 0
  - MUTATION (long stop shifted by the spread: `low + 0.02 <= stop`) → `assert 'END_OF_DATA' == 'STOP_LOSS'`, 1 failed, exit 1; engine restored and verified
- VERDICT: `PASS` for the two regression deliverables. `5afffc2` remains **TESTED**, not inspected.
- EVIDENCE:
  - `reports/patches/T012-regression-tests-bundle.patch` — `29999abd811c41f42fcf5cc52c8f7640fb24eba58a3da20bd239d0e7b6b56fff`
  - previous single-test artefacts preserved: `T012-short-tp-test.patch` `64a824e8…9c0d`,
    `T012-intrabar-ambiguity-test.patch` `cd50b2da…543f`
- REMAINING: independent inspection (B-01), broker DST/cost evidence (B-02), Pine source (B-03),
  `main` red (B-04), approval schema (T-015).

## Persian summary

دو شکاف آزمون بسته شد: ابهام درون‌کندلی (اولویت استاپ بر تارگت) و تقارن سمت Long (استاپ روی BID).
هر دو با جهش موتور اثبات شدند — وقتی ترتیب یا سمت قیمت عوض شود، آزمون شکست می‌خورد. با موتور
اصلی ۵۹ و ۱۲۲۶ آزمون سبز است. هیچ شاخه‌ای تغییر نکرد؛ خروجی یک پچ بازبیني‌شدنی است.
