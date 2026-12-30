# ممیزی مدیریت ریسک (Risk Management Audit)

دامنه: فقط پیاده‌سازی مستقل این بسته (`src/XAUUSD_AI_Bot_Final.mq5`).
وضعیت‌ها طبق پروتکل مأموریت: PASS با دامنه شاهد مشخص، BLOCKED و NOT_VERIFIED.

## محاسبه حجم — PASS (مدل مرجع) / NOT_VERIFIED (اجرای MQL5)

- مبنا: **Equity** × `InpRiskPercentPerTrade`.
- روش اصلی: `OrderCalcProfit` با **نوع خود پوزیشن** (اصلاح بحرانی PR #47: در نسخه قبلی نوع مخالف پاس داده می‌شد و علامت برعکس/همه معاملات معتبر رد می‌شد) با یک Volume Step و مقیاس به ازای هر ۱ لات؛ تبدیل ارز را بروکر انجام می‌دهد.
- Fallback فقط با Tick Size/Value و فقط وقتی ارز سود = ارز حساب باشد؛ در غیر این صورت رد.
- حجم با `MathFloor` به سمت **پایین** به Volume Step گرد می‌شود (ریسک هرگز رو به بالا گرد نمی‌شود).
- کمتر از حداقل → **رد معامله**؛ هرگز حجم حداقلی/پیش‌فرض خودکار انتخاب نمی‌شود.
- بیشتر از حداکثر → سقف رو به پایین روی `volMax` گام‌به‌گام.
- نامعتبر بودن هر یک از Tick Size، Tick Value، Contract Size، Volume Min/Max/Step یا فاصله SL → رد (`GetSymSpec` در هر مسیر فراخوانی می‌شود).

مثال عددی تأییدشده در تست مرجع: Equity=$10,000، ریسک ۰٫۵٪=$50، SL=$2.00، TickSize=$0.01، TickValue=$1.00 (۱ لات=۱۰۰ اونس) ⇒ زیان هر لات $200 ⇒ حجم 0.25 لات.

## ریسک تجمیعی — PASS (مدل مرجع + ایستا)

قبل از ارسال، `CountOurBook` همه پوزیشن‌ها و سفارش‌های Pending متعلق به (Symbol, Magic) را می‌شمارد و ریسک هر یک در قیمت SL را با `OrderCalcProfit` جمع می‌کند:

- سقف مجموع ریسک باز+Pending+سفارش جدید بر حسب درصد Equity؛
- سقف تعداد پوزیشن باز، Pending، و هم‌جهت‌ها؛
- هر پوزیشن/Pending بدون SL معتبر ⇒ ریسک نامعلوم ⇒ **رد ورود جدید (Fail-Closed)**؛
- سقف‌های روزانه: زیان روزانه از Day-Start Equity، افت از Peak Equity، توقف پس از زنجیره زیان (همه پایدارشده در GlobalVariables).

## کنترل پیش از ارسال — PASS (حضور ایستا) / BLOCKED (اجرای ترمینال)

- `OrderCheck` پیش از هر `OrderSend` (بازار، Pending، بستن جزئی، اصلاح SL/TP)؛
- بررسی `MqlTradeCheckResult.retcode` و تفسیر `MqlTradeResult.retcode` به‌ازای نوع عملیات (`InterpretSendResult`): ‏PLACED برای بازار/خروج جزئی/SLTP موفقیت نیست (فقط جایگذاری Pending با تیکت)، ‏DONE_PARTIAL نیازمند تأیید حجم واقعی ترمینال است، کد صفر/Timeout «مبهم» و هرگز موفقیت تلقی نمی‌شود؛
- چک حاشیه با `OrderCalcMargin` (حداکثر ۹۰٪ Free Margin برای ورود بازار)؛
- انتخاب Filling Mode از `SYMBOL_FILLING_MODE` بروکر (FOK→IOC→Return)؛
- رعایت Stop Level و Freeze Level در SL/TP و اصلاح‌ها؛
- حالت Hedging/Netting در `OnInit` لاگ می‌شود؛ هویت پوزیشن `POSITION_IDENTIFIER` است. در Netting پیش‌فرض ورود و مدیریت **مسدود** است؛ حالت انحصاری نماد (`InpNettingExclusiveSymbolMode`) فقط بدون فعالیت خارجی لحظه‌ای مجاز است و Circuit Breaker تاریخچه دارای Deal خارجی را شمارش نمی‌کند (رند سوم؛ race باقی‌مانده مستند است).

## Fail-Closed — PASS (ایستا)

ورود در موارد زیر رد می‌شود: تیک نامعتبر؛ مشخصات نماد نامعتبر؛ داده/تاریخچه ناکافی؛ خطای محاسبه حجم یا ریسک؛ SL نامعتبر؛ اسپرد بیش‌ازحد؛ همبستگی فعال ولی داده ناقص؛ تقویم خبری فعال ولی خطادار **یا پاسخ صفرِ غیرقابل‌اثبات (`NOT_VERIFIED` — در این مورد ادعای Fail-Closed کامل نمی‌شود، رجوع به `CORRECTIVE_FIXES_PR47.md`)**؛ وضعیت Halt؛ داده سیگنال نامعتبر. «فیلتر خاموش» (`FILTER_OFF`) از «فیلتر فعال ولی غیرقابل محاسبه» (`FILTER_BLOCK`) متمایز است.

## باقی‌مانده

- ریسک واقعی در حساب Netting به‌علت ادغام پوزیشن هم‌نماد با پوزیشن‌های خارجی می‌تواند با برآورد EA متفاوت باشد — در `KNOWN_LIMITATIONS.md` ثبت شده و تست ترمینال لازم دارد: NOT_VERIFIED.
- Slippage در عمل توسط `deviation` محدود می‌شود اما تضمینی نیست: NOT_VERIFIED تا تست تستر.
