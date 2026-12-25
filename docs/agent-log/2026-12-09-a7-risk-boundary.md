# 2026-12-09 — A7 firewall risk: mutation sweep + defence-in-depth tests

- ROLE: Mother Agent + A7 (Risk & Safety) · ACTOR: AutoClaw — **not an independent inspector**
- SCOPE: mutation-test every fail-closed guard in `guardian/firewall/risk.py`, then close the one gap
  the sweep exposed. Not performed: commit, push, merge, close, rebase, branch switch, dependency
  install, MT5 call, order path, repository `src/` edit.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) · canonical snapshot `5afffc2`.
- CHANGED:
  - `ایجنت/xauusd-guardian/reports/A7_RISK_BOUNDARY_20261209.md` (new)
  - `ایجنت/xauusd-guardian/reports/patches/T024-firewall-defence-in-depth-tests.patch` — `1f6975efbc5114ca6635d6495238df33861bb5d7c7d6b56fb87b903c84cef97c` (3831 B, new file, 80 lines)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — T-024 added, denominator 24
  - `docs/agent-log/2026-12-09-a7-risk-boundary.md` + byte-identical copy in `ایجنت/agent-log/`
- TESTS (Python 3.11.8 / pytest 9.2.0):
  - mutation sweep, 10 mutants against `test_firewall_risk.py` → **9 killed, 1 survived**
    (`proposed_risk > risk_budget`; 13/13 still green)
  - `pytest tests/unit/test_firewall_risk_defence_in_depth.py` → **3 passed**, 0.33 s, exit 0
  - `pytest tests/unit/test_firewall_risk.py tests/unit/test_firewall_risk_defence_in_depth.py tests/unit/test_risk_sizing.py` → **67 passed**, 0.95 s, exit 0
  - MUTATION A (delete the budget guard) → `AssertionError: assert True is False`, exit 1
  - MUTATION B (`authorized: bool = True` added to the decision) → field-set assertion fails, exit 1
  - engine restored byte-identical after every mutant
- VERDICT: `PASS` for the deliverable. Risk *policy* remains undefined by the owner; `G8` stays
  `IN_PROGRESS`; trading authorization `NONE`.
- EVIDENCE:
  - `reports/A7_RISK_BOUNDARY_20261209.md`
  - `reports/patches/T024-firewall-defence-in-depth-tests.patch` — `1f6975efbc5114ca6635d6495238df33861bb5d7c7d6b56fb87b903c84cef97c`
- REMAINING: B-01 inspection; B-06 risk policy values (capital, risk %, daily/weekly limits);
  B-02 broker evidence; B-03 Pine source; B-04 main CI.

## Persian summary

به‌جای ساختن نقص فرضی، هر ده نگهبان fail-closed را یکی‌یکی حذف کردم و آزمون‌ها را اجرا کردم: نه
نگهبان کشته شدند و یکی زنده ماند — بررسی بودجهٔ ریسک، چون از طریق API عمومی دست‌نیافتنی است
(defence in depth). برای همان یکی آزمونی ساختم که با جایگزینی محاسبهٔ مجدد، مسیرش را اجبار می‌کند؛
حذف نگهبان آن را می‌شکند. همچنین ثابت شد که تصمیم «در محدودهٔ ریسک» هیچ سطح مجوزدهی/سفارش ندارد.
هیچ مقدار سیاستی (سرمایه، درصد ریسک، حد ضرر روزانه) اختراع نشد.
