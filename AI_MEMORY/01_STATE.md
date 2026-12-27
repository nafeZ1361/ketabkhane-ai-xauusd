# AI_MEMORY/01_STATE — وضعیت فشرده
- محیط: Linux / Python 3.10
- فاز: A2/A2.5 — کاتالوگ اندیکاتورهای تریدینگ‌ویو و حلقه بازخورد یادگیری ماشین ادغام شدند (DEC-2026-029).
- استراتژی: MA 100/400 + فیلتر ۵۰۰ + رژیم + TV Indicators + حلقه بازخورد ML → **DEFERRED (در انتظار OOS معتبر)**
- هزینه: اسپرد ۳۰ + اسلیپیج ۲ point + سواپ ۰٫۰۱٪/شب (PROVISIONAL)
- CI SHA `ac171e3cd6712ec4eb03e335630f6de3094b65a8`: Linux Python 3.10/3.11/3.12 هرکدام ۱۹۵ آزمون جمع‌آوری‌شده، ۱۹۵ PASS و بدون Skip؛ Windows Python 3.11 برابر ۱۹۴ PASS و یک Skip پلتفرمی مجاز؛ شکست صفر؛ پوشش ۹۵٫۳۸٪ تا ۹۵٫۴۱٪؛ Drift و همهٔ گیت‌ها PASS. شواهد: `docs/evidence/coverage.md`. UI server coverage: ۲۶۸/۲۷۲ (۹۸٫۵۳٪).
- UI: A2.1 و A2.2 پیاده (A2.2 منجمد طبق DEC-2026-024) + داشبورد تحلیلی وب سبز.
- موانع: OOS 2008–2015 D1 (DEFERRED)، ۰۰۰۲/۰۰۰۶/۰۰۰۷ باز، ۰۰۰۳ حل‌شده.

## گام بعد
تکمیل ماژول اعتبارسنجی آماری A2.5 (ledger/metrics) و تست با سد DSR/PBO بر پایه فیلترهای ML.

## ثبت CI جاری — ۲۰۲۶-۱۲-۲۷ (PR #44)
- شمارش واقعی collection در run `52134527803` برابر **۱۹۴ آزمون** است؛ Linux Python 3.12 با **۱۹۴ passed / ۰ failed / ۰ errors** موفق شد.
- jobهای Linux Python 3.10، Linux Python 3.11 و Windows Python 3.11 هنگام ثبت هنوز در حال اجرا بودند؛ نتیجهٔ کامل ماتریس را تا تکمیل jobها PASS اعلام نکن.
- این شمارش فنی، وضعیت تحقیق را تغییر نمی‌دهد: `STATISTICAL_ACCEPTANCE=BLOCKED` و `EXECUTION_AUTHORIZATION=NONE`.
