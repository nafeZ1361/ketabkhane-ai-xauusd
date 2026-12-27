# AI_MEMORY/01_STATE — وضعیت فشرده
- محیط: Linux / Python 3.11.2 برای اجرای محلی؛ ماتریس CI اعلام‌شده 3.10/3.12 است.
- فاز: A2.5 remediation + Phase 6 فقط پیش‌ثبت‌شده؛ Phase 5 acceptance و اجرای Phase 6 تأیید نشده‌اند.
- استراتژی: MA 100/400 + فیلتر ۵۰۰ + رژیم + TV Indicators + حلقه بازخورد ML → **DEFERRED (در انتظار OOS معتبر)**.
- هزینه: اسپرد ۳۰ + اسلیپیج ۲ point + سواپ ۰٫۰۱٪/شب (PROVISIONAL)؛ نتایج تازه فقط روی fixture مصنوعی.
- تست: 155 tests passed، 0 failed/errors/skipped؛ پوشش recursive 86.55٪؛ `python scripts/quality.py` PASS.
- UI: سخت‌سازی Host، Content-Type، escaping، نوع trend_window و محدودیت runs بدون افزودن قابلیت اجرا.
- یکپارچگی: ledger ۳۰ رکورد valid؛ دو pin موجود mismatch هستند و `scripts/check_integrity.py` عمداً FAIL می‌دهد.
- موانع: OOS معتبر، منشأ/timezone داده، Guardian/Phase 5 acceptance، و تصمیم مالک برای re-pin.

## گام بعد
تصمیم مالک برای canonical gates/preregistration re-pin و تعیین تکلیف ادغام snapshot مربوط به Guardian؛ سپس CI روی SHA نهایی. هیچ threshold علمی یا مجوز اجرا تغییر نکرده است.
