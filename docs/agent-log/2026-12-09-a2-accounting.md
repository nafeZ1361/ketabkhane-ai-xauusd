# 2026-12-09 — A2 position accounting: three discriminating regression tests

- ROLE: Mother Agent + A2 (Backtest Engine) · ACTOR: AutoClaw — **not an independent inspector**
- SCOPE: final-candle entry, gapped reversal, commission reconciliation on canonical `5afffc2`.
  Not performed: commit, push, merge, close, rebase, branch switch, worktree change, dependency
  install, MT5 call, order path, repository `src/` edit.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) · work in a disposable snapshot.
- CHANGED:
  - `ایجنت/xauusd-guardian/reports/A2_POSITION_ACCOUNTING_20261209.md` (new)
  - `ایجنت/xauusd-guardian/reports/patches/T023-accounting-tests-bundle.patch` — `4f78ca2559dc338347b15620d094322566f50886b89a26c5a57e138417166b04` (8781 B, +137 lines, 5 tests)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — T-023 added, denominator 23
  - `docs/agent-log/2026-12-09-a2-accounting.md` + byte-identical copy in `ایجنت/agent-log/`
- TESTS (Python 3.11.8 / pytest 9.2.0):
  - `pytest tests/unit/test_backtest.py tests/unit/test_backtest_stops.py tests/unit/test_backtest_risk_layer.py --tb=no` → **62 passed**, 0 failed, 0 skipped, 2.10 s, exit 0
  - `pytest tests/unit --tb=no` → **1229 passed**, 0 failed, 0 skipped, 75.80 s, exit 0
  - MUTATION 1 (final-candle guard removed) → `assert (BacktestTrade(...),) == ()`, failed
  - MUTATION 2 (close at signal close instead of next open) → `assert 1 == 2`, failed
  - MUTATION 3 (commission charged twice) → `assert Decimal('-10.10') == (Decimal('-10.04') - Decimal('0.03'))`, failed
  - engine restored and verified byte-identical after every mutation
- VERDICT: `PASS` for the three regression deliverables. `5afffc2` remains **TESTED**, not inspected.
- EVIDENCE:
  - `reports/A2_POSITION_ACCOUNTING_20261209.md`
  - `reports/patches/T023-accounting-tests-bundle.patch` — `4f78ca2559dc338347b15620d094322566f50886b89a26c5a57e138417166b04`
- REMAINING: B-01 inspection, B-02 broker evidence, B-03 Pine source, B-04 main red, T-015 approvals.
  Broker commission basis explicitly **not** assumed — only the engine's accounting contract is proven.

## Persian summary

سه آزمون حسابداری پوزیشن اضافه شد و هر سه با جهش موتور اثبات شدند: حذف گارد کندل آخر باعث باز شدن
معامله می‌شود، بستن در کندل سیگنال تعداد معاملات را می‌شکند، و کسر دوبارهٔ کمیسیون جمع کل را منفی‌تر
می‌کند. مدل کمیسیون بروکر فرض نشد؛ فقط قرارداد حسابداری موتور آزموده شد. ۶۲ و ۱۲۲۹ آزمون سبز است.
هیچ شاخه یا فایلی در مخزن تغییر نکرد؛ خروجی یک پچ بازبینی‌شدنی است.
