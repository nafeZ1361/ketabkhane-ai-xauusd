# هدف پروژه XAUUSD Guardian — منشور مادر و نقشه اجرایی

> نسخه: 1.1  
> تاریخ تدوین: 2026-12-05  
> مخزن: `nafeZ1361/ketabkhane-ai-xauusd`  
> محدوده: `ایجنت/xauusd-guardian`  
> وضعیت این سند: **سند راهبری پیشنهادی برای بازبینی مالک؛ نه مجوز ادغام، فعال‌سازی یا معامله**

---

## 1. مأموریت و تعریف موفقیت

Guardian یک سامانه کنترل‌پذیر، ممیزی‌پذیر و fail-closed برای پژوهش و در آینده ارزیابی محدود معاملات XAUUSD است. هدف، ساخت یک «سیستم تصمیم‌یار و کنترل ریسک» است؛ نه رباتی که صرفاً سیگنال تولید کند یا بدون کنترل معامله بزند.

موفقیت پروژه فقط با سود یک بک‌تست تعریف نمی‌شود. پروژه زمانی موفق است که:
1. داده و منشأ آن قابل ردیابی و اعتبارسنجی باشد.
2. منطق سیگنال، ریسک، اندازه موقعیت و کنترل دسترسی از هم جدا باشند.
3. رفتار سامانه قطعی، قابل تکرار، قابل توضیح و fail-closed باشد.
4. خطا، داده ناقص، مجوز نامعتبر یا وضعیت نامعلوم به توقف امن منجر شود.
5. همه تغییرات با تست‌های مناسب، شواهد هش‌شده و بازرسی مستقل ارزیابی شوند.
6. هیچ مدل ML، عامل هوشمند یا ماژول جانبی نتواند Risk Engine یا Firewall را دور بزند.
7. هیچ‌گاه قبولی فنی به‌جای تأیید مالک یا مجوز اجرا استفاده نشود.

**اصل پایه:** ابتدا صحت و ایمنی، سپس قابلیت، بعد کارایی؛ سودآوری فقط پس از اثبات کیفیت داده، هزینه‌ها، اجرای واقع‌بینانه و ارزیابی خارج از نمونه قابل بررسی است.

## 2. حدود اختیار و ممنوعیت‌های قطعی

### 2.1 وضعیت مجاز فعلی
- پژوهش آفلاین، تحلیل داده، توسعه کد، تست مصنوعی و بک‌تست فقط در محیط پژوهشی مجاز است.
- اتصال MT5 برای دریافت قیمت/کندل فقط پس از اجازه صریح مالک برای همان task read-only، ثبت scope و تعیین نماد/بازه مجاز انجام شود؛ بدون چنین اجازه‌ای هیچ اتصال MT5 برقرار نشود. هیچ API حساب یا سفارش فراخوانی نشود. داده خام و دیتابیس بزرگ و هر فایل بیش از ۵ مگابایت در Git ثبت نشوند.
- هر PR مستقل، Draft در صورت ناتمام بودن، و بدون ادغام تا طی فرایند تأیید.

### 2.2 ممنوعیت‌ها
- LIVE و CONTEST مطلقاً ممنوع.
- **اجرای سفارش در scope این پروژه مطلقاً ممنوع است؛** هیچ سفارش واقعی یا آزمایشی، حتی روی DEMO، نباید ساخته، آماده‌سازی، ارسال، ویرایش، لغو یا بسته شود. فراخوانی order_send، order_check یا ساخت trade request ممنوع است؛ وجود کد تاریخی/غیرفعال مجوز استفاده از آن نیست.
- DEMO فقط محیط داده/پژوهش است؛ اتصال معاملاتی و فعال‌سازی اجرای DEMO مجاز نیست. تغییر این مرز فقط با منشور جدید و تصمیم مستقل مالک قابل بررسی است و از این سند مجوز نمی‌گیرد.
- Inspector فقط snapshot کد و شواهد مجاز را می‌خواند؛ حق خواندن MT5، حساب، Balance/Equity، معاملات یا اسرار را ندارد.
- هیچ رمز، توکن، کلید، داده شخصی، داده خام حجیم یا خروجی حساس در commit، log، artifact عمومی یا گزارش منتشر نشود.
- force-push، حذف شاخه، بازنویسی تاریخچه، تغییر ACL/ruleset یا ادغام PR بدون مجوز صریح ممنوع.
- هیچ مقدار ریسک، کمیسیون، اسلیپیج، منطقه زمانی، مجوز یا تأیید مالک نباید حدس زده یا جعل شود.

### 2.3 چهار وضعیت مستقل
هر گزارش باید این چهار مورد را جداگانه نشان دهد:
1. **پیاده‌سازی:** کد/مستند نوشته شده است.
2. **اعتبارسنجی فنی:** تست و CI روی SHA مشخص PASS شده‌اند.
3. **بازرسی مستقل:** Inspector مستقل روی همان snapshot و با هویت/محیط مستقل PASS داده است.
4. **تأیید و اختیار مالک:** تصمیم انسانی معتبر و جداگانه ثبت شده است.

هیچ‌کدام از این چهار مورد جای دیگری را نمی‌گیرد. عبارت‌هایی مانند «آماده اجرا» بدون مشخص کردن هر چهار وضعیت ممنوع است.

## 3. معماری مرجع

جریان منطقی پیشنهادی:

`منبع قیمت/کندل فقط‌خواندنی → Adapter → Data Contracts & Validation → Feature Contracts → Strategy → Risk Engine → Policy/Authorization → Firewall → خروجی تصمیم/رد + Audit؛ این جریان هیچ اتصال معاملاتی یا مسیر سفارش ندارد`

مسیرهای جانبی:
- Evidence & Audit: ثبت ورودی/خروجی، تصمیم، علت رد، نسخه سیاست، هش داده و هش کد.
- Research Pipeline: پاک‌سازی مجاز و مستند، تقسیم زمانی، walk-forward، بک‌تست و ارزیابی آماری.
- Monitoring: پایش سلامت داده، اتصال، تأخیر، spread، ساعت، freshness و وضعیت Kill Switch؛ بدون اقدام معاملاتی.
- ML Research: آزمایش جداگانه و غیرحاکم بر Risk/Firewall.
- Second Brain: لایه بازیابی دانش و حافظه پروژه؛ مستقل از مسیر اجرای معامله.

### 3.1 مرزبندی ماژول‌ها
- **Adapter:** تنها مرز دریافت داده بازار؛ کمینه‌سازی دسترسی و read-only. اتصال معاملاتی، خواندن داده مالی حساب بدون A-04 و هر مسیر سفارش خارج از scope است.
- **Contracts:** مدل‌های typed، schema/version، واحدها، زمان UTC، دامنه عددی و اعتبارسنجی.
- **Data Quality:** freshness، gaps، duplicates، ordering، OHLC invariants، spread و symbol identity.
- **Feature Engine:** فقط ویژگی‌های قابل محاسبه در زمان تصمیم؛ عدم نگاه به آینده.
- **Strategy:** تولید Signal و reason code؛ بدون دسترسی مستقیم به حساب، سفارش یا Firewall.
- **Risk Engine:** مستقل از Strategy؛ رد یا محدود کردن تصمیم بر اساس سیاست تأییدشده.
- **Firewall:** آخرین مرز اعتبارسنجی؛ رد/قبول تصمیم پژوهشی، بررسی مجدد policy، Kill Switch و ثبت audit. در scope فعلی به broker order API یا مسیر اجرای سفارش متصل نیست.
- **Inspector:** ابزار/هویت مستقل و read-only؛ نباید توسط همان اجراکننده قابل دستکاری یا self-approve شود.

