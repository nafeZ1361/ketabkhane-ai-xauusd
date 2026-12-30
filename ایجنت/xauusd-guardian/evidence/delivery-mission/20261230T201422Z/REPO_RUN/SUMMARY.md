# SUMMARY — پروژه روی مخزن اجرا شد (Guardian)

پروژهٔ Guardian روی working tree همین مخزن واقعاً اجرا شد:

| اجرا | فرمان | Exit | نتیجه |
|---|---|---|---|
| سوئیت کامل Guardian | `python -m pytest -q` (testpaths=tests، از ریشه Guardian) | 0 | **1265 passed، 2 skipped، 0 failed/errors** (1267 آیتم؛ شمارش از لاگ خام) |
| compileall | `python -m compileall -q src scripts tests` | 0 | تمیز |
| Phase12 gate | `python scripts/phase12_gate.py` | 2 | `BLOCKED` درست و fail-closed با ۶ blocker (لاگ کامل در GATE_LOG.txt) |
| Preflight | `python scripts/preflight.py` | 1 | PASS python/config؛ FAIL terminal_exe (مسیر ویندوزی روی Linux موجود نیست) — بدون هیچ اتصال MT5 |

نکته‌ها:
- ۲ skip مال گاردهای خود پروژه است؛ در این اجرا چیزی توسط ما skip/xfail نشد.
- Gate خروجی exit 2 با `INSPECTOR_PASS_MISSING` و نبود مجوزهای حساب/اجرا — رفتار صحیح fail-closed، نه خطای اجرا.
- Preflight روی Linux به گام terminal_exe رسید و همان‌جا FAIL شد؛ هیچ terminal/MT5‌ای وصل نشد (پکیج MetaTrader5 در محیط نصب نیست).
- وضعیت Git: materialization در working tree است، هنوز commit/push نشده؛ حکم D1 همچنان BLOCKED (exact-head ویندوزی، Inspector، انتشار).
- خط ریشهٔ قدیمی (xauusd_research) دست‌نخورده: 120 تست/2 خطای pre-existing (فیکسچر gitignored غایب) — جدا از Guardian.
