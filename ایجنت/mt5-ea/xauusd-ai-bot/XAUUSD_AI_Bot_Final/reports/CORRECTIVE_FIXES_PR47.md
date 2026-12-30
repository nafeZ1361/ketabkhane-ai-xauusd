# اصلاحات مأموریت PR #47 — رفع ایرادهای بحرانی و اعتبارسنجی تکمیلی

این گزارش روی PR #47 (شاخه `arena/76d86df6-ketabkhane-ai-xauusd`) اعمال شده است.
تا رفع این ایرادها PR نسخه قابل‌قبول/ready-to-trade معرفی نمی‌شود و پس از اصلاحات
هم وضعیت `TRADING_READINESS = NOT_READY` باقی است (کامپایل/تستر هنوز BLOCKED).

## ۱) CalcLots: جهت OrderCalcProfit — اصلاح شد

ایراد تأییدشده در کد قبلی: `OrderCalcProfit(closeType...)` با نوع مخالف پوزیشن
فراخوانی می‌شد؛ علامت سود برعکس می‌شد و هر معامله معتبر (BUY با SL پایین‌تر،
SELL با SL بالاتر) به‌اشتباه رد می‌شد (`profitAtSL >= 0`).

اصلاح: `OrderCalcProfit(orderType, _Symbol, testVol, entryPrice, stopLossPrice, profitAtSL)`
با نوع خود پوزیشن. تست‌های جدید (`tests/test_corrective_scenarios.py`):
- BUY ‏(2650→2648) سود ‎−$200/لات؛ SELL ‏(2650→2652) سود ‎−$200/لات — PASS
- هر دو جهت حجم معتبر 0.25 تولید می‌کنند (Equity $10k، ریسک ۰٫۵٪) — PASS
- هندسه نامعتبر (BUY با SL بالای Entry، برعکس برای SELL، فاصله صفر) رد می‌شود — PASS
- رگرسیون: منطق معکوس قبلی در هر دو جهت رد می‌کرد — PASS (قفل رگرسیون)
- حجم زیر حداقل در هر دو جهت رد می‌شود — PASS

دامنه اعتبار: شبیه‌سازی معنای مستند `OrderCalcProfit` در پایتون + قفل ایستا روی سورس.
اجرای واقعی روی بروکر: BLOCKED (بدون MetaEditor/ترمینال).

## ۲) تأیید عملیات — InterpretSendResult به‌ازای نوع عملیات

`VerifySendResult` حذف و با `InterpretSendResult(res, kind, what)` و خروجی
`SendOutcome` جایگزین شد:

| Retcode | Market Open | Pending Place | Full Close | Partial Close | SL/TP |
|---|---|---|---|---|---|
| DONE | موفقیت* | موفقیت | موفقیت | موفقیت* | موفقیت |
| DONE_PARTIAL | PARTIAL_EXECUTED* | AMBIGUOUS | AMBIGUOUS | PARTIAL_EXECUTED* | AMBIGUOUS |
| PLACED | **AMBIGUOUS (هرگز موفقیت نیست)** | موفقیت (با Order Ticket) | AMBIGUOUS | AMBIGUOUS | AMBIGUOUS |
| 0/Timeout/ناشناخته | AMBIGUOUS | AMBIGUOUS | AMBIGUOUS | AMBIGUOUS | AMBIGUOUS |
| سایر خطاها | FAILED | FAILED | FAILED | FAILED | FAILED |

ستاره یعنی: تأیید نهایی فقط با **حجم واقعی ترمینال**. برای Partial Close مرحله
فقط وقتی جلو می‌رود که حجم واقعاً بسته‌شده ‎≥‎ حجم درخواستی باشد؛ در غیر این صورت
`SEND_PARTIAL_UNVERIFIED` + Cooldown پایدار ۵ دقیقه (ضد تکرار کورکورانه) و پس از آن
`ReconcileStageFromVolume` مرحله را از حجم واقعی ترمینال بازاستنتاج می‌کند
(شامل سناریوی Restart بین خروج جزئی و کامل). حجم درخواستی هر مرحله به‌صورت تجمیعی
محاسبه می‌شود تا تلاش مجدد دوباره‌کاری نکند (Idempotent).

سناریوهای تست‌شده (شبیه‌سازی + ایستا): PLACED بازار، DONE، DONE_PARTIAL (تأییدشده/
تأییدنشده)، Timeout/صفر، Partial با تأیید حجم باقی‌مانده، Reconcile پس از Restart.

## ۳) Circuit Breaker با POSITION_IDENTIFIER — اصلاح شد

قبلاً `PositionSelectByTicket(posId)` فرض می‌کرد Ticket پوزیشن با
`DEAL_POSITION_ID` برابر است؛ پس از Partial Close تیکت تغییر می‌کند و این فرض غلط است.
حالا:
- هویت پوزیشن در همه‌جا `POSITION_IDENTIFIER` است (کلیدهای پایدار‎ `POS<identifier>_…`)؛
- بررسی «هنوز باز است؟» با `SelectPositionByIdentifier(DEAL_POSITION_ID)`؛
- تست شبیه‌سازی‌شده: Partial (تیکت 101→202) شمارش نمی‌شود؛ Full Close یک‌بار با
  Net کامل (Profit+Commission+Swap+Fee روی همه Dealها، شامل Deal ورودی) شمارش می‌شود؛
  Restart بین Partial و Final و Replay تراکنش شمارش دوباره ندارد؛ چند Deal یک Identifier تجمیع می‌شود — همه PASS در دامنه شبیه‌سازی.