### 3.2 سیاست fail-closed
در هر یک از شرایط زیر تصمیم باید رد شود: داده stale یا ناقص، نماد/واحد نامعلوم، ساعت غیرقابل اعتماد، spread یا هزینه نامعلوم در جایی که برای تصمیم لازم است، مجوز منقضی/نامعتبر، سیاست ناسازگار، ریسک محاسبه‌نشده، Kill Switch فعال، خطای IPC، replay، schema ناشناخته، هش ناهماهنگ یا نبود شواهد لازم.

## 4. نقشه فازها و ترتیب اجرای کلان

این نقشه، ترتیب راهبری است. وضعیت واقعی هر فاز فقط با بررسی آخرین SHA، گزارش‌ها، تصمیم‌ها و PR همان فاز تعیین می‌شود؛ شماره فاز به‌تنهایی اثبات تکمیل نیست.

| فاز | موضوع | خروجی قابل قبول |
|---|---|---|
| 0 | شناسایی و ممیزی اولیه | نقشه مخزن، ریسک‌ها، وابستگی‌ها، شکاف‌ها و تصمیم‌های باز |
| 0.5 | تطبیق و رفع تعارض | فهرست blockers، مالک هر مورد و معیار بسته‌شدن |
| 1 | بنیاد و قراردادهای پایه | قراردادهای داده/زمان/نماد، امنیت پایه، تست و ثبت تصمیم |
| 2 | داده بازار | منشأ، مجوز، ساعت، کیفیت، هزینه و قرارداد داده قابل ممیزی |
| 3 | تحلیل و استراتژی | استراتژی قطعی، سیگنال قابل توضیح و تست‌های مستقل |
| 4 و 4b | زیرساخت و آماده‌سازی | وابستگی‌های hermetic، بسته‌بندی و پیش‌نیازهای ممیزی |
| 5 | Firewall، F1–F8 | مرز fail-closed، مجوز، ریسک مجدد، IPC، Kill Switch، audit و تست خصمانه |
| 6 | بک‌تست آفلاین قطعی | موتور event-driven، هزینه‌ها، گزارش تکرارپذیر و محدودیت‌های روشن |
| 7 | پایش read-only | health/alerts محلی بدون دسترسی معاملاتی یا اقدام خودکار |
| 8 | ترکیب fail-closed | ترکیب کنترل‌شده اجزا با مرزهای اختیار ثابت |
| 9 | ممیزی مستقل Phase 8 | گزارش مستقل، یافته‌ها و تعیین MUST-FIX/ADVISORY |
| 10 | اصلاح یافته‌های ممیزی | بستن MUST-FIXها و ثبت یافته‌های باقیمانده |
| 11 | ارزیابی read-only آمادگی DEMO | بررسی فنی/امنیتی بدون اتصال معاملاتی و بدون مجوز اجرا |
| 12 | گیت‌های مرزی DEMO و پژوهش ریسک | گیت‌های مالک، داده، سیاست ریسک و Inspector؛ account read و اجرای سفارش همچنان غیرفعال/ممنوع |
| 13 | فقط در پروژه/منشور مستقل آینده | خارج از scope این منشور؛ نیازمند تصمیم مالک و بازبینی مستقل جدید، بدون مجوز ضمنی از این سند |
| بعدی | بهبودهای پژوهشی و Second Brain | فقط پس از تثبیت مبنا و بدون تغییر اختیار Guardian |

### 4.3 جزئیات اجرایی فازهای 0 تا 4b

#### Phase 0 — Reconnaissance
1. فهرست کامل شاخه‌ها، PRها، workflowها، فایل‌های راهنما، قراردادها، تست‌ها و تصمیم‌ها را با SHA برداشت کنید.
2. تمام entry pointها، dependencyها، adapterها و سطوح دسترسی را شناسایی کنید.
3. نقشه data-flow و trust-boundary بسازید؛ محل احتمالی MT5، account read، order API و secretها را مشخص کنید.
4. وضعیت هر قابلیت را DONE/INCOMPLETE/UNKNOWN و هر مانع را با شاهد ثبت کنید.
5. خروجی: inventory، architecture map، risk register، decision register و فهرست سؤال‌های مالک.
6. تست/بازرسی: بازبینی کامل فهرست فایل‌ها، جست‌وجوی APIهای حساس، تست‌های مرزی پایه و تأیید مستقل صحت inventory.

#### Phase 0.5 — Reconciliation
1. تناقض میان اسناد، تصمیم‌ها، PRها و واقعیت کد را شناسایی کنید.
2. برای هر تناقض، دو منبع متعارض، SHA، تاریخ، مالک تصمیم و اثر آن را ثبت کنید.
3. شواهد جدیدتر را صرفاً به‌خاطر تاریخ جدیدتر قبول نکنید؛ زنجیره تأیید و scope باید معتبر باشد.
4. هر مورد را RESOLVED/ACCEPTED RISK/OPEN/BLOCKED/SUPERSEDED طبقه‌بندی کنید.
5. خروجی: resolution register و تصمیم‌های اصلاحی؛ هیچ تصمیم مالکانه را عامل فنی جعل نکند.
6. تست/بازرسی: یک بازبین مستقل باید هر مورد بسته‌شده را به سند/کد/هش اصلی برگرداند.

#### Phase 1 — Foundation
1. محیط Python hermetic و نسخه دقیق Python/OS را تعیین کنید.
2. dependencyها را pin و hash کنید؛ offline install و عدم استفاده از system-site-packages را اثبات کنید.
3. schemaها، typed contracts، خطاهای استاندارد، logging و redaction را تعریف کنید.
4. symbol identity، account/company gate و fail-closed defaults را تثبیت کنید.
5. مرز MT5 را به adapter محدود کنید؛ تست AST/import boundary مانع نشت آن به domain شود.
6. storage/migration باید transaction-safe، reversible فقط در شرایط مجاز و دارای integrity checks باشد.
7. خروجی: foundation package، preflight، قراردادها، test suite، manifest و تصمیم پذیرش.
8. تست: unit/contract، positive/negative، import boundary، storage migration/reversal، redaction، mutation، full suite و Inspector با هویت جدا.

