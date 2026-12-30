# گزارش تست (Test Report)

## دامنه و محدودیت صادقانه شواهد

دو لایه تست در این sandbox اجرا شد:

1. **تست مدل مرجع (پایتون)** — `tests/test_reference_model.py`: فرمول‌های محاسبه حجم، برنامه‌ریزی Partial Close، تعریف Breakout، ریسک تجمیعی و حسابداری معامله نهایی را در پایتون آینه‌سازی و با سناریوهای عددی بررسی می‌کند.
2. **تست ایستای سورس** — `tests/test_source_static.py`: وجود کنترل‌های اجباری در متن سورس تحویلی (OrderCheck، تأیید Retcode، Fail-Closed، کلیدهای پایدارسازی، پیش‌فرض خاموش بودن معامله زنده و…) را بررسی می‌کند.

**هیچ‌کدام از این تست‌ها کد MQL5 را اجرا نمی‌کنند.** اجرای واقعی EA، کامپایل، Strategy Tester و تست رفتار در ترمینال در این محیط **ممکن نبود** (MetaEditor/Wine در دسترس نیست) و وضعیت آن‌ها `BLOCKED`/`NOT_VERIFIED` است. PASSهای زیر فقط در دامنه تعریف‌شده هر لایه معتبرند.

## نتیجه اجرا

```
$ python -m pytest tests/
106 passed   (python 3.11.2, pytest 9.2.0, venv ایزوله /tmp) — +۱۳ تست تحلیل شکاف رند چهارم (test_gap_round4.py)؛ جزئیات در GAP_ANALYSIS_ROUND4.md
سوئیت کامل ریشه مخزن پس از اصلاحات این شاخه در این دور دوباره اجرا نشده است؛ عدد ۲۲۶ فقط در صورت PASS ماندن ۱۲۰ تست Guardian و ۱۰۶ تست EA انتظار می‌رود (ROOT_SUITE = NOT_VERIFIED).
```

اجرا در ابتدا ۲ شکست واقعی در تست مرجع آشکار کرد (Tick Value اشتباه در سناریو و جمع خالص اشتباه) که اصلاح و دوباره اجرا شدند؛ هر دو اصلاح در changelog ثبت شده‌اند.

## جدول تست‌ها (مطابق §10 مأموریت)