## ۴) News Filter — محدودیت API صادقانه (NOT_VERIFIED)

قبلاً صفر رویداد = PASS بود. اصلاح: وقتی فیلتر فعال است و تقویم ۰ رویداد برمی‌گرداند،
چون API روی همه بیلدها «هیچ رویدادی نیست» را از «تقویم ناموجود» جدا نمی‌کند، نتیجه
`FILTER_NOT_VERIFIED` است: ورود مسدود می‌شود ولی **ادعای Fail-Closed کامل برای فیلتر
خبر حذف شد** و هرجا این ادعا بود اصلاح شد. خطای صریح API (-1) همچنان BLOCK است.
«فیلتر خاموش» (`FILTER_OFF`) از `NOT_VERIFIED` متمایز باقی ماند. هیچ نتیجه ساختگی تولید نشد.

## ۵) تست‌های واقعی‌تر و دامنه اعتبار

۲۸ تست جدید در `tests/test_corrective_scenarios.py` (مجموع بسته: **۶۳ تست PASS**).
هر تست دامنه‌اش را بالای فایل تصریح می‌کند: شبیه‌سازی معنای مستند MQL5 + قفل ایستا.
سناریوهای ۱ تا ۱۲ مأموریت در جدول `TEST_REPORT.md` (بخش اصلاحات PR #47) نگاشت شده‌اند.
MetaEditor/Strategy Tester در این محیط موجود نیست (`which metaeditor64 wine ...` خالی)
پس اجرای واقعی MQL5 همچنان **BLOCKED/NOT_VERIFIED** و `COMPILE_STATUS` دست‌نخورده است.

## ۶) CI — علت شکست Python 3.10/3.12 و راه‌حل مستقل

- علت: `tests/test_a4_pipeline.py` بدون قید، `data/sample_300k.tsv` (داده بازار ۱۹MB،
  عمداً gitignored با `data/*`) را باز می‌کرد؛ در checkout تمیز CI این فایل وجود ندارد.
- منشأ: **پیش‌موجود در پایه `main`** — همان ارجاع در `main:tests/test_a4_pipeline.py` هست و
  این PR آن را ایجاد نکرده است (شکست CI هر دو پایتون در اولین اجرای PR #47 دیده شد).
- راه‌حل (بدون حذف تست، بدون Skip، بدون داده جعلی، بدون تغییر منطق Guardian):
  اگر فایل بازار محلاً موجود باشد دقیقاً مثل قبل با مسیر ۲۰هزار کندلی اجرا می‌شود؛
  در CI که غایب است از فیکسچر ردیابی‌شده و قطعی `tests/fixtures/synthetic_500.csv`
  (ساخته‌شده با `scripts/make_fixture.py`) استفاده می‌شود تا همان مسیرهای
  pipeline/ledger/verdict روی مقیاس فیکسچر پوشش داده شوند. رفتار مقیاس ۲۰هزار در CI
  **NOT_VERIFIED** باقی می‌ماند (نیازمند فایل بازار واقعی، که نباید وارد Git شود).
- نتیجه محلی آن دور: سوئیت ریشه Guardian **۱۲۰ تست PASS**؛ تست‌های EA (۶۳) جدا اجرا می‌شدند و هنوز در collect ریشه نبودند (این نقص در رند سوم اصلاح و در CORRECTIVE_ROUND3.md شفاف شد).
- **نتیجه CI روی GitHub: PASS در Python 3.10 و 3.12** (run 52795264455 روی کامیت اصلاحی)
  — علت شکست قبلی (نبود فایل بازار gitignored در checkout) با فیکسچر ردیابی‌شده رفع شد؛
  این شکست در پایه main نیز وجود داشت (همان ارجاع بدون قید در `main:tests/test_a4_pipeline.py`).

> توجه: اجرای لوکال تست A4 به `docs/evidence/a4_ledger.jsonl` append می‌کند (رفتار
> طراحی‌شده خود تست)؛ این تغییر اجرایی در کامیت آورده نشده و فایل به حالت مخزن برگردانده شد.

## ۷) فایل‌های اصلی EA

مسیر `../reference-original/` ایجاد شد (فقط README با SHA-256:
`b2adeb52240c453dac2a333888480d35c7c528483003ac4a8a029314a2b2196b`).
فایل‌های اصلی همچنان **دریافت نشده‌اند**؛ هیچ فایلی آنجا قرار نگرفته و پیاده‌سازی
مستقل جایگزین آن‌ها معرفی نمی‌شود.

## وضعیت نهایی پس از این اصلاحات

- `ENGINEERING_COMPLETION`: قوی‌تر شد (۴ ایراد بحرانی رفع + رگرسیون)، هنوز مشروط به کامپایل MetaEditor.
- `TEST_VALIDATION` (آن دور): ۶۳/۶۳ تست بسته + ۱۲۰/۱۲۰ سوئیت ریشه لوکال PASS؛ اجرای MQL5 واقعی BLOCKED. (به‌روزرسانی رند سوم در CORRECTIVE_ROUND3.md)
- `TRADING_READINESS`: **NOT_READY** (بدون تغییر).