#### Phase 2 — Market Data
1. symbol دقیق، contract size، digits، tick size/value، volume min/max/step، execution mode و currency را از منبع معتبر ثبت کنید.
2. provenance، مجوز، سرور، حساب/محیط، روش استخراج، بازه و SHA فایل خام را ثبت کنید.
3. ساعت سرور، UTC، local و DST را با probeهای چندزمانی و اسناد رسمی cross-check کنید؛ یک offset لحظه‌ای قانون تاریخی نیست.
4. timestamp خام را حفظ و UTC را در ستون مستقل بسازید؛ هیچ تبدیل دوباره یا sort/fill/repair پنهانی انجام ندهید.
5. gaps، duplicates، ordering، OHLC invariants، spread، session و حجم را گزارش کنید.
6. M5/H1 را با aggregation deterministic از M1 بسازید و مرز کندل‌ها را تست کنید.
7. هزینه‌ها (commission/spread/slippage/swap) را برای همان حساب/نوع حساب/نماد/دوره مستند کنید؛ UNKNOWN را UNKNOWN نگه دارید.
8. خروجی: immutable raw manifest، normalized database، data-quality report و broker-spec report.
9. تست/بازرسی: timestamp boundaries، DST، market closures، malformed rows، hash verification، aggregation، source-license review و مستقل‌سازی جمع‌آوری‌کننده از بازبین.

#### Phase 3 — Analysis / Strategy
1. هدف، فرضیه و دامنه استراتژی را قبل از مشاهده نتایج ثبت کنید.
2. تمام indicatorها و featureها را تعریف کنید؛ زمان قابل دسترس بودن هر داده مشخص باشد.
3. تصمیم فقط با کندل بسته‌شده؛ اجرای فرضی زودتر از next eligible event ممنوع.
4. signal schema شامل direction، timestamp، reason codes، invalidation و expiry باشد.
5. Strategy به حساب، MT5، Risk Engine state یا order API دسترسی مستقیم نداشته باشد.
6. baseline ساده و deterministic بسازید؛ پیچیدگی و پارامترها را مرحله‌ای اضافه کنید.
7. خروجی: strategy specification، feature contract، reference fixtures و گزارش فرضیه.
8. تست: known-answer، no-look-ahead، closed-bar, regime/boundary، invalid inputs، repeatability، ablation و مستقل‌سازی ارزیابی.

#### Phase 4 — Risk
1. واحدها و فرمول‌های sizing را تعریف کنید؛ Decimal و broker contract specification معتبر لازم است.
2. فاصله stop، tick value، currency conversion، lot step و rounding را جداگانه اعتبارسنجی کنید.
3. سرمایه تخصیص‌یافته، Balance/Equity، open risk و P/L را از هم تفکیک کنید؛ هیچ account read بدون A-04.
4. سیاست عددی فقط با تصمیم مالک؛ پیشنهاد یا fixture نباید به limit فعال تبدیل شود.
5. خروجی: pure Risk Engine، typed risk contract، reject reasons و risk test matrix.
6. تست: min/max/step، rounding، stop distance، gaps، هزینه‌ها، aggregate exposure، stale/missing/inconsistent inputs، daily/weekly limits، mutation و independent boundary revalidation.

#### Phase 4b — Monte Carlo
1. فرضیات توزیع بازده، ترتیب معاملات، هزینه‌ها، وابستگی‌ها و sample size را ثبت کنید.
2. ورودی‌ها باید از مجموعه معاملات معتبر و بدون OOS leakage باشند؛ synthetic data فقط برای آزمون روش است.
3. سناریوهای bootstrap/sequence، loss streak، drawdown، tail risk و uncertainty را جدا کنید.
4. seed، نسخه کد، dataset/trade-list hash و config ثبت شود.
5. خروجی: deterministic simulation report و sensitivity/uncertainty summary؛ نه مجوز یا اثبات سودآوری.
6. تست: seed reproducibility، edge distributions، empty/degenerate samples، bounds، numerical stability، mutation و Inspector مستقل.

### 4.1 فاز 5: چک‌لیست F1 تا F8
- **F1 — قرارداد Firewall:** schema، version، نوع‌ها، timestamp، payload و رد ورودی نامعتبر.
- **F2 — Policy و Authorization:** مجوز معتبر، scope، انقضا، replay protection و رد پیش‌فرض.
- **F3 — Risk revalidation:** محاسبه مستقل ریسک در مرز؛ عدم اعتماد به خروجی Strategy.
- **F4 — Worker و IPC:** فرایند محدود، launcher معتبر، احراز پیام، nonce/sequence و مقابله با replay.
- **F5 — Kill Switch:** پایدار، fail-safe، حالت latch، بازیابی فقط با مجوز مالک؛ هیچ flatten/cancel خودکار.
- **F6 — Execution boundary:** در این فاز اجرای سفارش غیرفعال؛ هیچ order path قابل استفاده ایجاد نشود.
- **F7 — Audit و redaction:** ثبت tamper-evident، حذف اسرار و جلوگیری از خاموش‌کردن redaction.
- **F8 — Verification:** تست خصمانه، mutation، regression، full suite، compile و Inspector مستقل.

هر F باید ورودی/خروجی، threat model، معیار پذیرش، تست مثبت/منفی، mutation، شواهد و SHA هدف خود را داشته باشد. امتیاز هر F فقط بعد از Inspector PASS روی snapshot دقیق ثبت می‌شود.

### 4.2 فازهای 6 تا 12: معیارهای اختصاصی
- **Phase 6:** اجرای قطعی و آفلاین؛ fill timing مشخص، spread، commission، slippage، stop/target، gap، stop-first ambiguity، هزینه و محدودیت مدل. نتیجه بدون provenance و هزینه معتبر، مرجع نیست.
- **Phase 7:** پایش read-only؛ stale tick، spread، اتصال، ساعت، session، data gaps و Kill Switch. هشدارها نباید به سفارش یا تغییر حساب منجر شوند.
- **Phase 8:** اتصال ماژول‌ها با fail-closed؛ اثبات اینکه هیچ ماژول بالادستی قادر به دور زدن Firewall نیست.
- **Phase 9:** ممیزی مستقل از snapshot منجمد Phase 8؛ Inspector نباید ابزار مورد ممیزی را به‌عنوان ابزار مستقل خودش استفاده کند.
- **Phase 10:** هر یافته باید شناسه، شدت، شاهد، اصلاح، تست بازتولید، تست عدم بازگشت و تصمیم بسته‌شدن داشته باشد.
- **Phase 11:** آمادگی فنی با پذیرش رسمی یکسان نیست؛ گیت‌های مالک/هویت باید مستقل بمانند.
- **Phase 12:** هویت و امضای مالک، A-04، قرارداد داده حساب، سیاست ریسک، Trusted Attestation و Inspector باید دقیقاً برای همان SHA قابل اثبات باشند. PASS یک workflow عمومی جایگزین Trusted Attestation مصرف‌شده در گیت محلی نیست.

## 5. استاندارد چرخه توسعه برای هر تغییر

هیچ تغییر کد یا مستند مهمی بدون چرخه زیر کامل محسوب نمی‌شود:

