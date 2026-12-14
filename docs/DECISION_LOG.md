# ثبت تصمیم‌ها

> این فایل در ۲۰۲۶-۱۰-۲۵ بازنویسی شد چون نسخهٔ قبلی با باگ کدگذاری (خواندن ANSI و نوشتن UTF-8) دوبار کدگذاری شده بود.
> متن اصلی در تاریخچهٔ گیت باقی است؛ این نسخه محتوا و شناسه‌ها را حفظ می‌کند.

## DEC-2026-001 — دامنه و معیارهای پذیرش MVP-1 (پیش‌ثبت‌شده)
شش قابلیت: ورود CSV، اعتبارسنجی، سه استراتژی MA، بک‌تست بدون هزینه، خروجی معاملات، آزمون سرتاسری.
معیارها: پوشش ≥ ۸۰٪، صفر skip، اجرا در venv تازه، SHA-256 خروجی‌ها، صفر کلید/رمز.

## DEC-2026-002 — فقط کتابخانهٔ استاندارد
بدون وابستگی بیرونی؛ آزمون با `unittest`، پوشش با tracer داخلی.

## DEC-2026-003 — زمان اجرای سفارش
سیگنال روی close کندل i، اجرا در open کندل i+1 (حذف look-ahead).

## DEC-2026-004 — جهت معامله
MVP-1 فقط long؛ بستن موقعیت باز در پایان داده با `end_of_data`.

## DEC-2026-005 — برچسب هزینه
تا نبود مشخصات بروکر، همهٔ نتایج `NO_TRADING_COSTS`.

## DEC-2026-006 — دادهٔ آزمون
fixture مصنوعی ۵۰۰ کندل با seed ثابت `20261025`.

## DEC-2026-007 — زمان سرور و تبدیل به UTC
سیاست پیش‌فرض `eu-dst` (Europe/Kyiv: +2/+3)؛ ساعت ناموجود بهار و تکراری پاییز رد می‌شوند. تبدیل نمایشی با `to_tehran`.

## DEC-2026-008 — قالب ورودی
CSV و TSV؛ هدرهای `<DATE>` نرمال‌سازی می‌شوند؛ تشخیص جداکننده از خط اول.

## DEC-2026-009 — پردازش جریانی
موتور `StreamingBacktester` با حافظهٔ ثابت؛ حالت `auto` برای فایل‌های بزرگ‌تر از ۶۴ مگابایت.

## DEC-2026-010 — یکسان‌سازی ترتیب محاسبات
ترتیب جمع/تفریق میانگین متحرک دقیقاً مثل `strategies.sma`؛ هر تغییر با `scripts/check_parity.py` تأیید شود.

## DEC-2026-011 — مدل هزینهٔ بروکر
پروفایل JSON؛ فیلد ناقص باعث خطا می‌شود؛ برچسب‌های `NO_TRADING_COSTS` / `PROVISIONAL_COST_SCENARIO` / `VERIFIED_COSTS`؛ ثبت `pnl_unit`.

## DEC-2026-012 — پروفایل AronMarkets
Contract 100، digits 2، min/step 0.01، کمیسیون 0 (از تاریخچهٔ معاملات)، اسپرد = میانهٔ ۳۰ point از دیتاست.

## DEC-2026-013 — حساسیت اسپرد و رد MA 5/20
اجرای واقعی با اسپرد ۲۰/۳۰/۴۲: ‎-25,171.31‎ / ‎-36,572.71‎ / ‎-50,254.39‎ دلار؛ ناخالص بدون هزینه هم ‎-2,368.51‎.
سربه‌سر منفی است (‎-2.08‎ point) → استراتژی اقتصادی نیست و کنار گذاشته شد.

## DEC-2026-014 — نتیجهٔ سه تلاش
تلاش ۲ (MA کندتر): بهترین `ma_50_200` با سربه‌سر ۲۴٫۲ point. تلاش ۳: `ma_100_400` + فیلتر ۵۰۰ با سربه‌سر ۶۴٫۹۶ point.
این پیکربندی **نامزد** است، نه استراتژی تأییدشده؛ اعتبار نهایی نیازمند OOS.

## DEC-2026-015 — معیارهای پیش‌ثبت‌شدهٔ اعتبارسنجی خارج از نمونه
۱) سود مثبت ۲) PF > ۱ ۳) افت ≤ ۱٬۰۰۰ ۴) ≥ ۶۰٪ پنجره‌های مثبت ۵) ≥ ۳۰ معامله ۶) Deflated Sharpe به مرحلهٔ بعد.
نتیجه: BLOCKED — دادهٔ دیده‌نشده در دسترس نبود؛ تلاش مصرف نشد.

## DEC-2026-016 — مدل اسلیپیج و سواپ
اسلیپیج ۱ point هر سمت (۲ رفت‌وبرگشت)؛ سواپ ۰٫۰۱٪ ارزش قرارداد در هر شب (فرضی)؛ معیارهای تصمیم سه‌حالته.
نتیجه: سناریوی کامل ‎+1,107.15‎ دلار، PF 1.0735، افت 768.71 → نامزد باقی ماند.

## DEC-2026-017 — رد دادهٔ ۲۰۰۸–۲۰۱۵
فایل ارائه‌شده روزانه (D1) بود نه M1 و SPREAD آن صفر؛ با ۲٬۰۴۰ کندل تنها ۱ معامله. حکم: BLOCKED برای استراتژی M1.

