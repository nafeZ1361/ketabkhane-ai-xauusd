# گزارش نهایی مهندسی (Final Engineering Audit)

## ۱) وضعیت اولیه پروژه

- فایل‌های مرجع نام‌برده در مأموریت (`XAUUSD_AI_Bot(1).mq5` و `XAUUSD_AI_Bot.ex5`) در مخزن و ورودی مأموریت **یافت نشدند** — شواهد کامل در `PROVENANCE.md`.
- در نتیجه ممیزی «نسخه اصلی» ممکن نبود: `ORIGINAL_AUDIT = BLOCKED`.
- به‌جای ادعای جعلی، یک EA مستقل جدید با تمام الزامات ایمنی مأموریت از صفر پیاده‌سازی شد و با برچسب صریح «پیاده‌سازی مستقل» تحویل داده شد.
- پروژه Guardian (`ایجنت/xauusd-guardian/`) بدون هیچ تغییری باقی ماند؛ شاخه کاری مستقل از `main` است و هیچ Merge انجام نمی‌شود.

## ۲) معماری بررسی‌شده (پیاده‌سازی تحویلی)

```
OnInit ── اعتبارسنجی ورودی‌ها و SymSpec ── ساخت اندیکاتورها ── بازیابی وضعیت از GlobalVariables
OnTick ── RefreshDayAndPeak ── ManageOpenPositions ── IsNewClosedBar ── EvaluateEntry
EvaluateEntry ── Halt? ── Spread/Correlation/News/Session (Fail-Closed)
              ── EvaluateSignal (کندل‌های بسته shift>=1)
              ── شمارش کتاب (باز+Pending) و ریسک تجمیعی
              ── CalcLots (OrderCalcProfit، floor به Step، رد در صورت نامعتبر)
              ── OrderCheck ── OrderSend ── تأیید Retcode
ManageOpenPositions ── ثبت/بازیابی پوزیشن ── PartialClose (مرحله پایدار)
                    ── BreakEven ── Trailing ── اصلاح SL/TP با OrderCheck
OnTradeTransaction ── فقط معامله نهایی پوزیشن ── Net = Profit+Commission+Swap+Fee
                    ── Loss Streak / Halt (پایدار، ضد شمارش دوباره)
```

### مدل سیگنال (همه ورودی‌ها از کندل بسته)

| مدل | ورودی دقیق | رفتار |
|---|---|---|
| Trend | EMA9 در برابر EMA21 روی کندل بسته (shift 1) | ‎+1/−1/0 متقارن |
| Momentum | RSI14 کندل بسته، نگاشت خطی حول ۵۰ با دامنه ‎±7 | در ‎[-1,1] کلمپ |
| Breakout | سقف/کف ‎`InpBreakoutLookback` کندل **قبل از** کندل سیگنال (shift≥2) | بسته‌شدن بالای سقف قبلی ‎+1، زیر کف قبلی ‎−1 |
| Mean Reversion | فاصله Close از EMA21 بر حسب ATR | ‎∓1 در ‎|z|≥1.5، خطی بین آن |
| Volatility | ATR14 (گیت، نه جهت) | ATR بیش از ‎`InpMaxATRAsPercentOfPrice` ⇒ رد |

- Look-Ahead/Repainting: هیچ داده‌ای از کندل جاری یا آینده استفاده نمی‌شود؛ سیگنال فقط روی کندل بسته و یک‌بار در هر کندل تولید می‌شود.
- Breakout: نسخه معیوبِ شامل‌کننده کندل جاری در تست مرجع اثباتاً ناممکن بود (Close ≤ High همان کندل)؛ تعریف تحویلی کندل سیگنال را از محدوده کنار می‌گذارد و با مثال عددی قابل تحقق است.
- `ScorePercent` میانگین موزون نمره در درصد است و **احتمال آماری نیست**؛ هیچ کالیبراسیونی انجام نشده و در کد/لاگ صریحاً «UNCALIBRATED» نام‌گذاری شده است.

## ۳) ایرادهای تأییدشده و ردشده

