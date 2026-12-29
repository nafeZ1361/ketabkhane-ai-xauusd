# 23R — تصمیم مبنا و مسیر اجرا (پس از راستی‌آزمایی شاخهٔ ساخت)

- تاریخ: 2026-12-29
- مبنا: شواهد `23R_BUILD_BRANCH_VERIFICATION.md` + `23_SOURCE_MAP.md` + `23_INTEGRATION_PLAN.md`
- `EXECUTION_AUTHORIZATION = NONE`

## ۱) مسئله

شاخهٔ `integration/mission23-build-20261229` (`da0f6d2c`) روی `7c4e7b8` ساخته شده. اندازه‌گیری مستقل:

- ML-012: **۲۷/۲۷ سبز** (روی Python 3.11.2 هم تأیید شد)
- کل سوئیت: **۲۶۰ تست، ۳ شکست + ۴ خطا**
- سه ورودی بحرانی **fail-open**: قیمت غیرمتناهی، `pt/sl=NaN`، `events_indices=-1`

## ۲) دو گزینه

| | گزینه A — جابه‌جایی مبنا به PR45 | گزینه B — نگه‌داشتن `7c4e7b8` و وصله‌کردن |
|---|---|---|
| مبنا | `5d8060b` (PR45) | `7c4e7b8` (INTEG) |
| کد ML-012 | **از قبل موجود و بایت‌یکسان** → انتقال لازم نیست | موجود (کامیت منتقل‌شده) |
| وضعیت اولیهٔ سوئیت | **۲۵۵/۲۵۵ سبز** | ۲۶۰ تست، ۷ قرمز |
| fail-open | ندارد (`SchemaError`, `ValueError`) | دارد (۳ ورودی) |
| کار لازم | merge Guardian (۲ تعارض اثبات‌شده) | رفع ۳ ریشه: `schema.py`, `meta_labeling.py`, سازگاری `hash_gates`/`quality_tool` + بازآزمون |
| ریسک باقی‌مانده | کم (تعارض‌ها شناخته‌شده) | متوسط (تست‌های INTEG با APIهای دیگر نوشته شده‌اند؛ رفع زنجیره‌ای) |
| از دست رفتن کار | **هیچ** (۲ فایل بایت‌یکسان هستند) | هیچ |

**توصیه: گزینه A.**

دلیل: هر دو فایل ML-012 بایت‌یکسان با PR45 هستند (`23R…§۴`). پس جابه‌جایی مبنا **هیچ محتوایی را از دست نمی‌دهد**، در حالی که ۷ تست قرمز و ۳ fail-open را یک‌جا حذف می‌کند و مبنای سبز ۲۵۵تستی مأموریت ۲۳ را بازمی‌گرداند.

## ۳) دستورهای دقیق — گزینه A

```bash
# 1) شاخهٔ ساخت از مبنای سبز (به‌جای 7c4e7b8)
git switch -c integration/mission23-build-v2 5d8060b

# 2) بررسی اینکه انتقال ML-012 لازم نیست (باید هر دو IDENTICAL باشند)
git show 5d8060b:src/xauusd_research/ml_engine/runner.py | sha256sum   # f7459565…
git show 5d8060b:tests/test_ml012_runner.py             | sha256sum   # 9df31c5c…

# 3) مبنا را سبز تأیید کن (انتظار: 255/255 OK)
PYTHONPATH=src python3 -m unittest discover -s tests -t .

# 4) ادغام Guardian (کامل، نه انتقال کاهش‌یافتهٔ PR43 — §۵)
git merge --no-ff 19a19fd
#    تعارض‌ها: tests/test_a4_pipeline.py (--ours) و PHASE6_PLAN.md (O-3 → --ours تا تصمیم مالک)

# 5) شواهد پس از ادغام
PYTHONPATH=src python3 -m unittest discover -s tests -t .
python3 -m compileall -q src validation ایجنت/xauusd-guardian/src
PYTHONPATH=src python3 scripts/check_encoding.py
```

نتیجهٔ اندازه‌گیری‌شدهٔ همین مسیر در مأموریت ۲۳: **۲۵۵/۲۵۵ سبز، compileall روی ۱۶۲ فایل exit 0، هر دو پکیج هم‌زمان importable، رفتار `nan`/`inf` = `SchemaError`** (`verification/TRIAL_MERGE*.log`).

## ۴) اگر گزینه B انتخاب شود (حداقل کار لازم)