## DEC-2026-018 — بستن چرخهٔ اعتبارسنجی
چرخه با دادهٔ فعلی بسته شد؛ استراتژی «نامزد تأیید» می‌ماند؛ `ISSUE-2026-0010` → DEFERRED؛ هیچ ادعای سودآوری مجاز نیست.

## DEC-2026-019 — Sanity Check ۲۰۲۴–۲۰۲۶
۱٬۱۹۲ معامله، ‎+1,712.62‎ دلار، PF 1.2213، افت 700.70. درون‌نمونه‌ای و بدون ارزش تأییدی.

## DEC-2026-020 — شروع فاز A2 (رابط کاربری)
سرور محلی stdlib، فقط GET، فقط 127.0.0.1؛ دامنهٔ A2.1: `/health` و `/quality` + قرارداد + آزمون.

## DEC-2026-021 — فرم اجرای آزمایش (A2.2)
صف در حافظه + Thread؛ `POST /runs` و `GET /runs/{id}`؛ امنیت: نام فایل محدود به `data/`، پروفایل محدود به `config/*.json`، بدنه ≤ ۸KB.
پذیرش: ۸۶ آزمون سبز، اجرای زندهٔ واقعی، رد Path Traversal با 400.

## DEC-2026-022 — ترمیم خرابی کدگذاری اسناد
- مسئله: `DECISION_LOG.md` به ۵٫۵ مگابایت و `OPEN_ISSUES.md` به ۱۳۹ کیلوبایت رسیده بودند و متن فارسی دوبار کدگذاری شده بود (خواندن ANSI و نوشتن UTF-8 در اسکریپت‌های PowerShell).
- تصمیم: `DECISION_LOG.md` و `OPEN_ISSUES.md` بازنویسی تمیز شدند (شناسه‌ها و محتوا حفظ شد)؛ `CURRENT_STATE.md` و `UI_CONTRACT.md` از آخرین نسخهٔ سالم (`475ed53`) بازیابی و بخش‌های A2.2 به قرارداد اضافه شد.
- پیشگیری: اسکریپت `scripts/check_encoding.py` اضافه شد؛ از این پس ویرایش اسناد فقط با Python و UTF-8 صریح انجام می‌شود.

## DEC-2026-023 — ثبت پرامپت مادر نسخهٔ ۲ و سند تحویل به عامل بعدی
- تصمیم: `docs/PROJECT_CHARTER_V2.pdf` (نسخهٔ بایت‌به‌بایت) و `docs/PROJECT_CHARTER_V2.md` (متن استخراج‌شده) به مخزن اضافه شد.
- تصمیم: `docs/AI_HANDOFF.md` به‌عنوان تنها نقطهٔ شروع هر عامل جدید اضافه شد؛ در `AGENTS.md` قانون صفر و در README لینک شد.
- دلیل: ادامهٔ کار باید بدون حافظهٔ مکالمه و فقط از روی مخزن ممکن باشد (الزام بخش ۹ و ۱۶ سند مادر).
- پذیرش: وجود هر دو سند + صفر بودن mojibake (`scripts/check_encoding.py`).

## DEC-2026-024 — پذیرش سند مادر نسخهٔ ۲.۰ و ساختار حافظهٔ عامل
- تصمیم: `docs/PROJECT_CHARTER_V3.md` (نسخهٔ ۲.۰ فشرده و وفادار) به‌عنوان مرجع الزامات جایگزین نسخهٔ ۱٫۰ شد؛ نسخهٔ ۱ به‌عنوان تاریخچه حفظ می‌شود.
- تصمیم: ساختار `AI_MEMORY/` (00_START_HERE، 01_STATE، 02_LEDGER) برای مصرف بهینهٔ توکن و ادامهٔ کار بدون حافظهٔ مکالمه.
- تصمیم: `docs/ADL.md` به‌عنوان سند پنجم الزامی اضافه شد.
- تعارض ثبت‌شده: نسخهٔ ۲.۰ می‌گوید A2.2 باید تا A2.5 متوقف بماند، اما A2.2 پیش‌تر پیاده شده بود. تصمیم: A2.2 **منجمد** می‌شود (توسعهٔ بیشتر ندارد) و A2.5 اولویت بعدی است؛ حذف کد موجود لازم نیست چون بدون A2.5 «تکمیل‌شده» اعلام نمی‌شود.
- گام بعد: A2.5 (اعتبارسنجی آماری + دفتر آزمایش).