| # | تست | روش | نتیجه | شواهد |
|---|---|---|---|---|
| 1 | محاسبه حجم در ریسک‌های مختلف | مدل مرجع | PASS | `test_lot_basic_risk_math` ($50 risk، زیان/لات $200 → 0.25) |
| 2 | حجم کمتر از حداقل مجاز | مدل مرجع | PASS | `test_lot_below_min_rejected_not_defaulted` → رد، بدون حجم پیش‌فرض |
| 3 | حجم دقیقاً برابر حداقل | مدل مرجع | PASS | `test_lot_exactly_min_allowed` |
| 4 | مرز Volume Step (گرد کردن رو به پایین) | مدل مرجع | PASS | `test_lot_floored_to_step_never_up` |
| 5 | حجم بیشتر از Max Volume | مدل مرجع | PASS | `test_lot_capped_down_at_max` (سقف رو به پایین) |
| 6 | Stop Loss نامعتبر | مدل مرجع + ایستا | PASS | `test_invalid_specs_rejected`؛ در MQL5 فاصله صفر رد می‌شود |
| 7 | مشخصات نماد نامعتبر | مدل مرجع | PASS | Tick/Contract/Volume صفر → رد |
| 8 | Tick Value صفر | مدل مرجع | PASS | `loss_per_lot_tick` → None |
| 9 | Tick Size صفر | مدل مرجع | PASS | `loss_per_lot_tick` → None |
| 10 | خطای OrderCheck | ایستا | PASS (حضور کنترل) / اجرای زنده BLOCKED | `CheckTradeRequest` قبل از هر `OrderSend` |
| 11 | رد سفارش | ایستا | PASS (حضور کنترل) / BLOCKED زنده | `InterpretSendResult` به‌ازای نوع عملیات؛ PLACED/صفر/Timeout ≠ موفقیت بازار |
| 12 | سفارش تکراری | منطق کندل جدید | PASS (مدل) / BLOCKED زنده | `IsNewClosedBar` + پایداری LastSignalBar |
| 13 | Pending و محدودیت تعداد | مدل + ایستا | PASS (مدل) | شمارش `pendingOrders` در `CountOurBook` |
| 14 | ریسک تجمیعی چند پوزیشن | مدل مرجع | PASS | `test_aggregate_risk_*` (باز+Pending+جدید ≤ سقف) |
| 15 | Partial Close حجم 0.01 | مدل مرجع | PASS | برنامه نامعتبر → Skip امن مرحله (نه حجم غیرمجاز) |
| 16 | Partial Close حجم 0.02 | مدل مرجع | PASS | بستن 0.01، باقی 0.01 |
| 17 | Partial Close حجم 0.03 | مدل مرجع | PASS | بستن 0.01 (floor)، باقی 0.02 |
| 18 | شکست Partial Close | منطق مرحله | PASS (مدل) / BLOCKED زنده | مرحله فقط پس از موفقیت تأییدشده جلو می‌رود |
| 19 | Restart با پوزیشن باز | پایدارسازی GV | PASS (ایستا) / BLOCKED ترمینال | بازیابی InitRisk/InitVol/Stage از GlobalVariables |
| 20 | بازیابی مرحله خروج جزئی | پایدارسازی | PASS (ایستا) / BLOCKED ترمینال | کلید `POS<identifier>_Stage` در namespace نمونه |
| 21 | بازیابی Peak Equity | پایدارسازی | PASS (ایستا) / BLOCKED ترمینال | کلید `PeakEquity` |
| 22 | بازیابی Daily Start Equity | پایدارسازی | PASS (ایستا) / BLOCKED ترمینال | کلید `DayStartEquity` + DayKey |
| 23 | زنجیره زیان | مدل مرجع | PASS | فقط زیان نهایی (معامله کاملاً بسته) می‌شمارد |
| 24 | زیان خالص با کمیسیون/Swap/Fee | مدل مرجع | PASS | $20 −3 −3 −1.5 −0.2 = $12.30 |
| 25 | داده ناقص Correlation | Fail-Closed | PASS (ایستا) / BLOCKED زنده | فعال+داده ناقص → `FILTER_BLOCK` |
| 26 | داده ناقص News | Fail-Closed | PASS (ایستا) / BLOCKED زنده | خطای تقویم → BLOCK؛ صفر رویداد → هشدار (محدودیت مستند) |
| 27 | Spread غیرعادی | Fail-Closed | PASS (ایستا) / BLOCKED زنده | سقف اسپرد + گارد اسپرد لحظه‌ای نسبت به میانگین |
| 28 | داده تاریخی ناکافی | Fail-Closed | PASS (مدل/ایستا) | `CopyRates/CopyBuffer` ناکافی → بدون معامله |
| 29 | کندل جدید / ضد سیگنال تکراری | مدل | PASS | یک تصمیم در هر کندل بسته |
| 30 | BUY و SELL جداگانه | مدل مرجع | PASS | `test_score_symmetric` |
| 31 | Breakout عددی | مدل مرجع | PASS | تعریف جدید قابل تحقق؛ تعریف معیوب (شامل کندل جاری) ناممکن بودن اثبات شد |
| 32 | قطع/وصل داده | — | BLOCKED | نیازمند ترمینال و فید زنده؛ در کد: تیک نامعتبر → توقف ورود |
| 33 | تغییر مشخصات نماد | — | BLOCKED | نیازمند اجرای ترمینال؛ در کد: اعتبارسنجی مجدد specs در هر مسیر |
| 34 | خطای ارسال/بستن سفارش | ایستا | PASS (حضور کنترل) / BLOCKED زنده | OrderCheck+Retcode در هر ۴ مسیر ارسال |

## موارد BLOCKED و اقدام لازم برای رفع