1. `src/xauusd_research/schema.py` — افزودن بررسی `math.isfinite` (منشأ MF-01) و تست سه‌مقداری `nan/inf/-inf`.
2. `src/xauusd_research/meta_labeling.py` — اعتبارسنجی `pt_points`/`sl_points` متناهی و `events_indices` نامنفی (منشأ MF-06).
3. `scripts/hash_gates.py` ↔ `tests/test_hash_gates.py` — هم‌ترازی امضای `main(..., root=…)`.
4. `scripts/quality.py` ↔ `tests/test_quality_tool.py` — تأمین `quality_passed` یا اصلاح تست به API واقعی.
5. بازآزمون کامل + ثبت اینکه ۲۶۰ تست سبز شده‌اند.

هزینهٔ تخمینی: ۴ ریشه، سپس احتمال کشف ریشهٔ پنجم. گزینه A این مسیر را حذف می‌کند.

## ۵) هشدار مهم دربارهٔ «انتقال کامل Guardian از PR #43»

PR #43 (`d338d4b`) یک **انتقال کاهش‌یافته** است: **۲۵** ماژول `src/guardian/**`، در حالی که سر کامل خط Guardian (`19a19fd`) **۵۷** ماژول دارد (`23_SOURCE_MAP.md` §۴).

- انتقال «کامل» از PR #43 ⇒ ۳۲ ماژول غایب (`firewall/kill_switch.py`, `firewall/ipc.py`, `firewall/policy.py`, `firewall/risk.py`, `firewall/supervisor.py`, `firewall/worker*.py`, `audit/trail.py`, `contracts/firewall.py`, `domain/backtest*.py`, ۱۰ اندیکاتور، `monitoring.py`, `integration.py` …).
- از سوی دیگر PR #43 حامل **۱۱ اصلاح `R43-03..R43-11`** است که در `19a19fd` **کامل نیست** (۱۰ ماژول متفاوت؛ نشانگر `signal_run|invalidate`: PR43=۱۸، f5=۳).

**پس انتقال درست، «merge از `19a19fd`» است، نه copy از PR #43** — و آشتی ۱۰ ماژول (O-2) پس از آن انجام شود. تصمیم O-1 (کدام سر kill-switch) همچنان باز است.

## ۶) دربارهٔ Draft PR انتقال ML-012

توصیه: **فعلاً ارسال نشود.**

- اگر گزینه A انتخاب شود، آن PR **هیچ محتوایی ندارد** (فایل‌ها از قبل در مبنا هستند) و ارسال آن یک PR خالی/گمراه‌کننده می‌سازد.
- اگر گزینه B انتخاب شود، ارسال آن، مبنای قرمزِ `7c4e7b8` را به‌عنوان «مبنای رسمی یکپارچه» تثبیت می‌کند و ۷ نقص + ۳ fail-open را وارد تاریخ رسمی می‌کند.

ترتیب درست: تعیین گزینه → ساخت مبنا → سپس یک PR واحد «مبنای یکپارچه» که Guardian + ML-012 + شواهد را با هم می‌آورد.

## ۷) موانع باز (بدون تغییر نسبت به مأموریت ۲۳)

| ID | مانع | نیاز |
|---|---|---|
| O-1 | دو `kill_switch.py` متفاوت (`19a19fd` vs `71b032d`) | تصمیم مالک |
| O-2 | آشتی ۱۰ ماژول با اصلاحات R43 | مجوز + بازبینی |
| O-3 | `PHASE6_PLAN.md` متناقض (پیش‌ثبت vs «ACCEPTED/D-047») | تصمیم حاکمیتی |
| O-4 | ۵۹/۷۸ ماژول تست Guardian نیازمند pytest | مجوز نصب یا پذیرش `NOT_RUN` |
| O-5 | شاخهٔ `integration/mission23-canonical-source-map-20261229` روی SHA شکسته `7c4e7b8` است | تعیین تکلیف (حذف/بازسازی) |

## ۸) جمع‌بندی یک‌خطی

انتقال ML-012 درست انجام شد و ۲۷/۲۷ آن روی Python 3.11.2 تأیید می‌شود؛ اما مبنای آن (۷ تست قرمز، ۳ fail-open) باید به `5d8060b` جابه‌جا شود — جابه‌جایی‌ای که هیچ کاری را از دست نمی‌دهد و مبنای سبز ۲۵۵تستی را برمی‌گرداند — و «انتقال کامل Guardian» باید از `19a19fd` انجام شود، نه از PR #43 با ۲۵ ماژول.