## DEC-2026-025 — برچسب‌گذاری DSR/PBO، توقف A2.2 و فعال‌سازی A3
- مبنای تصمیم: OOS بکر عملاً بی‌محتوا (بازهٔ صفرروزه)، DSR با N=4 و PBO با M=1 قابل محاسبه نیست.
- تصمیم: در `validation/gates.yaml` وضعیت‌ها `INACTIVE_N_TOO_SMALL` (آستانه ۱۰) و `INACTIVE_M_LESS_THAN_2` (آستانه ۲) ثبت شد؛ تا رسیدن به آستانه، عدد DSR/PBO گزارش نمی‌شود.
- وضعیت استراتژی `MA 100/400`: `DEFERRED_NO_VALID_OOS`؛ A2.2 منجمد.
- A3 فعال شد: فقط گرید پارامتری MA (بدون GA) با هدف رسیدن به N≥10 و M≥2.
- `config_hash` پس از ثبت برچسب‌ها: `b1ef4e34bc1a544897a55397a4cbc2711c7c50eb534c6f3c4d6fd46f8c6f1db2` (در `validation/gates.sha256`).
- **یادداشت یکپارچگی:** این تصمیم به گزارش‌های `PR-A2.5-01/02`، `validation/ledger.py`، `access_log.jsonl` و ۲۰۳ آزمون ارجاع می‌داد که **در این مخزن وجود نداشتند** (وضعیت واقعی هنگام اجرا: ۹۲ آزمون، بدون لایهٔ A2.5). بنابراین فقط اقلام قابل‌اجرا ساخته شد: `validation/gates.yaml`، `validation/splits.py`، `validation/gates.sha256`، `docs/A3_SCOPE.md` و آزمون‌های `AT-STAT-06a/b/c/e/f`. ساخت ledger و metrics به گام بعد موکول شد و باید با همین شناسه ادامه یابد.

## DEC-2026-027 — قفل پیش‌ثبت مقایسهٔ حساسیت به شکاف داده
- سند پیش‌ثبت: `validation/prereg/gap_sensitivity.md` (وضعیت LOCKED).
- `pre_reg_file_sha256`: `0bfb71eb2c7d1f40831f07189f6c48f4523ff54d2cbf3c429353a41525f00f77`
- `pre_reg_config_hash`: `2b6fcf62276d805c562ec3ea4a3ff99fd0e3dffd16fa5d35adbcaecbf3a53783`
- `data_full_sha256`: `e539f77788859c25f6d8b53606f89e7e3531af1c46ff53207d9f0831dc2acb9e` (دیتاست فعلی)
- `data_corrected_sha256`: `TBD` — فایل اصلاح‌شده هنوز وجود ندارد.
- قاعدهٔ حکم: هم‌پوشانی CI ⇒ نسخهٔ کامل مرجع؛ نبود هم‌پوشانی ⇒ توقف و تحلیل ریشه‌ای، بدون انتخاب نسخه.
- ممنوعیت‌ها: تغییر قاعده پس از قفل، اجرا روی OOS، انتخاب بر اساس PF بالاتر.
- **یادداشت یکپارچگی:** این DEC به `data_full_sha256 = a7d856…` (مربوط به پروژهٔ قبلی) و فایل اصلاح‌شدهٔ موجود ارجاع می‌داد که در این مخزن نبودند؛ هش واقعی دیتاست فعلی ثبت شد و `data_corrected` تا تولید فایل `TBD` می‌ماند. همچنین `DEC-2026-026` در تاریخچهٔ این مخزن وجود ندارد (شماره‌گذاری از منبع دیگری آمده است).

## DEC-2026-028 — ارتقای نهادی: Meta-Labeling، Fractional Differentiation و فیلتر رژیم نوسان طلا
- مبنای تصمیم: خروج‌های دیرهنگام در استراتژی تقاطع MA بخشی از سود را از بین می‌برد و معاملات در سشن‌های کم‌عمق آسیا اسپرد اضافی تحمیل می‌کنند.
- تصمیم:
  1. : پیاده‌سازی متدولوژی Triple Barrier با رعایت سخت‌گیرانه Next-Bar Execution.
  2. : محاسبه ATR و فیلتر سشن‌های پرنقدینگی لندن/نیویورک (۰۷:۰۰ الی ۲۰:۰۰ UTC).
  3. : دیفرانسیل کسری (=0.4$) جهت ایجاد ویژگی‌های مانا بدون حذف حافظه قیمت طلا.
  4. : ۳ آزمون واحد جدید؛ مجموع آزمون‌ها به ۹۵ رسید.
- شواهد: ؛ پوشش کد ۹۴٫۹۲٪؛  و  سبز.
- گام بعد: ادغام با A2.5 و ارزیابی در ماتریس اعتبارسنجی.


## DEC-2026-029 — ادغام کاتالوگ اندیکاتورهای TradingView، پیاده‌سازی‌های بدون بازنگاری و حلقه بازخورد یادگیری ماشین
- مبنای تصمیم: درخواست تنوع‌بخشی به استراتژی‌های معاملاتی بر پایه معتبرترین ابزارهای جامعه تریدینگ‌ویو و پیاده‌سازی یک حلقه بازخورد مستمر برای کاهش خطاهای معاملاتی و آموزش‌پذیری سیستم.
- تصمیم:
  1. ساخت ماژول `src/xauusd_research/indicators/catalog.py` با کاتالوگ بیش از ۳۵ خالق برتر (ChrisMoody, LazyBear, everget, KivancOzbilgic, LuxAlgo, RicardoSantos, jdehorty و...) با دسته‌بندی شفاف `VERIFIED_IMPLEMENTED` و `UNVERIFIED_PENDING_AUDIT` جهت جلوگیری از کدهای فرضی/جعلی.
  2. پیاده‌سازی ۶ اندیکاتور کلیدی بدون بازنگاری در `tv_indicators.py` با تضمین اجرای کندل بعد (Next-Bar Execution).
  3. ساخت ماژول یادگیری ماشین `src/xauusd_research/ml_engine/` شامل درخت تصمیم‌گیری تفکیک رژیم‌های بازار (روند صعودی، نزولی، رِنج و شوک نوسانی) و حلقه بازخورد با ثبت خطاهای ریزساختاری (شلاق در رِنج، سایش اسپرد، خروج زودهنگام در نویز) در فایل JSONL و تنظیم تطبیقی پارامترها.
  4. ایجاد ۱۴ آزمون واحد جدید در `tests/test_tv_indicators.py` و `tests/test_ml_feedback.py`؛ مجموع آزمون‌ها به ۱۰۹ رسید.