1. **تعریف مسئله:** مشکل، اثر، دامنه، خارج از دامنه و خطرات.
2. **ثبت تصمیم:** Decision ID، مالک تصمیم، تاریخ، گزینه‌ها، دلیل انتخاب و وضعیت (PROPOSED/ACCEPTED/REJECTED/DEFERRED).
3. **معیار پذیرش قبل از کدنویسی:** ورودی/خروجی، رفتار مجاز، رفتار ممنوع و آزمون‌پذیری.
4. **طرح تهدید و failure modes:** ورودی خصمانه، قطع ارتباط، داده stale، خطای ساعت، تکرار پیام، خرابی فایل و دستکاری.
5. **پیاده‌سازی کوچک و متمرکز:** یک PR برای یک موضوع؛ عدم ترکیب تغییرات مستقل.
6. **تست واحد و قرارداد:** مرزها، نوع‌ها، واحدها، timezone، rounding و خطاها.
7. **تست مثبت:** مسیر معتبر و خروجی مورد انتظار.
8. **تست منفی:** ورودی ناقص/نامعتبر، مجوز غایب، حالت stale، خطای سیستم و رد امن.
9. **تست مرزی و property-based:** صفر، منفی، بیشینه، کمینه، دقت اعشاری، overflow، DST و تغییر ترتیب.
10. **تست regression:** بازتولید باگ قبلی و اطمینان از عدم بازگشت.
11. **Mutation testing:** تغییر عمدی شرط/عملگر/اعتبارسنجی باید توسط تست‌ها کشف شود؛ mutation زنده و توضیح‌نداده‌شده مانع PASS است.
12. **تست امنیتی/خصمانه:** تزریق فیلد، mapping خصمانه، path traversal، replay، race، log leakage و bypass.
13. **Full suite و کیفیت:** pytest کامل، lint/type checks در صورت تعریف، coverage و compileall.
14. **CI exact-head:** نتیجه باید به همان SHA مربوط باشد؛ نتیجه merge-preview را با raw head اشتباه نگیرید.
15. **Freeze:** snapshot، فهرست فایل‌ها، manifest، SHA-256، نسخه Python/OS/dependencies و دستور اجرای تست.
16. **Inspector مستقل:** اجرای جداگانه، read-only، هویت مستقل، ابزار مستقل و بررسی source integrity.
17. **ثبت verdict:** PASS/FAIL/BLOCKED/INDEPENDENCE_NOT_ESTABLISHED با دلیل و شواهد.
18. **تصمیم ادغام:** فقط PR، قواعد محافظت main، حداقل یک بازبین انسانی مستقل و تأیید لازم.
19. **بازرسی پس از ادغام:** SHA ادغام‌شده، CI مجدد، تطبیق فایل‌ها و بررسی عدم تغییر ناخواسته.
20. **به‌روزرسانی وضعیت:** PROJECT_STATE، تصمیم‌ها، changelog و نقشه گام بعد.

### 5.1 قالب استاندارد PR
هر PR باید داشته باشد:
- مسئله و انگیزه؛
- دامنه و خارج از دامنه؛
- فایل‌ها/ماژول‌های تغییرکرده؛
- threat model و اثر امنیتی؛
- معیارهای پذیرش؛
- تست‌های اجراشده با دستور، نسخه، تعداد و نتیجه؛
- CI run ID و SHA دقیق؛
- گزارش mutation؛
- manifest و SHA-256 شواهد؛
- نتیجه Inspector مستقل یا عبارت صریح «هنوز انجام نشده»؛
- ریسک‌های باقیمانده؛
- وضعیت مجوز مالک؛
- عبارت روشن «بدون مجوز اجرا/معامله».

### 5.2 استاندارد نگارش کد
- Python-first؛ کد ساده، typed، قابل تست و با وابستگی کم.
- منطق کسب‌وکار در pure functionها؛ I/O در adapterهای باریک.
- استفاده از Decimal برای محاسبات مالی و گرد کردن مطابق tick/lot step مستند.
- زمان داخلی UTC و timezone-aware؛ تبدیل نمایشی فقط در لایه نمایش.
- واحد هر مقدار صریح باشد: price، points، pips، lot، USD، seconds.
- خطاها typed و fail-closed؛ exception خام یا silent fallback ممنوع.
- هیچ network/MT5/account surface در ماژول‌های domain/backtest/Inspector.
- قراردادها نسخه‌دار؛ تغییر ناسازگار با migration و تست همراه باشد.
- dependencyها pin و hash شوند؛ نصب آفلاین و قابل بازتولید حفظ شود.
- log ساختاریافته، redacted و فاقد secret/raw account data.
- نام‌گذاری، docstring و پیام خطا باید علت رد را روشن کنند.
- هیچ تستی به فایل محلی ignored، بازار باز، اینترنت یا حساب واقعی وابسته نباشد؛ از fixture مصنوعی deterministic استفاده شود.

## 6. استاندارد داده و اعتبارسنجی بروکر

### 6.1 زنجیره منشأ
برای هر dataset ثبت شود:
- منبع، مالک/ارائه‌دهنده، مجوز و حق استفاده/بازنشر؛
- نماد دقیق و مشخصات قرارداد؛
- حساب/سرور فقط در حد مجاز و بدون اطلاعات حساس؛
- timeframe، بازه، روش استخراج و زمان استخراج؛
- timezone اعلام‌شده، timezone اثبات‌شده، DST و روش تبدیل؛
- تعداد رکورد، اولین/آخرین timestamp، gaps، duplicates، ترتیب و malformed rows؛
- SHA-256 فایل خام و نسخه parser؛
- هزینه‌های مرتبط و منبع رسمی هر عدد.

### 6.2 قواعد داده
- داده خام را sort/fill/interpolate/repair نکن مگر یک مرحله جدا، مستند و قابل بازتولید ایجاد شود؛ نسخه خام حفظ شود.
- هیچ کندل مفقودی با حدس ساخته نشود.
- timestamp خام، timezone منبع و timestamp UTC در فیلدهای جدا ثبت شوند.
- M5/H1 از M1 فقط با قاعده تجمیع مشخص و تست‌شده ساخته شوند.
- OHLC invariants، spread، volume، symbol و session بررسی شوند.
- داده با provenance ناقص برای exploratory analysis قابل استفاده است، اما برای evidence-grade ranking یا ادعای سودآوری نیست.

### 6.3 وضعیت شواهد Aron در تاریخ تدوین
- دیتاست پژوهشی Aron M1: 3,234,040 ردیف؛ بازه 2017-10-02 تا 2026-12-04 12:38؛ فایل خام محلی/ignored؛ SHA-256 ثبت‌شده: `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af`.
- DB اصلاح‌شده UTC در فایل جدید ساخته شده؛ DB قبلی دست‌نخورده باقی مانده؛ M1=3,234,040 و M5=647,746؛ SHA-256 ثبت‌شده DB با پیشوند `2cb882e6`.
- probe ساعت در نمونه ثبت‌شده server=UTC+2 و PC local=UTC+4:30 بوده؛ این نمونه به‌تنهایی قانون تاریخی DST را برای تمام سال‌ها ثابت نمی‌کند.
- اسناد عمومی Aron برای دوره‌های مشخص GMT+2/GMT+3 را پشتیبانی می‌کنند؛ کل تاریخچه timezone هنوز به‌طور کامل اثبات نشده است.
- کمیسیون Standard در سند عمومی، لزوماً کمیسیون حساب DEMO حاضر را ثابت نمی‌کند؛ کمیسیون قابل اعمال به DEMO تا زمان اثبات نوع حساب UNKNOWN است.
- spread متغیر و session باید از داده/مشخصات معتبر زمان اجرا استخراج شوند، نه ثابت فرض شوند.

