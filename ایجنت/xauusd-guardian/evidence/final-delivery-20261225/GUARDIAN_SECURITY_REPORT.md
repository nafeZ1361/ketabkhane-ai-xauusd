# GUARDIAN_SECURITY_REPORT — Master Execution Mission

## واقعیت دامنه‌ای این درخت
کد Guardian در این درخت (main/PR44/PR45) **وجود ندارد**؛ Phase 5 کامل فقط روی شاخهٔ `origin/work/guardian-phase5-final-closure-20261129` (`1e0c761…`) است و انتقالش تصمیم مالک (O4) است. این گزارش (الف) اثبات می‌کند این درخت هیچ سطح اجرایی/دورزدنی ندارد، (ب) سناریوهای fault/security قابل‌اعمال به کد موجود را با تست پوشش می‌دهد، (ج) سناریوهای مخصوص Guardian را صادقانه `NOT_RUN` (این درخت) اعلام می‌کند.

## (الف) نبود سطح اجرا و نبود دور زدن Guardian
- grep ‏`order_send|order_check|MetaTrader5|mt5\.|account_info|positions_get|place_order` در کل `src`: **خالی**. هیچ مسیر اتصال به بروکر/ترمینال، هیچ ارسال سفارش، هیچ DEMO/LIVE در این درخت نیست.
- ML خروجی‌اش را با `execution_authority: NONE` برچسب می‌زند؛ `predict` فقط احتمال برمی‌گرداند و ورودی نامعتبر را reject می‌کند (`validate_prediction`). هیچ ماژولی نمی‌تواند از مسیر ML یا هر مسیر دیگر اختیار اجرا بگیرد، چون اصلاً مصرف‌کنندهٔ اجرایی در درخت نیست. Brain2 در این درخت غایب است (`NOT_VERIFIED` — MF-18) و هیچ interfaceای برایش تعریف نشده که قابل سوءاستفاده باشد.
- UI فقط روی `127.0.0.1` bind می‌شود، Host allowlist (`127.0.0.1`/`localhost`) دارد، دیتاست فقط داخل `data/`، پروفایل فقط `config/*.json` شناخته‌شده، بدون shell، بدنهٔ POST محدود (`<=8192` بایت)، حداکثر ۲ اجرای هم‌زمان، لاگ HTTP غیرفعال/ساخت‌یافته.

## (ب) سناریوهای fault/security اجراشده روی کد موجود (همه fail-closed + ردیاب‌پذیر)
| سناریو | نتیجه | شاهد |
|---|---|---|
| ورودی NaN/Inf (CSV، پروفایل، فیچر ML، معاملهٔ فیدبک) | reject صریح در مرز، بدون خروجی قابل معامله | MF-01..MF-07 (`test_failclosed_hardening`) |
| بایت غیر UTF-8 / فایل فاسد | `SchemaError`، exit 2 | MF-22 + فازی ۲۰۰ جهش |
| فایل ورودی گمشده / هدر-فقط | `SchemaError`/`INVALID_DATA` exit 2 | `test_cli` + پروب |
| کانفیگ ناقص/کلید غلط/رشتهٔ عددی/NaN در پروفایل و UL رانر | `UnknownSpecError`/`RunnerError` با نام کلید | MF-03, MF-13 |
| دادهٔ خالی برای بک‌تست/ML | `ValueError`/`RunnerError`، بدون false-PASS | MF-08, MF-13 |
| split تک‌کلاسه / دادهٔ ناکافی ML | fail-closed، بدون متریک جعلی | `test_ml012_runner` |
| مصرف پس از اتمام استریم (feed/finish دوباره) | `ValueError` | MF-21 |
| دستکاری پین/هش گیت‌ها (حذف، تغییر، CRLF) | CLI کنترل خروج 1 | Mission 2/3 S/R-set + `test_hash_pins` |
| تلاش مسیر در UI (`../`، پروفایل ناشناخته، Host بیگانه) | 400/403 ساخت‌یافته | `test_ui_hardening` (موجود + MF-11) |
| تایم ناموجود/مبهم DST | reject، نه حدس | `test_timezones` |
| قطع سرویس وابسته (پروفایل/فایل گمشده) | خطای صریح، بدون fallback بی‌صدا | همهٔ مسیرهای بالا |

## (ج) سناریوهای Guardian-اختصاصی — NOT_RUN در این درخت
حذف/دستکاری فایل state و marker، خراب‌کردن ledger، kill وسط نوشتن، recovery ناقص، درخواست تکراری/خارج‌ازترتیب به approval، انقضای زمانی، دستکاری ساعت سیستم در قفل Guardian: **این‌ها روی کد Guardian شاخهٔ مرجع قابل اجراست و در این درخت NOT_RUN است** (کدش این‌جا نیست). پس از انتقال انتخابی O4، همین فهرست باید روی درخت مقصد اجرا و در گزارش جداگانه ثبت شود. وضعیت فازها در این درخت: Phase 5 **NOT_VERIFIED** (وجود فقط روی شاخهٔ Guardian ≠ پذیرش در main)، Phase 6 **NOT STARTED**.

## حکم این بخش
امنیت/ fail-closed کد موجود در این درخت: **PASS با شاهد**. ادعای Guardian Phase 5/6: **بدون تغییر** (NOT_VERIFIED / NOT STARTED)؛ انتقال و ممیزی‌اش در گروی تصمیم O4 مالک.