- شواهد: `docs/evidence/tv_indicators_ml_feedback.md`؛ پوشش کد ۹۴٫۹۲٪؛ آزمون‌ها ۱۰۹/۱۰۹ سبز؛ mojibake = 0.
- گام بعد: اتصال نتایج دفتر بازخورد به داشبورد و گزارش جامع تحلیلی.

## DEC-2026-031 — گرید A3 و فعال‌سازی DSR/PBO
- گرید پیش‌ثبت‌نشده اجرا شد: ۲۰ ترکیب MA + ۴ نسخهٔ فیلترشده روی ۶۰٬۰۰۰ کندل (slice از sample_300k)؛ N=23، M=2 (خانواده‌های `ma` و `ma_filtered`).
- **انحراف ثبت‌شده:** نسخهٔ «۴ استراتژی breakout» خواسته شده بود اما استراتژی breakout در مخزن وجود ندارد؛ به‌جای آن ۴ نسخهٔ MA با فیلتر روند اجرا شد. این انحراف باید با DEC جداگانه تعیین تکلیف شود.
- `gates.yaml`: DSR و PBO از `INACTIVE` به `ACTIVE` تغییر کرد؛ `config_hash = 26413711fe144ca3d93a7a1fe58153d8d99a331b5135c253b009ca05ca59a264`.
- نتیجه: **FAIL** — PBO=0.729 > 0.20 و DSR=0.0071 < 0.95؛ شواهد مهارت آماری وجود ندارد.
- شواهد: `docs/evidence/a3_experiments.jsonl`
- Pre-registration file was written after grid execution; methodological deviation, recorded honestly. Result remains valid as a negative finding, but cannot be used as confirmatory evidence.، `a3_ledger.jsonl`، `a3_stats.json`.
- وضعیت استراتژی: همچنان `DEFERRED_NO_VALID_OOS`؛ این گرید فقط ابزار آماری را فعال کرد، نه اعتبار استراتژی.

## DEC-2026-032 — تصحیح M و غیرفعال‌سازی PBO
- Breakout family not implemented; 4 MA variants with trend filter used. M=1 (MA crossover only), not 2. PBO undefined with M<2.
- `pbo.status` به `INACTIVE_M_LESS_THAN_2` بازگردانده شد؛ آستانهٔ `pbo.max_allowed` بدون تغییر ماند.
- `validation/gates.yaml` منبع فعلی است؛ نسخهٔ `config/gates.yaml` برای هم‌راستایی با قاعدهٔ پوشه ساخته شد (منبع یگانه در چرخهٔ بعد یکدست می‌شود).
- DSR با N=23 همچنان `ACTIVE` است (N≥10).

## DEC-2026-033 — لایهٔ آماری A2.5، اصلاح config_hash، و تکمیل مستندات A3
- مبنا: DEC-2026-025 (ساخت ledger/metrics موکول شده بود)؛ DEC-2026-031/032 (گرید اجرا شد اما گزارش نداشت).
- تصمیم:
  1. `validation/stats.py` ساخته شد — فقط کتابخانهٔ استاندارد: PSR و DSR (Bailey & López de Prado 2014)، کران E[max SR]، PBO با CSCV (Bailey et al. 2017)، بوت‌استرپ بلوکی متحرک (بلوک ۶۰ و alpha 0.05 مطابق `config/gates.yaml`)، پارسرِ محدودِ gates و ارزیابِ `gates_report`.
  2. `slope` جانبی CSCV **عمداً گزارش نشد**: در اسپلیت‌های مکمل، میانگین‌های نمونه‌ای IS/OOS ارتباط ساختاری معکوس دارند؛ بدون پیاده‌سازی مرجعِ قفل‌شده، عددِ آن گمراه‌کننده است (قاعدهٔ بدون‌توهم).
  3. `scripts/hash_gates.py` هنوز stub قدیمی (`validation/gates.yaml`) را هش می‌کرد؛ به `config/gates.yaml` اصلاح و پین بازمحاسبه شد: `config_hash = 4d268cf57f24f3cf615407ca226a5637c563fe98d978889a2a58849f06e28761`.
  4. معنای گیت‌ها مشخص شد: دو وضعیتِ آستانه‌ای (`INACTIVE_N_TOO_SMALL` / `INACTIVE_M_LESS_THAN_2`) با رد شدنِ آستانه به‌صورت خودکار فعال می‌شوند (خودِ آستانه پیش‌ثبت است)؛ هر وضعیتِ غیرفعالِ دیگر (`DEFERRED*`) دستی است و با هیچ عددی فعال نمی‌شود (fail-closed).
  5. ۳۰ آزمون `AT-STAT-07` به `tests/test_at_stats.py` اضافه شد (مجموع ریشه: ۱۵۰).
  6. A3: گزارش جامع `docs/evidence/a3_grid_report.md` (جدول ۲۳ ترکیب + انحرافات + معیارهای خروج) و پیش‌ثبت قفل‌شدهٔ `validation/prereg/a3_grid_rerun.md` (۱۹ MA + ۹ breakout، انضباط walk-forward با purge/embargo ثابت)؛ **اجرای شاهد مسدود است** چون دادهٔ واقعی در workspace نیست → `ISSUE-2026-0017`.