### 6.4 دیتاست‌های تاریخی غیرقابل رتبه‌بندی
سه مجموعه تاریخی قبلی (Golden Library CSV، FTMO CSV و CSV محلی چندمیلیون‌ردیفی) تا زمانی که provenance، license، broker/server، timezone، price convention و هزینه‌های هر فایل مستقلاً اثبات نشوند، برای رتبه‌بندی evidence-grade و ادعای عملکرد مجاز نیستند. هش و جزئیاتشان باید از گزارش PR #26 و فایل‌های گزارش اصلی گرفته شود؛ این منشور جایگزین manifest آن‌ها نیست.

## 7. استاندارد بک‌تست و ارزیابی استراتژی

- مرجع زمانی و fill convention قبل از اجرا ثابت و ثبت شود.
- تصمیم روی کندل بسته‌شده؛ ورود زودتر از زمان مجاز ممنوع.
- look-ahead، leakage، survivorship و overlapping OOS ممنوع.
- Walk-forward باید train/validation/OOS مستقل با purge/embargo داشته باشد؛ test windowها نباید هم‌پوشانی ناخواسته داشته باشند.
- Short position با ASK بسته می‌شود؛ triggerهای stop/target سمت short باید در quote space مربوط به ASK با spread همان کندل سنجیده شوند. Long exit در BID.
- هزینه‌ها شامل spread، commission، slippage، swap/financing در صورت کاربرد، gaps و latency/partial fill در صورت امکان مدل‌سازی شوند. هر هزینه نامعلوم صریحاً UNKNOWN بماند.
- stop-first در برخورد هم‌زمان SL/TP یا سیاست محافظه‌کارانه از پیش ثبت شود.
- bars_held باید از index واقعی خروج محاسبه شود، نه index ورود.
- حداقل آزمون: spread stress، cost stress، slippage stress، gap، zero range، ATR invalid, missing bars, DST, opposite signal, end-of-data.
- بک‌تست deterministic باشد: ورودی و تنظیم یکسان → خروجی و digest یکسان.
- گزارش باید trades، expectancy، PF، drawdown، exposure، costs، trade distribution، confidence intervals و limitations را شامل شود؛ metric منفرد مبنای پذیرش نیست.
- هیچ نتیجه‌ای بدون SHA دیتاست، SHA کد، config، timezone، cost model و log اجرا معتبر نیست.
- نتیجه قبلی مبتنی بر تبدیل UTC اشتباه/دوگانه یا فرض هزینه صفر، superseded/invalid است و نباید به‌عنوان نتیجه مرجع تکرار شود.

### 7.1 معیار پذیرش بک‌تست مرجع
1. provenance و license پذیرفته شده؛
2. timezone و DST برای کل بازه قابل دفاع؛
3. symbol/contract/tick/lot specification ثبت شده؛
4. spread و commission و slippage دارای منبع یا سناریوی محافظه‌کارانه صریح؛
5. ATR و SL/TP در BID/ASK صحیح؛
6. no look-ahead و no leakage با تست مستقل؛
7. OOS دست‌نخورده و از پیش تعریف‌شده؛
8. اجرای تکرارپذیر و هش‌شده؛
9. CI exact-head و Inspector PASS؛
10. نتایج منفی/ضعیف نیز بی‌کم‌وکاست گزارش شوند.

## 8. سیاست ریسک و سرمایه

Risk Engine باید ماژولار و مستقل از Strategy باشد. ورودی‌های بالقوه (فقط پس از مجوز جداگانه):
- Balance و Equity؛
- سرمایه تخصیص‌یافته به Guardian، جدا از کل حساب؛
- پوزیشن‌های باز و ریسک تجمیعی؛
- سابقه معاملات و P/L معاملاتی؛
- واریز/برداشت، جدا از سود/زیان معامله؛
- فاصله stop، volatility/ATR، regime، کیفیت سیگنال؛
- spread، commission، slippage و correlation/exposure.

قواعد:
- داده stale، متناقض یا ناقص → رد.
- سود تحقق‌یافته نباید خودکار سقف ریسک روزانه/هفتگی را بالا ببرد.
- افزایش سرمایه ناشی از واریز با سود معاملاتی یکی نیست.
- ریسک پوزیشن جدید باید با open risk، daily/weekly loss، drawdown و هم‌زمانی سنجیده شود.
- سقف lot، stop distance، max concurrent positions و circuit breaker باید policy-based و نسخه‌دار باشد.
- خبر، spread غیرعادی، volatility غیرعادی، gap، اتصال/clock خراب و هزینه نامعلوم می‌توانند circuit breaker باشند.
- هر policy عددی باید صاحب تصمیم، تاریخ، دامنه، واحد، مبنای محاسبه، تست و امضای معتبر داشته باشد.

**اعداد تأییدنشده:** 0.25% صرفاً پیشنهاد قبلی بوده و تأییدشده نیست. مثال روزانه 20 دلار نیز نمونه بحث بوده و سیاست مصوب نیست. هیچ‌کدام را به‌عنوان limit فعال کدنویسی نکنید. A-04، مجوز خواندن داده مالی حساب، risk policy و execution authorization تا زمان ثبت تأیید معتبر همچنان مسدود فرض شوند.

### 8.1 سناریوهای تست ریسک
- زیان روزانه/هفتگی و افت سرمایه؛
- چند معامله باز و aggregate risk؛
- loss streak؛
- واریز/برداشت جدا از P/L؛
- سود قبلی و سپس زیان جدید؛
- stale/missing/inconsistent Balance/Equity؛
- stop بسیار دور، lot rounding، min/max/step؛
- gap/slippage/spread spike؛
- correlation و exposure هم‌جهت؛
- Kill Switch فعال، reset بدون مجوز و تلاش برای bypass.

## 9. پژوهش، ML و بهینه‌سازی

### 9.1 اصل جداسازی
ML حق ندارد به‌طور مستقیم سفارش صادر کند، Risk Engine را تغییر دهد، Firewall را دور بزند یا مجوز بسازد. خروجی ML فقط می‌تواند یک feature/score پژوهشی یا پیشنهاد غیرقابل‌اجرا باشد؛ پذیرش آن نیازمند ارزیابی مستقل و سیاست مصوب است.

### 9.2 چارچوب ارزیابی
- baseline ساده و deterministic قبل از مدل پیچیده؛
- feature contract و closed-bar only؛
- labelها و horizonها از قبل ثبت شوند؛
- train/validation/OOS زمانی، purge/embargo و عدم overlap؛
- leakage audit، permutation/ablation، calibration و class imbalance؛
- مقایسه با baseline و base rate؛
- معیار اقتصادی بعد از هزینه، نه accuracy صرف؛
- multiple-testing و selection bias؛
- walk-forward و final OOS فقط یک‌بار؛
- مدل، feature list، dataset hash، seed، dependency و config ثبت شود؛
- خروجی NOT-TRADABLE یک نتیجه معتبر است و نباید برای سبز نشان دادن مدل پنهان شود.

### 9.3 ترتیب بهینه‌سازی
1. صحت داده و ساعت؛
2. صحت fill و spread سمت long/short؛
3. تست ATR و stop/target؛
4. جلوگیری از leakage و overlap در OOS؛
5. cost model و stress tests؛
6. experiment ledger و reproducibility؛
7. feature contracts؛
8. baseline ML و ارزیابی خارج از نمونه؛
9. مدل‌های پیچیده فقط در صورت برتری پایدار و قابل تکرار؛
10. بهینه‌سازی پارامترها فقط پس از ثبت grid و کنترل multiple testing.

