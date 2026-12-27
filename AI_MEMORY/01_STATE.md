# AI_MEMORY/01_STATE — وضعیت فشرده
- محیط: Linux / Python 3.10
- فاز: A2/A2.5 — کاتالوگ اندیکاتورهای تریدینگ‌ویو و حلقه بازخورد یادگیری ماشین ادغام شدند (DEC-2026-029).
- استراتژی: MA 100/400 + فیلتر ۵۰۰ + رژیم + TV Indicators + حلقه بازخورد ML → **DEFERRED (در انتظار OOS معتبر)**
- هزینه: اسپرد ۳۰ + اسلیپیج ۲ point + سواپ ۰٫۰۱٪/شب (PROVISIONAL)
- CI در SHA `29ebfc766a8e16ac89cb7759b4a960eda0d80e85`: Linux Python 3.10/3.11/3.12 هرکدام ۱۹۸ آزمون جمع‌آوری‌شده، ۱۹۸ PASS و بدون Skip؛ Windows Python 3.11 برابر ۱۹۷ PASS و یک Skip پلتفرمی مجاز؛ شکست صفر. پوشش کل ۹۵٫۵۸٪ تا ۹۵٫۶۱٪؛ پوشش `ui/server.py` برابر ۲۷۲/۲۷۲ (۱۰۰٪). گیت‌های CI و Drift سبز. دفتر خطا: ۱۹ مسئله، ۱۶ رفع‌شده، ۳ باز؛ ۴ رویداد رفع append-only. شواهد: `docs/evidence/coverage.md`.
- UI: A2.1 و A2.2 پیاده (A2.2 منجمد طبق DEC-2026-024) + داشبورد تحلیلی وب سبز.
- موانع: OOS 2008–2015 D1 (DEFERRED)، ۰۰۰۲/۰۰۰۶/۰۰۰۷ باز، ۰۰۰۳ حل‌شده.

## گام بعد
تکمیل ماژول اعتبارسنجی آماری A2.5 (ledger/metrics) و تست با سد DSR/PBO بر پایه فیلترهای ML.

## ثبت CI جاری — ۲۰۲۶-۱۲-۲۷ (PR #44)
- شمارش واقعی collection در run `52134527803` برابر **۱۹۴ آزمون** است؛ Linux Python 3.12 با **۱۹۴ passed / ۰ failed / ۰ errors** موفق شد.
- jobهای Linux Python 3.10، Linux Python 3.11 و Windows Python 3.11 هنگام ثبت هنوز در حال اجرا بودند؛ نتیجهٔ کامل ماتریس را تا تکمیل jobها PASS اعلام نکن.
- این شمارش فنی، وضعیت تحقیق را تغییر نمی‌دهد: `STATISTICAL_ACCEPTANCE=BLOCKED` و `EXECUTION_AUTHORIZATION=NONE`.