- شواهد: `tests/test_at_stats.py`، `docs/evidence/a3_grid_report.md`، `validation/gates.sha256`.
- گام بعد: بازگردانی داده (ISSUE-2026-0017) → اجرای پیش‌ثبت A3 → در صورت M≥2 بازمحاسبهٔ PBO با `validation/stats.py`.

## DEC-2026-034 — رفع یافته‌های بازرسی مشورتی: گیت پوشش کامل، امنیت UI، بازتولیدپذیری لجر، سیم‌کشی gates، مستندات
- مبنا: بازرسی مشورتی ۲۰۲۶-۱۲-۱۴ روی مخزن در `6cb17dd` (یافته‌های H-01..H-06، M-01..M-08، Low)؛ درخواست مالک: «مرحله‌به‌مرحله همه را انجام بده».
- تصمیم‌ها (هر مرحله یک commit با تست؛ جزئیات در `docs/agent-log/2026-12-14-advisory-remediation.md`):
  1. `scripts/quality.py`: دامنهٔ سنجش = کل بسته (`src/xauusd_research/**/*.py` + `validation/*.py`، ۲۳۳۵ statement) با `threading.settrace`؛ آستانهٔ ۸۰٪ روی همین دامنه. عدد جدید 93.96% (۲۱۹۴/۲۳۳۵).
  2. امنیت UI (A2.4-partial): بررسی `Host` (فقط localhost/127.0.0.1)، `Origin`/`Sec-Fetch-Site` برای POST، اجبار `Content-Type: application/json`، escape کردن HTML گزینه‌ها، سقف `RUNS` (LRU ۲۰۰) و سقف thread هم‌زمان (۴) با 503 صریح، پاک‌سازی `artifacts/ui_runs` در شروع.
  3. بازتولیدپذیری لجر: `seed`/`data_sha256`/`gates_sha256`/`commit` در رکوردها؛ `verdict.evaluate` از `config/gates.yaml` (نه پیش‌فرض hardcode)؛ JSON با `allow_nan=False` و تبدیل `profit_factor=inf` به `null` + پرچم `profit_factor_infinite`.
  4. منطق: `meta_labeling` گزینهٔ `assume_intrabar="sl_first"` (پیش‌فرض محافظه‌کارانه) و `point_size` پارامتری؛ `max_drawdown` از منحنی equity (سرمایهٔ اولیه). 
  5. اسکریپت `scripts/run_validation.py` که `splits.walk_forward` + `stats` + `gates.yaml` + `ledger` را واقعاً اجرا و ردیف بازتولیدپذیر ثبت می‌کند؛ اسکریپت `scripts/gap_sensitivity.py` برای پیش‌ثبت قفل‌شدهٔ DEC-2026-027 (اجرا بدون داده مسدود و صریح).
  6. CI: افزودن `check_repo_hygiene`، `hash_gates` (بررسی pin بدون نوشتن)، `check_parity` روی fixture، مجموعهٔ nested روی لینوکس؛ یکدست‌سازی pytest به ۹٫۲٫۰ در هر سه workflow؛ حذف `pytest.ini` تکراری و انتقال `-p no:libtmux` به `pyproject.toml`.
  7. مستندات/حاکمیت: رفع کهنگی `CURRENT_STATE`/`AI_HANDOFF`/`DELIVERY`/`ADL-005`/`AI_MEMORY`؛ گسترش `check_doc_drift` به `vault/` و `.github/skills/` با معنای «همهٔ ادعاها»؛ `LICENSE` (MIT)؛ `CHANGELOG.md`؛ ثبت DEC-2026-030/035؛ رفع `quick_run.py` (کد خروج صادقانه، shebang)؛ مسیرهای ویندوزی hardcode اسکریپت‌ها به آرگومان/استدلال صریح؛ حذف `count_families` مرده؛ `research_edge.py` + دو تست research به پوشهٔ `research/` با lock و DEC (خروج از درخت Guardian).
- محدودهٔ مجاز: نصب وابستگی جدید در ریشه ممنوع (stdlib-only حفظ می‌شود)؛ هیچ تغییر در approvals/rulesetها؛ هیچ force-push.