| مانع | اقدام لازم |
|---|---|
| کامپایل و Strategy Tester (`COMPILE_STATUS = NOT_VERIFIED`) | نصب MetaTrader 5/MetaEditor روی ویندوز یا Wine؛ کامپایل، ذخیره لاگ، تولید EX5 واقعی و هش آن |
| اجرای زنده MQL5 (تست‌های 10، 18–22، 32–34 در ترمینال) | محیط ایزوله + حساب دمو/تستر اختصاصی این پروژه (نه حساب کاربر فعلی) |
| ارزیابی عملکرد تاریخی | فایل تاریخچه معتبر نماد/تایم‌فریم از Strategy Tester؛ سپس اجرای پروتکل `STRATEGY_VALIDATION.md` |

## نگاشت سناریوهای اصلاحی PR #47 (دستور پنجم)

| # | سناریو | روش اجرا در این دور | دامنه اعتبار | نتیجه |
|---|---|---|---|---|
| 1 | حجم BUY | شبیه‌سازی علامت + قفل ایستا | منطق/معنای مستند، نه اجرای بروکر | PASS |
| 2 | حجم SELL | همان | همان | PASS |
| 3 | علامت زیان OrderCalcProfit | شبیه‌سازی هر دو جهت + رگرسیون جهت معکوس | همان | PASS |
| 4 | رد حجم < حداقل | مدل مرجع هر دو جهت | محاسباتی | PASS |
| 5 | OrderSend با PLACED | شبیه‌سازی InterpretSendResult | منطق تفسیر Retcode | PASS |
| 6 | خروج با DONE | شبیه‌سازی + تأیید حجم | منطق | PASS |
| 7 | خروج با DONE_PARTIAL | شبیه‌سازی تأیید/عدم‌تأیید حجم واقعی | منطق | PASS |
| 8 | نتیجه مبهم/Timeout | شبیه‌سازی (retcode 0) | منطق | PASS |
| 9 | Partial Close + حجم باقی‌مانده | شبیه‌سازی + Cooldown/Reconcile | منطق | PASS |
| 10 | POSITION_IDENTIFIER | شبیه‌سازی ترمینال (تغییر تیکت) + ایستا | منطق هویت | PASS |
| 11 | زنجیره زیان بدون Partial | شبیه‌سازی CircuitBreaker، چند Deal، Restart | منطق | PASS |
| 12 | News بدون دسترسی تقویم | شبیه‌سازی سه‌حالته: خطا/صفر/رویداد | منطق فیلتر | PASS (NOT_VERIFIED برای صفر) |

اجرای واقعی هر ۱۲ سناریو در MetaEditor/Strategy Tester: **BLOCKED** (محیط موجود نیست).

## تحلیل شکاف رند چهارم

۱۳ تست جدید در `tests/test_gap_round4.py`: هم‌ترازی زمانی همبستگی (نه اندکسی)، رویداد خبری خوانا‌نشده ⇒ NOT_VERIFIED، OrderCheck فقط retcode=0 (مستند MQL5)، نه DONE/PLACED، انتقال مطمئن Pending به پوزیشن، Prune به‌روش collect-first (با اثبات پرش روش قدیمی)، و برابری کامل SHA256SUMS با درخت فایل‌ها. جزئیات و محدودیت‌ها: `GAP_ANALYSIS_ROUND4.md`.


## اصلاحیه پس از ممیزی مستقل کامیت f7ca293

در بازبینی مستند رسمی MQL5 مشخص شد `MqlTradeCheckResult.retcode` برای `OrderCheck`
موفق برابر `0` است؛ `TRADE_RETCODE_DONE` مقدار 10009 مربوط به پاسخ اجرای درخواست
است. شرط و تست رند چهارم که فقط DONE را می‌پذیرفتند اشتباه بودند و اصلاح شدند.
همچنین `OpenPendingOrder` اکنون `ORDER_FILLING_RETURN` را صریحاً انتخاب می‌کند.
این اصلاحات هنوز نیازمند اجرای مجدد CI و کامپایل واقعی MetaEditor هستند؛ تا آن زمان
کامپایل `NOT_VERIFIED` و آمادگی معامله `NOT_READY` باقی می‌ماند.