XGBoost/LightGBM/RandomForest/CatBoost و مدل‌های دیگر گزینه پژوهشی‌اند، نه تصمیم معماری قطعی. PyTorch/DNN نباید پیش‌فرض یا وابستگی زودهنگام شود. هیچ مدل جدیدی تا زمانی که داده، benchmark و OOS معتبر نشده‌اند وارد مسیر تصمیم نمی‌شود.

### 9.4 زیرساخت پژوهشی موجود/در حال بررسی
- UTC chronological splits و embargo؛
- expanding-window walk-forward planner؛
- append-only SHA-256 hash-chained experiment ledger؛
- closed-bar/no-look-ahead feature contracts؛
- pre-registered ML evaluation protocol؛
- ATR-SMA edge tests؛
- short-side ASK trigger/fill correction؛
- OOS overlap rejection؛
- malformed-input hardening برای ML protocol و ledger.

وجود PR یا کد به معنی PASS نیست؛ برای PRهای #29 تا #33 نتیجه exact-head CI و تست مستقل باید جداگانه بررسی شود.

## 10. Second Brain — پروژه مستقل و پس از تثبیت Guardian

Second Brain یک پروژه جدا برای حافظه معنایی/رویه‌ای/تجربی است؛ نباید به مسیر اجرای Guardian وابسته یا متصل شود تا زمانی که قرارداد و مجوز جداگانه تصویب شود.

لایه‌های پیشنهادی:
- **Semantic:** مفاهیم، قراردادها، معماری، تعریف‌ها.
- **Procedural:** روش‌ها، runbookها، مراحل تست و بازرسی.
- **Episodic:** تصمیم‌ها، خطاها، incidentها، نتایج آزمایش و درس‌آموخته‌ها.

هر رکورد باید provenance، timestamp، منبع، confidence، نسخه schema، مالک و وضعیت تأیید داشته باشد. fact، hypothesis، proposal و accepted decision باید از هم جدا باشند. حافظه نباید فرضیه را به واقعیت تبدیل کند. قابلیت حذف/اصلاح، deduplication، retrieval evaluation، access control و redaction لازم است.

شروع پیاده‌سازی سنگین، PyTorch یا vector DB پیش از تعریف schema، سنجه retrieval و نیاز واقعی ممنوع است. ابتدا Markdown/JSON Schema و نمونه‌های امن؛ سپس benchmark بازیابی؛ بعد انتخاب تکنولوژی.

## 11. پایش، عملیات و قابلیت اطمینان

پایش فقط read-only است و باید موارد زیر را پوشش دهد:
- freshness آخرین quote/bar؛
- اتصال و heartbeat؛
- clock drift و server/local/UTC؛
- spread و volatility غیرعادی؛
- gaps و کیفیت داده؛
- وضعیت policy و Kill Switch؛
- disk/log integrity و خطاهای پردازش؛
- سلامت وابستگی‌ها و نسخه‌ها.

هر alert باید severity، زمان UTC، منبع، مقدار مشاهده‌شده، threshold مصوب، اقدام مجاز و وضعیت acknowledgement داشته باشد. هیچ هشداردهنده‌ای نباید خودسرانه معامله را باز/بسته یا حساب را تغییر دهد. watchdog مستقل و notification delivery فقط با طراحی و مجوز جداگانه بررسی شوند.

## 12. امنیت، زنجیره تأمین و نگهداری

- threat model به‌روز برای هر مرز اعتماد.
- least privilege؛ جداسازی developer، runner و Inspector.
- Inspector non-admin و بدون حق نوشتن روی snapshot.
- dependency lock با hash؛ offline install و pip check.
- secrets از environment امن؛ هرگز در repository/log.
- redaction اجباری و تست‌شده؛ API/config نتواند آن را خاموش کند.
- tamper-evident audit و manifest؛ hash به‌تنهایی هویت/رضایت مالک را ثابت نمی‌کند.
- backup و recovery فقط با روش غیرمخرب و تست‌شده.
- نگهداری داده با retention policy؛ عدم حذف خام/قدیمی بدون تصمیم ثبت‌شده.
- Git: branch protection، PR-only، حداقل یک reviewer انسانی مستقل، no force-push، no branch deletion، no direct push to main.
- CI باید روی نسخه‌های Python هدف و محیط‌های مشخص اجرا شود؛ نتیجه merge preview با exact PR head تفکیک شود.

## 13. شواهد، تصمیم‌ها و دفتر وضعیت

هر ادعا باید قابل ردیابی به:
- commit SHA؛
- PR و branch؛
- workflow run ID؛
- test command و خلاصه log؛
- artifact و SHA-256؛
- manifest؛
- Inspector report و هویت/روش استقلال؛
- Decision ID و approval record.

قالب وضعیت:
- **PASS:** فقط برای همان scope و همان SHA.
- **FAIL:** تست/بازرسی شکست خورده.
- **BLOCKED:** پیش‌نیاز یا اختیار موجود نیست.
- **PENDING:** هنوز اجرا نشده.
- **INDEPENDENCE_NOT_ESTABLISHED:** بررسی مستقل واقعی اثبات نشده.
- **SUPERSEDED:** سند/نتیجه قدیمی با نسخه جدید جایگزین شده؛ نگهداری شود اما برای ادعای فعلی استفاده نشود.

درصد پیشرفت باید دو بخش داشته باشد:
1. کار فنی انجام‌شده/پذیرفته‌شده؛
2. موانع جاری مالک، داده، مجوز یا محیط.
ایده‌های آینده نباید درصد تکمیل فعلی را بالا ببرند.

## 14. وضعیت ثبت‌شده در زمان تدوین — نیازمند تطبیق نهایی

این بخش عکس لحظه‌ای است و جای ممیزی هر PR را نمی‌گیرد.