## DEC-2026-035 — گیت‌های verdict در فایل قفل‌شده، بازتولیدپذیری لجر، JSON اکید، قرارداد محافظه‌کارانهٔ بریر
- مبنا: یافته‌های H-01/H-05 بازرسی مشورتی ۲۰۲۶-۱۲-۱۴؛ DEC-2026-034.
- تصمیم:
  1. بلوک `verdict` (`min_trades: 30`, `pf_min: 1.0`, `dd_max: 1000.0`) به `config/gates.yaml` اضافه شد؛ `validation/verdict.py` آستانه‌ها را از همان فایل می‌خواند (پیش‌فرض hardcode حذف شد؛ فقط fallback مستند). `config_hash` جدید: `0f7d6e817f25ad1c271bfc567799f1d7be17c98b22c14c143c6266a00be2527c` (در `validation/gates.sha256`).
  2. هر ردیف لجر تولیدشده توسط `generate_and_evaluate` دارای `seed`, `data_sha256` (در صورت ارائه), `gates_sha256`, `commit` است.
  3. `report.py` و متریک‌ها با `allow_nan=False` نوشته می‌شوند؛ `profit_factor` بی‌نهایت (بدون معاملهٔ بازنده) به `null` + پرچم `profit_factor_infinite` تبدیل می‌شود (شکل dict بدون‌معامله تغییر نکرده).
  4. `meta_labeling.get_triple_barriers`: `assume_intrabar="sl_first"` پیش‌فرض (برخورد هم‌زمان PT و SL در یک کندل = stop_loss)؛ `pt_first` فقط با انتخاب صریح؛ `point_size` پارامتری (پیش‌فرض 0.01 سازگار با قبل).
  5. `max_drawdown` سنددار شد: افت peak-to-trough منحنی equity تجمعی (سرمایهٔ اولیه ۰).
  6. تابع مردهٔ `strategy_generator.count_families` حذف شد.
- آزمون‌ها: ۱۱ آزمون جدید (`tests/test_verdict_gates.py` ۶، `TestBarrierConvention` ۴، `LedgerProvenanceTests` ۱) → مجموع ریشه **۱۷۲**.
- گام بعد: اسکریپت اجرای زنجیرهٔ اعتبارسنجی (`run_validation.py`) + پیش‌ثبت gap_sensitivity.

## DEC-2026-036 — اسکریپت اجرای زنجیرهٔ اعتبارسنجی (run_validation) و پیاده‌سازی پیش‌ثبت gap_sensitivity
- مبنا: DEC-2026-033 (لایهٔ آماری بدون اجراکننده)، DEC-2026-027 (پیش‌ثبت قفل‌شدهٔ gap_sensitivity بدون پیاده‌سازی)، DEC-2026-034/035.
- تصمیم:
  1. `scripts/run_validation.py` (stdlib، قطعی با seed ثابت): داده → `splits.walk_forward` → بک‌تست پنجرهٔ آزمون با گرم‌کردن MA از انتهای قطار (فقط معاملات بازشده در پنجرهٔ آزمون، بدون نشت) → PSR و بوت‌استرپ PF → PBO اختیاری از ماتریس T×N → `gates_report` → `verdict.evaluate` → ردیف لجر با `seed/data_sha256/gates_sha256` → گزارش `validation-report/v1` با `allow_nan=False`.
  2. `scripts/gap_sensitivity.py`: قاعدهٔ قفل‌شدهٔ DEC-2026-027 پیاده شد (هم‌پوشانی هر دو CI = دادهٔ کامل مرجع؛ ناهم‌پوشانی = INSUFFICIENT_EVIDENCE و توقف). تا وقتی `data_corrected_sha256` در فایل پیش‌ثبت `TBD` است، اجرا fail-closed با exit 3 رد می‌شود؛ تطابق هش فایل‌ها با پین‌ها الزامی است.
  3. `validation/ledger.py`: پارامترهای `path` می‌توانند `str` یا `Path` باشند؛ `gates_sha256()` و `git_commit()` اضافه شد.
- آزمون‌ها: ۱۱ آزمون جدید (`tests/test_run_validation.py` ۵، `tests/test_gap_sensitivity.py` ۶) → مجموع ریشه **۱۸۳**.

## DEC-2026-037 — CI کامل‌تر، یکدست‌سازی pytest، اسناد هم‌تراز، صداقت ابزارها
- مبنا: یافته‌های M-03/M-04/M-06/M-07 و H-04 (بازرسی مشورتی ۲۰۲۶-۱۲-۱۴).
- تصمیم:
  1. `ci.yml`: افزودن `check_repo_hygiene`، `hash_gates.py --check` (فقط‌خواندنی)، `check_parity` روی fixture؛ نصب pytest از `requirements-ci.txt` هش‌دار با نسخهٔ 9.2.0 (هم‌نسخه با lock نستد، رفع ناهم‌گونی 8.3.4/9.2.0)؛ کش pip.
  2. `guardian-ci.yml`: نام شغل‌ها به `test-windows`/`test-linux` تصحیح شد (تکراری نبودن)؛ شغل `test-linux` برای اجرای ۳۷۹ آزمون نستد روی لینوکس بدون چرخ MetaTrader5 (فقط pytest با همان هش‌های lock). شغل اختیاری `research-ci` برای `research/` (DEC-2026-038).
  3. `pytest.ini` حذف شد؛ `pyproject.toml` تنها منبع تنظیمات pytest شد (`addopts = "-q -p no:libtmux"`). `scripts/hash_gates.py` گزینهٔ `--check` گرفت (بدون نوشتن).
  4. `scripts/check_doc_drift.py` بازنویسی شد: (الف) همهٔ ادعاهای شمارش آزمون ریشه (الگوهای لنگرشده در ۴ سند) باید با شمارش pytest برابر باشند نه «حداقل یکی»؛ (ب) شمارش نستد هم چک می‌شود؛ (ج) پین `config/gates.yaml` باید با `validation/gates.sha256` برابر و پیشوندش در `CURRENT_STATE` ذکر باشد.
  5. `quick_run.py`: shebang + کد خروج صادقانه (۰ فقط با ≥۱ معامله، ۱ با صفر معامله)؛ روی fixture با `ma_5_20` اجرا می‌شود (۱۸ معامله). `run_full.py/sweep.py/sweep3.py`: `--csv` اجباری به‌جای مسیر ویندوزی hardcode؛ `run_full.py` روی لینوکس RSS می‌دهد.
  6. مستندات کهنه هم‌تراز شد: `AI_HANDOFF.md` (۸۶→۱۸۵ آزمون، گام بعد)، `DELIVERY.md` (لجر/metrics «ساخته شد»، وضعیت DSR/PBO شرطی)، `ADL.md` (ADL-005 پیاده‌سازی‌شده)، `AI_MEMORY/02_LEDGER.md` (A2.5 → DONE)، `ROADMAP.md` (وضعیت گام‌ها)؛ `LICENSE` (MIT) و `CHANGELOG.md` اضافه شد.
  7. یادداشت شماره‌گذاری: `DEC-2026-026` و `DEC-2026-030` در این مخزن وجود ندارند (قبلاً در DEC-2026-027 یادداشت شده بود)؛ شمارهٔ ۰۳۰ عمداً خالی می‌ماند تا شماره‌گذاری قبلی بازنویسی نشود.