| موضوع | وضعیت |
|---|---|
| ایرادهای سورس اصلی (فایل ناموجود) | `BLOCKED` — قابل بررسی نبود؛ هیچ ایرادی به نسخه اصلی نسبت داده نمی‌شود |
| ناممکن بودن Breakout در صورت شامل‌کردن کندل جاری در محدوده | `PASS` (اثبات عددی در تست مرجع) — در پیاده‌سازی تحویلی اصلاح شده |
| گرد کردن حجم رو به بالا / حجم پیش‌فرض هنگام خطا | در پیاده‌سازی تحویلی وجود ندارد — `PASS` (مدل+ایستا) |
| شمارش Partial Close به‌عنوان زیان نهایی | در پیاده‌سازی تحویلی وجود ندارد — `PASS` (مدل+ایستا) |
| کامپایل در MetaEditor | `NOT_VERIFIED` — محیط موجود نیست (`COMPILE_STATUS = NOT_VERIFIED`) |
| سودآوری / Strategy Tester | `NOT_VERIFIED` — داده و تستر موجود نیست؛ هیچ نتیجه‌ای جعل نشده |

## ۴) تغییرات و فایل‌ها

فهرست کامل تغییرات پیاده‌سازی نسبت به «هیچ» (چون فایل اصلی نبود) در `BUGFIX_CHANGELOG.md` آمده است. خلاصه: ایجاد شاخه مستقل، سورس جدید ۱۳۳۶ خطی، ۳۵ تست (همه PASS در دامنه مدل/ایستا)، ۷ گزارش، README و `SHA256SUMS.txt`. هیچ فایل Guardian یا `main` تغییر نکرد.

## ۵) تست‌های اجراشده و محدودیت‌ها

جزئیات و جدول هر ۳۴ سناریوی مأموریت در `TEST_REPORT.md`؛ محدودیت‌های باز در `KNOWN_LIMITATIONS.md`.

## ۶) محیط کامپایل و هش خروجی

- محیط کامپایل: موجود نیست ⇒ `COMPILE_STATUS = NOT_VERIFIED`؛ پوشه `compiled/` عمداً فایل EX5 ندارد تا نسخه جعلی ارائه نشود.
- هش SHA-256 سورس و سایر فایل‌ها در `../SHA256SUMS.txt`. هش EX5: **وجود ندارد (تولید نشده)**.

## ۷) نصب و استفاده، تنظیمات ایمنی پیش‌فرض، اجرای تست در Strategy Tester

در `../README.md` آمده است. خلاصه ایمنی: `InpEnableLiveTrading=false` به‌صورت پیش‌فرض؛ بدون تغییر صریح کاربر هیچ سفارشی ارسال نمی‌شود.

## جمع‌بندی سه‌وضعیتی (طبق §18 مأموریت)

| شاخص | وضعیت |
|---|---|
| `ENGINEERING_COMPLETION` | سورس مستقل کامل + تست مدل/ایستا PASS + مستندات کامل؛ **اما کامپایل اثبات نشده** ⇒ تکمیل مهندسی مشروط به کامپایل در MetaEditor |
| `TEST_VALIDATION` | ۳۵/۳۵ تست مدل مرجع و ایستا PASS؛ تست‌های اجرای MQL5/Tester: `BLOCKED` |
| `TRADING_READINESS` | **آماده معامله نیست** (`NOT_READY`) — کامپایل، بک‌تست معتبر و اعتبارسنجی عملکرد انجام نشده‌اند |

## الحاقیه PR #47 (اصلاحات بحرانی)

چهار ایراد بحرانی این دور (جهت OrderCalcProfit، تفسیر PLACED/DONE_PARTIAL به‌ازای عملیات، هویت POSITION_IDENTIFIER در Circuit Breaker، و وضعیت NOT_VERIFIED فیلتر خبر) اصلاح و با ۲۸ تست رگرسیون جدید قفل شدند؛ همچنین علت CI پایه main و راه‌حل فیکسچر مستند شد. متن کامل: `CORRECTIVE_FIXES_PR47.md`. با وجود اصلاحات، `COMPILE_STATUS = NOT_VERIFIED` و `TRADING_READINESS = NOT_READY` بدون تغییر باقی است.

## الحاقیه رند سوم (ممیزی مستقل)

Reconcile بدون تلورانس Step و بر اساس باقی‌مانده دقیق برنامه؛ Namespace کلیدها شامل Login/Server/Symbol/Timeframe/Magic(+Suffix) با مهاجرت غیرمخرب از کلیدهای legacy؛ Netting پیش‌فرض Fail-Closed (حالت انحصاری صریح + عدم شمارش تاریخچه خارجی در Circuit Breaker)؛ Initial Risk ناشناخته هرگز از SL جاری حدس زده نمی‌شود. تست‌ها: ۹۲ تست بسته EA و ۲۱۲ تست سوئیت کامل. جزئیات: `CORRECTIVE_ROUND3.md`. وضعیت کامپایل/آمادگی معامله بدون تغییر: NOT_VERIFIED / NOT_READY.