| موضوع | وضعیت قابل مشاهده در سوابق | احتیاط |
|---|---|---|
| شاخه قدیمی Phase 5 | بدون تغییر نسبت به مقایسه قبلی؛ PR #8 باز و Draft | مبنای ادامه کار نیست |
| Phase 5 | PRهای بعدی #14/#15 گزارش F1–F8 و 100/100 دارند | هنوز Draft/unmerged؛ وضعیت ادغام جداست |
| Phase 6 | PR #19 گزارش Inspector PASS و تست‌های ثبت‌شده دارد | Draft/unmerged؛ محدوده offline |
| Phase 7 | PR #17 گزارش Inspector PASS دارد | Draft/unmerged و read-only |
| Phase 8 | PR #18 گزارش پذیرش snapshot دارد | Draft/unmerged |
| Phase 9 | ممیزی مستقل Phase 8 با D-053 در PR #23 تکمیل شده: AUDIT_COMPLETE_WITH_FINDINGS؛ 9 MUST-FIX و 1 ADVISORY | PR #23 باز و Draft؛ PR #27 یک کار پیگیری/ابزار ممیزی تازه است و نباید با verdict اصلی D-053 اشتباه شود |
| Phase 10 | PR #24 گزارش رفع 9 MUST-FIX و PASS دارد؛ D-054 ثبت شده | Draft/unmerged؛ Phase 1 advisory باقی مانده |
| Phase 11 | وضعیت جاری در PROJECT_STATE: **ACCEPTED — D-056** پس از D-055 owner acceptance و Inspector run 46922086061 | متن اصلی PR #25 و یکی از کامنت‌های قدیمی‌تر، وضعیت قبلی BLOCKED را بازتاب می‌دهند؛ D-056 و PROJECT_STATE جدیدترند و مبنای فعلی‌اند |
| Phase 12 | PR #26 Draft/open؛ Inspector روی PR head `56a9cb6...` با verdict PASS و `ELIGIBLE_FOR_OWNER_REVIEW`؛ CIهای Python و Guardian روی merge-preview بوده‌اند | در PROJECT_STATE پژوهشی، candidate جدیدتر `266e4e45...` با CI/Inspector فنی PASS گزارش شده؛ A-04، سیاست عددی ریسک، Trusted Attestation جاری و مجوز اجرا همچنان مسدودند |
| PR #29 | جلوگیری از overlap در walk-forward | PR باز و غیر Draft؛ برای SHA فعلی `1fc50b0b6ab076b7baf03a134a8f6efdaa481540` در فهرست runهای بازیابی‌شده CI ثبت نشد؛ NOT VERIFIED |
| PR #30 | اصلاح ASK برای short و bars_held | Draft/open؛ Guardian CI، Test & Evidence Gate و Phase 11 fixtures روی exact head `d8cda47d4e6fd2077328c8613ba7b53a5c08693c` موفق؛ Inspector مستقل باید جدا بررسی شود |
| PR #31 | اعتبارسنجی ML protocol | Draft/open؛ Guardian CI، Test & Evidence Gate و Phase 11 fixtures روی exact head `46e6ab241323994e66f3b24aca56801ab9af645b` موفق؛ Inspector مستقل باید جدا بررسی شود |
| PR #32 | اعتبارسنجی experiment ledger | Draft/open؛ Guardian CI، Test & Evidence Gate و Phase 11 fixtures روی exact head `5f958613c52dd35476092c9b81dc58002e512321` موفق؛ Inspector مستقل باید جدا بررسی شود |
| PR #33 | انتقال اصلاح short ASK به شاخه پژوهش فعلی | Draft/open؛ Guardian CI، Test & Evidence Gate و Phase 11 fixtures روی exact head `29629ee8a07587ef594ab7b3f47accc4add2ccb8` موفق؛ Inspector مستقل باید جدا بررسی شود |
| PR #23 | گزارش ممیزی Phase 9 و ثبت D-053 | Draft/unmerged؛ 9 MUST-FIX به Phase 10 منتقل شدند |
| PR #34 | منشور مادر فارسی، پرامپت اجرایی و گزارش بازرسی | Draft/open/unmerged؛ Guardian CI روی آخرین head `49abb6cc8ffafa44566b30bfa6eb32b31a5cc77b` SUCCESS؛ CIهای قبلی روی README head `4d69bd3...` نیز موفق؛ بازرسی مستقل سند هنوز اثبات نشده |

### 14.1 شاخه مبنای این سند
این سند روی شاخه مستندات مستقل `docs/guardian-master-charter-20261205` از commit مبنای `d80e2a2c50bc4ef3dda98d870e69acda29a1a230` ایجاد می‌شود؛ این SHA در PR #33 به‌عنوان base SHA شاخه پژوهشی گزارش شده است. این کار PR #26، دیتابیس محلی، TSV خام یا شاخه قدیمی Phase 5 را تغییر نمی‌دهد.

### 14.2 اسناد راهبری و پرامپت اجرایی
- [پرامپت مادر اجرایی ایجنت](./پرامت-اجرای-ایجنت.md): دستورالعمل قابل کپی برای شروع هر نشست، بررسی مخزن، اجرای تغییر، تست، بازرسی و گزارش‌دهی.
- [گزارش بازرسی مستندات](./بازرسی-مستند.md): کنترل محتوایی، شواهد CI و یافته‌های باز.

وضعیت گزارش بازرسی **CONTENT REVIEW COMPLETE — INDEPENDENT INSPECTOR NOT ESTABLISHED** است؛ بنابراین منشور و پرامپت هنوز Independent Inspector PASS ندارند. گزارش بازبینی نیز باید همواره با SHA دقیق نسخه منشور خوانده شود.

## 15. گام‌های اجرایی بعدی به ترتیب اولویت

### فوری — تکمیل کنترل مستندات
1. این منشور را با PROJECT_STATE، PHASE5_PLAN، DECISIONS_LOG و PRهای باز تطبیق دهید.
2. وضعیت Phase 11 را بر مبنای D-055، D-056 و PROJECT_STATE جاری ثبت کنید؛ متن قدیمی PR #25 را به‌عنوان وضعیت تاریخی نگه دارید.
3. D-053 و verdict اصلی Phase 9 را در PR #23 ثبت کنید؛ PR #27 را کار پیگیری مستقل/ابزاری با verdict جداگانه و هنوز نامشخص نگه دارید.
4. CIهای exact-head برای PRهای #30–#33 در بررسی 2026-12-05 موفق بودند؛ PR #29 در runهای بازیابی‌شده CI نداشت و باید علت آن مشخص شود. برای همه این PRها Inspector مستقل و تصمیم پذیرش/ادغام جداگانه بررسی شود؛ merge-preview را با head اشتباه نگیرید.
5. یک جدول واحد «branch → PR → base/head SHA → CI → Inspector → owner approval → merge status» بسازید.
6. بازرسی مستقل مخصوص سند و پرامپت را روی SHA منجمد اجرا کنید؛ اگر workflow یا هویت مستقل موجود نیست، صریحاً BLOCKED بماند.
7. سند را در PR مستندات Draft نگه دارید و بازبینی مالک بخواهید؛ ادغام خودکار نکنید.

### پژوهش فنی مستقل
- اصلاح short ASK در PR #33 را پس از exact-head CI و regression review تعیین تکلیف کنید.
- PR #29، #31 و #32 را جداگانه تست و ممیزی کنید.
- پس از تثبیت کد، بک‌تست مرجع را از صفر با DB UTC-corrected و هزینه‌های مستند اجرا کنید.
- provenance و timezone هر دیتاست را جداگانه ارزیابی کنید؛ داده غیرقابل اثبات را برای ranking کنار بگذارید.
- walk-forward و OOS نهایی را قبل از مشاهده نتایج freeze کنید.
- گزارش عملکرد را با stress costs، uncertainty و محدودیت‌ها منتشر کنید.

### پیش‌نیازهای مالک — توقف اجباری
- احراز هویت/امضای معتبر مالک و trusted attestation.
- تعیین تکلیف رسمی Phase 1 residual و اختلاف وضعیت Phase 11.
- صدور یا رد A-04 و مجوز داده حساب؛ بدون آن هیچ Balance/Equity/account history خوانده نشود.
- تصویب جداگانه سیاست ریسک، سرمایه تخصیص‌یافته، daily/weekly loss و حدود exposure؛ بدون حدس.
- فقط اگر مالک به‌صورت صریح و قابل اثبات اجازه داد، طراحی مرحله بعدی DEMO با scope، مدت، سقف و kill criteria مستقل بررسی شود. این سند هیچ‌یک از این مجوزها را صادر نمی‌کند.