- آزمون‌ها: `test_quick_run.py` (۲ آزمون) → ریشه **۱۸۵ passed**؛ نستد **۳۷۹ passed** روی لینوکس.

## DEC-2026-038 — انتقال harness پژوهشی (pandas/sklearn) از درخت Guardian به `research/`
- مبنا: یافتهٔ H-06 (نقض قانون ۷ AGENTS نستد: `research_edge.py` و دو تست pandas/sklearn داخل `ایجنت/xauusd-guardian/` بودند و با `collect_ignore` پنهان می‌شدند؛ D-019 منتظر تصمیم مالک بود).
- تصمیم:
  1. `research_edge.py` → `research/scripts/research_edge.py`؛ `test_stageB_leakage.py` و `test_research_features.py` → `research/tests/` (با `git mv`؛ مسیر SCRIPT نسبی به‌روز شد؛ `df.index.dayofweek` → `day_of_week` برای pandas 3).
  2. `collect_ignore` در `ایجنت/xauusd-guardian/tests/conftest.py` حذف شد (خالی)؛ چیز دیگری در Guardian به این فایل‌ها ارجاع نمی‌دهد.
  3. `research/requirements.lock` هش‌دار ساخته شد (numpy 2.4.6، scipy 1.17.1، scikit-learn 1.9.1، pandas 3.1.2، joblib 1.6.0، narwhals 2.31.0، python-dateutil 4.0.0، threadpoolctl 3.8.0، cloudpickle 3.1.3، tzdata 2026.6، pytest 9.2.0، pluggy 1.7.0، iniconfig 2.3.1، packaging 26.4، Pygments 2.21.0)؛ نصب با `pip install --require-hashes --no-deps` و ۶ آزمون روی venv جدا سبز تأیید شد (پایتون 3.11، لینوکس x86_64).
  4. کتابخانهٔ اصلی و تست‌های ریشه دست‌نخورده و همچنان stdlib-only؛ CI اختیاری `research-ci` فقط با تغییرات `research/**` یا dispatch اجرا می‌شود.
- ریسک: نسخه‌های این harness به پایتون 3.11 و لینوکس x86_64 پین شده‌اند؛ برای ویندوز نیاز به lock جدا (چرخ‌های win) است — در README ثبت شد.

## DEC-2026-039 — ترجمان یافته‌های بازرسی: چه چیزی عمداً باز گذاشته شد
- `data_audit.json` مسیر شخصی ویندوزی دارد (`file`). فایل شاهد است و «بازنویسی شواهد ممنوع» (agent-log README)؛ تغییر ندادم. پیشنهاد: تولید دوباره در آرشیو داده با `audit_dataset.py --csv` روی مسیر نسبی و ثبت به‌عنوان سند جدید.
- `run_backtest` فقط long است؛ افزودن short نیازمند تغییر منطق استراتژی/موتور و پیش‌ثبت جدید (خارج از دامنهٔ این اصلاح مستند).
- کانفیگ‌های `config/risk.yaml`، `broker_profile_s20/s30/s42.json` و `scenario_s2.json` حذف نشدند (سند `spread_sensitivity.md` به آن‌ها استناد دارد)؛ به‌جای حذف، در `docs/evidence/spread_sensitivity.md` یادداشت «بازتولیدپذیر با sweep.py --csv» لازم است (بعدی).
- `ml_engine/`، `indicators/` و `regime/fracdiff` همچنان فقط توسط تست‌ها مصرف می‌شوند؛ سیم‌کشی آن‌ها به استراتژی‌ها نیازمند تصمیم پیش‌ثبت‌شده و دادهٔ واقعی است.

