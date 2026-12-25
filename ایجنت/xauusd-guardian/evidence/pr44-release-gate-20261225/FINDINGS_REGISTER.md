# FINDINGS REGISTER — PR #44 Mission 2 Independent Review

## شناسنامه

| مورد | مقدار |
|---|---|
| SHA بازبینی‌شده (PR44 HEAD) | `b52126ab81247a24fbb0ac7c26a0ca36d716bdf4` |
| SHA اصلاحات فنی | `684cd4402f218e93c002af6ecd1cebdf58c8fe64` |
| تاریخ | 2026-12-25 |

شدت: ‏P1 = مانع merge/پذیرش · P2 = نقص کنترل با اصلاح فنی ممکن · P3 = بهبود/باقیماندهٔ کم‌ریسک.
شمارهٔ خطوط برای کد روی `684cd44…` است؛ یافته‌های کدِ `b52126a` با ذکر محل اصلاح ارجاع داده شده‌اند.

## یافته‌ها

| ID | شدت | یافته (فایل:خط) | شاهد | وضعیت |
|---|---|---|---|---|
| F-01 | P1 | پین گیت‌ها به هیچ نسخهٔ فعلی نمی‌خورد — `validation/gates.sha256`؛ ورودی `validation/PIN_MANIFEST.json:18-27` | بازمحاسبهٔ خام: پین = ‏CRLF نسخهٔ `d9d7914`‏ (`98fb556b…` خام)؛ canonical فعلی ‏`4d268cf5…`؛ `hash_provenance.py` نگاشت را می‌دهد | ⛔ OPEN (ERR-0011) — تصمیم O1؛ کنترل منجمد از تغییر بیشتر جلوگیری می‌کند |
| F-02 | P1 | سایدکار پیش‌ثبت با بایت LF نمی‌خواند — `validation/prereg/gap_sensitivity.sha256`؛ `PIN_MANIFEST.json:31-39` | فایل از `6760549` ثابت (`68b25651…`)؛ سایدکار ‏`0bfb71eb…` = ‏CRLF همان بایت‌ها | ⛔ OPEN (ERR-0012) — تصمیم O2؛ محتوای پیش‌ثبت دست نخورد |
| F-03 | P2 | ناسازگاری docstring/کد هش‌زن گیت‌ها — `scripts/hash_gates.py:24` (محل اصلاح) | در `b52126a` کد به `config/gates.yaml` رفت و تست `test_canonical_is_config_gates_yaml` قفلش کرد | ✅ فنی رفع شد؛ بستن ERR-0013 پس از O1 |
| F-04 | P2 | مانیفست پین‌ها لنگر بیرونی ندارد: دست‌کاری هم‌زمان مانیفست+مرجع سبز می‌ماند — `scripts/check_hash_pins.py:48-57` | آزمایش CLI ‏S5/R3: ‏`exit 0` با وجود canonical دست‌کاری‌شده و `observed` بازنویسی‌شده | ⚠️ باقیماندهٔ پذیرفته‌شده — کاهش ریسک: تاریخچهٔ گیت + بازبینی + لنگر دیجست مانیفست در DEC بعدی (ضمیمهٔ O1/O2) |
| F-05 | P2 | گزارش `matches=yes` کاذب برای ورودی بدون پین/پین مفقود — `scripts/check_hash_pins.py:106-112,130` (محل اصلاح) | S0: ‏`GATES-CANONICAL-CONFIG ... pin=- matches=yes`‏؛ S3 (سایدکار حذف‌شده): `matches=yes` | ✅ در `684cd44` رفع شد (`n/a(no-pin)`/`MISSING`) + تست `tests/test_hash_pins.py:111`؛ ERR-0018 |
| F-06 | P2 | مجوز بازپین با ذکر صرف نام DEC — `scripts/hash_gates.py:33-37` (محل اصلاح) | قبل از اصلاح: ‏`decision_exists("DEC-2026-026") == True` درحالی‌که تیترش وجود ندارد (`docs/DECISION_LOG.md:109` فقط نبودنش را می‌گوید) | ✅ در `684cd44` رفع شد (تیترمحور) + تست `:152`؛ بعد از اصلاح ‏`DEC-2026-026 → False`، ‏`DEC-2026-031 → True` |
| F-07 | P3 | تریگر `pull_request` در gov-drift اسکریپت‌های کنترل و تست‌هایشان را نداشت — `.github/workflows/gov-drift.yml:11-21` (محل اصلاح) | مقایسهٔ فهرست paths قبل/بعد؛ ‎CI‎ اصلی بدون فیلتر مسیر اجرا می‌شود (دفاع دولایه) | ✅ در `684cd44` اصلاح شد؛ YAML با parser معتبرسازی شد |
| F-08 | P3 | نسخهٔ پایتون در شاهد JSON همیشه خالی بود — `.github/workflows/ci.yml:74,90` (محل اصلاح) | `os.environ.get("python-version")` envای نیست (matrix است) | ✅ در `684cd44` اصلاح شد (env ‏`CI_PYTHON_VERSION`) |
| F-09 | P2 | JSON بدفرمت در مانیفست/دفتر خطا = traceback به‌جای علت شکست — `scripts/check_hash_pins.py:37-45,57` (محل اصلاح) | بررسی کد قبل از اصلاح: ‏`json.loads` بدون ‏try‏ | ✅ در `684cd44` رفع شد + تست‌های `:117,122` |
| F-10 | P1 | پذیرش آماری ناموجود و PBO تاریخی نامعتبر — `docs/DECISION_LOG.md:132-145`؛ `docs/evidence/a3_stats.json` | ‏DSR ‎0.0071 < 0.95‎‏ ❌؛ ‏PBO ‎0.7286‎ با M=2 فرضی، تصحیح‌شده به M=1 در DEC-032؛ پیش‌ثبت پس از اجرا | ⛔ `STATISTICAL_ACCEPTANCE=BLOCKED` — تصمیم O3؛ هیچ رکوردی پاک نشد |
| F-11 | P1 | پذیرش Phase 5 فقط روی شاخهٔ ادغام‌نشدهٔ Guardian است — `ایجنت/xauusd-guardian/PHASE6_PLAN.md:3-4` | شاخهٔ `1e0c761…`: ‏F1–F8 ‏ACCEPTED ‎100/100‎؛ درخت PR #44: هیچ‌کدام از سوابق نیست (ERR-0014) | ⛔ در این PR وضعیت عوض نشد — تصمیم O4 |
| F-12 | P2 | فضای جستجو/خانواده‌ها ناهماهنگ و در معرض بیش‌نمایی N/M — `src/xauusd_research/strategy_generator.py` (ارجاع دفتر) | ERR-0015 در `docs/errors.jsonl:15`: ‏SPACE هفت خانواده، فقط سه خانواده قابل انتخاب | ⛔ OPEN — تصمیم O5 پیش از گرید جدید |
| F-13 | P3 | پوشش ناکافی مسیرهای سرور UI — `src/xauusd_research/ui/server.py` | ERR-0016: حدود ‎23%‎ از ‎254‎ دستور؛ برنامهٔ گسترش `tests/test_ui_hardening.py` ثبت شده | ⚠️ OPEN طبق دفتر (از دامنهٔ این گیت خارج؛ مانع merge PR #44 نیست) |
| F-14 | P3 | بلاب‌های بزرگ تاریخی در تاریخچه — `docs/OPEN_ISSUES.md` (ارجاع دفتر) | ERR-0017: حدود ‎18MB‎ ‏CSV/RAR؛ گیت بهداشت روی درخت فعلی: ‎169‎ فایل tracked، ‎0‎ تخلف | ⛔ بازنویسی نیازمند اجازهٔ مالک (O6) |
| F-15 | P3 | دیجست‌های `RECORDED` در ابزار پروونانس سخت‌کد شده‌اند — `scripts/hash_provenance.py:21-24` | ابزار شواهدی است (exit همیشه ۰)؛ گیت واقعی `check_hash_pins.py` است | ⚠️ باقیماندهٔ مستند؛ پس از O1/O2 به‌روزرسانی شود |
| F-16 | P3 | صحت زنجیرهٔ دفتر در `check_hash_pins` فقط در حد status خوانده می‌شود — `scripts/check_hash_pins.py:37-45` | زنجیره کامل در `scripts/check_error_ledger.py:59-61` و در هر دو workflow گام جدا دارد (`ci.yml:66`، `gov-drift.yml:99`)؛ تست دست‌کاری زنجیره در `tests/test_error_ledger.py` | ✅ پوشش موجود و تست‌شده؛ صرفاً یادداشت معماری |

## نکات مثبت راستی‌آزمایی‌شده (بدون یافته)

- کنترل‌های PR #44 (مانیفست سه‌ورودی BLOCKED، انجماد دیجست، ردّ CR، `expected_files`،
  شرط OPEN بودن خطا، قفل LF در `.gitattributes`) در آزمایش مستقل S0–S4 درست کار کردند.
- زنجیرهٔ دفتر خطا روی هر دو SHA معتبر است (۱۷ رکورد در `b52126a`، ۱۸ رکورد در `684cd44`).
- وابستگی‌ها: `dependencies = []`؛ هیچ import گاردینی در درخت پژوهش نیست.
- LF قفل است: `.gitattributes` برای `validation/**` و `config/gates.yaml`؛ بازنویسی CRLF در S4 گیر افتاد.
- هیچ سابقه‌ای بازنویسی نشد: پین‌ها، سایدکار، DECها و بلاب‌ها نسبت به `b52126a` فقط
  در ۱۰ فایل اصلاحی `684cd44` تغییر کردند (فهرست در `VERIFICATION_RESULTS.md`).