### توسعه آینده
18. بهبود مدل هزینه، slippage، gaps، partial fills و latency.
19. بهبود تست‌های mutation، property-based، fuzz و security regression.
20. ارزیابی مدل‌های ML فقط پس از baseline و OOS معتبر.
21. Second Brain به‌صورت پروژه مستقل، ابتدا schema و retrieval evaluation.
22. پایش/هشدار مستقل، disaster recovery و operational runbooks.

## 16. چک‌لیست بازرسی مستقل نهایی

Inspector مستقل باید روی snapshot منجمد و SHA دقیق این موارد را بررسی کند:

- [ ] فایل و مسیر درست، UTF-8 و Markdown معتبر.
- [ ] تمام مأموریت، محدودیت‌ها و ممنوعیت‌های مالک ثبت شده‌اند.
- [ ] هیچ ادعای سودآوری یا مجوزی بدون شاهد وجود ندارد.
- [ ] معماری و مرزهای اعتماد با کد واقعی تعارض ندارند.
- [ ] وضعیت هر فاز با PR/Decision/Workflow مربوط تطبیق داده شده است.
- [ ] تعارض‌ها پنهان نشده و به‌صورت BLOCKED/NEEDS_RECONCILIATION ثبت شده‌اند.
- [ ] معیارهای تست، mutation، CI، freeze و Inspector روشن‌اند.
- [ ] داده، timezone، commission، spread و هزینه‌ها حدس زده نشده‌اند.
- [ ] long BID / short ASK و ATR stop/target به‌درستی شرح داده شده‌اند.
- [ ] walk-forward، purge/embargo و OOS leakage پوشش داده شده‌اند.
- [ ] ریسک، capital allocation و authorization مستقل هستند.
- [ ] ML و Second Brain امکان دور زدن Risk/Firewall ندارند.
- [ ] branch/PR rules و no destructive Git رعایت شده‌اند.
- [ ] secrets/raw data/account data در سند افشا نشده‌اند.
- [ ] سند از نظر تکرار، تناقض، لینک و ساختار بررسی شده است.
- [ ] manifest و SHA-256 snapshot ثبت شده‌اند.
- [ ] Inspector با هویت/محیط جدا، read-only و بدون self-approval کار کرده است.
- [ ] هر یافته دارای severity، شاهد، مالک و معیار رفع است.

**معیار نتیجه:** هر checkbox بدون شاهد باید NOT VERIFIED بماند. یک Inspector نمی‌تواند صرفاً با خواندن همین سند، صحت تمام کدها یا پذیرش تمام فازها را PASS کند. این سند راهنماست؛ بازرسی واقعی باید مخزن و snapshot دقیق را بررسی کند.

## 17. قالب گزارش پایان هر مرحله

```text
Phase / Gate:
Scope:
Branch:
Base SHA:
Target SHA:
Changed files:
Acceptance criteria:
Positive tests:
Negative tests:
Boundary/property tests:
Regression tests:
Mutation results:
Full suite:
Compile / lint / type checks:
CI run IDs and exact tested SHA:
Evidence manifest SHA-256:
Inspector identity and independence:
Inspector verdict:
Owner decision / approval reference:
Open findings:
Residual risks:
Authorization state:
Merge state:
Next permitted step:
```

---

## 18. قانون نهایی ایجنت مادر

ایجنت مادر باید کارهای مستقل و مجاز را بدون انتظار برای پیام «ادامه بده» جلو ببرد؛ اما در تصمیم‌های مالک‌محور متوقف شود. اگر CI، پاسخ بروکر، بازار یا یک ابزار بیرونی در انتظار است، کارهای مستقل مثل تست‌های مصنوعی، مستندسازی، بررسی leakage، تست ATR، ساختار گزارش و ممیزی کد را ادامه دهد.

ایجنت مادر حق ندارد:
- نتیجه را جعل کند؛
- تست اجرا‌نشده را PASS بنویسد؛
- تأیید مالک را از متن یا hash استنباط کند؛
- یافته را بدون شواهد ببندد؛
- شاخه/PR را بدون مجوز ادغام یا حذف کند؛
- از داده نامعتبر ادعای سودآوری بسازد؛
- از DEMO به LIVE تغییر مسیر دهد؛
- از ابزار هوش مصنوعی یا ML برای دور زدن گیت‌های ایمنی استفاده کند.

**قاعده تصمیم:** اگر شک وجود دارد، وضعیت را UNKNOWN/BLOCKED ثبت کن، شاهد لازم را مشخص کن و فقط کارهای مستقل و بی‌خطر را ادامه بده.


## 19. پرامپت اجرایی و الزام شروع کار

فایل [پرامپت مادر اجرایی ایجنت](./پرامت-اجرای-ایجنت.md) نسخه عملیاتی و قابل کپی این منشور است. ایجنت باید پیش از هر کار، آن را همراه با این سند، وضعیت جاری، تصمیم‌ها و شواهد همان SHA بخواند. اگر بین پرامپت و تصمیم/سند معتبر مخزن تعارض وجود داشت، تعارض را ثبت و تا تعیین تکلیف از اجرای مورد متعارض خودداری کند. پرامپت هیچ مجوز مالکانه یا معاملاتی صادر نمی‌کند.


## 20. مرز قطعی اجرای سفارش و فهرست منابع

- این پروژه در scope فعلی فقط پژوهش، تصمیم‌یار و دریافت داده بازار به‌صورت read-only است.
- **هیچ سفارشی، حتی در حساب DEMO، توسط ایجنت ساخته، آماده‌سازی، ارسال، ویرایش، لغو یا بسته نمی‌شود.** استفاده از order_send، order_check، trade request یا مسیر معادل ممنوع است. وجود کد تاریخی/غیرفعال در مخزن مجوز اجرای آن نیست.
- LIVE/REAL و CONTEST مطلقاً خارج از پروژه‌اند. DEMO صرفاً برچسب محیط داده/پژوهش است؛ اتصال معاملاتی یا فعال‌سازی اجرای DEMO مجاز نیست.
- دریافت قیمت/کندل از MT5 فقط پس از اجازه صریح مالک برای همان task، ثبت scope و تعیین نماد/بازه، از adapter مشخص و به‌صورت read-only مجاز است؛ بدون آن هیچ اتصال MT5 برقرار نشود. خواندن داده مالی حساب تا A-04 معتبر ممنوع است؛ Inspector در همه شرایط از MT5 و حساب جدا است.
- هیچ PR، CI، Inspector یا سندی این محدودیت را تغییر نمی‌دهد. تغییر احتمالی آن نیازمند منشور جدید و تصمیم مستقل مالک است و در این سند مجوز نمی‌گیرد.
- مسیرهای مستندات و شواهد فازها در [فهرست منابع و شواهد فازها](./فهرست-منابع-فازها.md) ثبت شده‌اند. این فهرست inventory مسیرهاست، نه اثبات پذیرش یا بازرسی مستقل.