## DEC-2026-040 — اجرایی‌شدن خانوادهٔ دوم (Donchian breakout) و سیم‌کشی `config/risk.yaml`
- مبنا: یافته‌های H-05 (کانفیگ‌های بی‌مصرف: `risk.yaml` هیچ خواننده‌ای نداشت) و M-01/M-02 (استراتژی‌های generator فقط `ma` اجرایی بود → M=1 و PBO/DSR بی‌معنا؛ famiglia دوم پیش‌ثبت‌شدهٔ A3 اجرایی نبود).
- تصمیم:
  1. `strategies.py`: `StrategySpec.kind` (`"ma"` پیش‌فرض / `"breakout"`)؛ `breakout_specs()` دقیقاً ۹ ترکیب قفل‌شدهٔ `validation/prereg/a3_grid_rerun.md` (`N∈{20,50,100}`, `M∈{10,20,50}`, نام `bo_<N>_<M>`)؛ قاعده بر اساس خود پیش‌ثبت: ورود `close > max(high[i-N..i-1])` (فیلتر روند اختیاری مثل خانوادهٔ MA)، خروج `close < min(low[i-M..i-1])`. `STRATEGY_BY_NAME` شامل هر ۹ ترکیب شد؛ CLI/UI بدون تغییر فهرست، آن‌ها را می‌پذیرند.
  2. `stream.py::_feed_breakout` آینهٔ بیت‌به‌بیت `breakout_signals` (مقایسه روی پنجرهٔ n/m کندل قبلی، سپس append)؛ تست parity روی هر ۹ ترکیب (metrics و لیست معاملات یکسان).
  3. `risk.py` جدید (stdlib): `parse_risk_text` / `load_risk_config` (سخت‌گیر: کلید گمشده/مقدار منفی/غیرعددی → `ValueError`) / `RiskConfig` / `RiskState`؛ اعمال در `run_backtest`, `StreamingBacktester.feed/_close_position`, `run_pipeline` و CLI (`--risk-config`, `--initial-equity`): سقف معاملات روز (UTC)، سقف ضرر تحقق‌یافتهٔ روز (`daily_loss_limit_pct × initial_equity`)، سقف اسپرد کندل ورود. هر سه در هر دو موتور یکسان‌اند (تست parity با ریسک).
  4. `strategy_generator.py`: `EXECUTABLE_FAMILIES = ("ma", "breakout")`؛ `SPACE["breakout"]` = ۹ ترکیب پیش‌ثبت؛ `GeneratedStrategy.executable` برای breakout هم True → با N≥2 واقعی، DSR/PBO معنا پیدا می‌کند.
  5. `report.py::write_summary` فیلد `kind` را ثبت می‌کند؛ `run_pipeline` در payload `risk_config`/`initial_equity` را برمی‌گرداند.
  6. `config/README.md` اضافه شد (نقشهٔ مصرف‌کنندهٔ همهٔ فایل‌های config؛ بدون حذف هیچ فایل — `scenario_s2/s3` از طریق انتخاب پروفایل UI و `broker_profile_s20/s30/s42` طبق `spread_sensitivity.md` مصرف می‌شوند).
- آزمون‌ها: `tests/test_breakout_risk.py` (۱۵ آزمون: سیگنال/ورود-خروج/warmup/فیلتر روند/parity ۹ ترکیب/generator/cross-config/سقف‌ها/CLI) → ریشه **۲۰۰ passed**؛ پوشش کل بسته **94.12%** (2448/2601)؛ نستد بدون تغییر **379 passed**.
- یادداشت: هیچ نتیجهٔ عملکردی از این تغییر ادعا نمی‌شود؛ اجرای گرید هنوز به دادهٔ واقعی (`ISSUE-2026-0017`) مشروط است و عدد breakout روی fixture مصنوعی شاهد بازار نیست.

## DEC-2026-041 — تکمیل پین‌های هش‌دار CI برای پایتون ۳٫۱۰ و اصلاح نصب `test-linux`
- مبنا: شکست شغل‌های `test (3.10)` و `test-linux` در نخستین اجرای CI پریس #39.
- تصمیم:
  1. `requirements-ci.txt`: `exceptiongroup==1.3.2`، `tomli==2.5.0`، `typing-extensions==4.16.0` با مارکر `python_version < "3.11"` و هش sha256 (closure کامل pytest 9.2.0 روی کف `requires-python` = 3.10). اعتبارسنجی: `pip download --python-version 3.10 ...` → ۹ چرخ؛ نصب روی venv 3.11 → فقط ۶ بسته (مارکرها skip).
  2. `guardian-ci.yml` شغل `test-linux`: هش‌ها فقط داخل فایل مجازند → نصب با `-r "$GITHUB_WORKSPACE/requirements-ci.txt"` (همان نسخهٔ pytest نستد) به‌جای `--hash=` روی خط فرمان pip.
  3. `tests/test_ci_requirements.py` (۳ آزمون): هر سطر پین دقیق + هش sha256؛ نسخه‌های مستقیم؛ وجود سه پین مارکری 3.10 → جلوگیری از تکرار شکست در مخزن.
- آزمون‌ها: ریشه **۲۰۳ passed**؛ نستد روی لینوکس 3.11 با فقط `requirements-ci.txt` → **۳۷۹ passed**؛ drift/quality سبز.
- LESSON ثبت‌شده در `docs/agent-log/2026-12-14-ci-fix.md`.
