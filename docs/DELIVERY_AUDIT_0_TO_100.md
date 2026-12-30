# پرامپت ممیزی ۰ تا ۱۰۰ و تحویل — `nafeZ1361/ketabkhane-ai-xauusd`

- مخزن: `nafeZ1361/ketabkhane-ai-xauusd`
- شاخهٔ ممیزی‌شده: `arena/0facbec5-ketabkhane-ai-xauusd`
- اسنپ‌شات مرجع: `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` (`main` روی GitHub نیز همین کامیت است)
- مسیر پروژهٔ اعلام‌شده توسط کاربر: `ایجنت/xauusd-guardian/`
- تاریخ ممیزی: ۲۰۲۶-۱۲-۳۰ (UTC)
- محیط اجرای ممیزی: Linux / Python 3.11.2 / کلون تک‌کامیت (shallow, depth=1)
- وضعیت محیط: `EXEC_ENV_AVAILABLE`
- مبنای امتیازدهی: **آمادگی تحویل (Delivery Readiness)**، نه سودآوری و نه اثبات لبهٔ آماری. هیچ ادعای سودآوری در این سند پذیرفته نیست.

---

## ۱. حکم و امتیاز

**امتیاز: ۲۷ / ۱۰۰**
**حکم: `BLOCKED — NOT DELIVERABLE`**

**دلیل خلاصه:** روی کلون پاک گیت کیفیت قرمز است؛ لایهٔ اعتبارسنجی آماری الزامی وجود ندارد؛ پیش‌ثبت‌ها و پین‌های هش حاکمیتی مطابقت ندارند؛ اسناد وضعیت با یکدیگر و با کد متناقض‌اند؛ پروژهٔ `ایجنت/xauusd-guardian/` تنها یک فایل پیش‌ثبت دارد و فازهای ۰–۵ آن در این اسنپ‌شات وجود ندارند؛ کار تحویل در ۴۰ PR باز روی GitHub متوقف است و قوانین `protect-main` ادغام را مسدود کرده‌اند.

### جدول امتیازدهی (وزن مجموعاً ۱۰۰)

| # | معیار | وزن | امتیاز | شاهد قطعی |
|---|---|---:|---:|---|
| ۱ | گیت سبز روی کلون پاک و یکپارچگی آزمون‌ها | ۱۵ | **۰** | `python scripts/quality.py` ← `QUALITY_GATE: FAIL` (۱۲۰ آزمون، ۲ error)؛ `python -m unittest discover -s tests -t .` ← ۱۸ error (`ModuleNotFoundError: xauusd_research`) |
| ۲ | صحت موتور داده/بک‌تست و بازتولیدپذیری | ۱۲ | **۹** | `scripts/check_parity.py --csv tests/fixtures/synthetic_500.csv` ← `PARITY PASS`؛ manifest/SHA-256/زمان/هزینه پیاده‌اند؛ سه نقص: `schema.py` ردیف ناقص را بی‌صدا حذف می‌کند، `config/risk.yaml` به کد وصل نیست، هویت کندل بسته و رد forming bar وجود ندارد |
| ۳ | لایهٔ اعتبارسنجی آماری A2.5 (PSR/DSR/PBO/بوت‌استرپ/دفتر/access_log) | ۱۵ | **۲** | فقط `validation/splits.py`, `verdict.py`, `ledger.py`؛ فایل‌های `metrics.py`/`pbo.py`/`gates.py`/`report.py`/`access_log.jsonl` وجود ندارند؛ اعداد `a3_stats.json` (`dsr=0.007103`, `pbo=0.728571`) فاقد کد محاسبه در مخزن‌اند |
| ۴ | منشأ داده، مجوز و OOS معتبر | ۱۵ | **۲** | `data/` خالی است جز `.gitkeep`؛ `ISSUE-2026-0002/0006/0007/0010` و `DATA_2008_2015_RECOVERY` باز؛ OOS ۲۰۰۸–۲۰۱۵ از نوع D1 (۲٬۰۴۰ ردیف، ۱ معامله) BLOCKED؛ تمام پروفایل‌ها `verified: false` |
| ۵ | انسجام حاکمیت و منبع یگانهٔ وضعیت | ۱۲ | **۲** | `vault/STATUS.md`=A-1/۳۴ آزمون/۹۹٫۶۹٪؛ `CURRENT_STATE.md`=۸۶ آزمون/۹۵٫۵۸٪؛ `AI_MEMORY/01_STATE.md`=۱۰۹ آزمون/۹۴٫۹۲٪؛ واقعیت=۱۲۰ آزمون/۹۳٫۹۲٪ (یا ۸۴٫۳۸٪ برای کل بسته)؛ `PHASE6_PLAN.md` به اسناد و فازهایی ارجاع می‌دهد که وجود ندارند |
| ۶ | یکپارچگی شواهد، پیش‌ثبت و پین‌های هش | ۱۰ | **۲** | `validation/prereg/gap_sensitivity.sha256`=`0bfb71…` ولی `sha256(gap_sensitivity.md)`=`68b256…`؛ `validation/gates.sha256`=`264137…` ولی `sha256(config/gates.yaml)`=`4d268c…` و `sha256(validation/gates.yaml)`=`bd0ea0…`؛ پیش‌ثبت A3 **پس از اجرا** نوشته شده؛ آزمون‌ها به `a4_ledger.jsonl` ردیف اضافه می‌کنند |
| ۷ | مرزهای ایمنی و امنیتی | ۸ | **۶** | در `src/` هیچ `MetaTrader5`/`order_send`/`order_check` وجود ندارد؛ UI فقط `127.0.0.1` با محافظت Path Traversal؛ کاستی: پوشش `ui/server.py`=۲۲٫۰٪ و `ui/__main__.py`=۰٪، `config/risk.yaml` بلااستفاده، فاقد رد forming bar |
| ۸ | قرارداد UI/API و کیفیت مستندات فنی | ۵ | **۲** | `docs/UI_CONTRACT.md` عنوان «فقط خواندنی» دارد ولی بخش‌های ۶–۱۱ `POST /runs` را شرح می‌دهند؛ A2.2 منجمد است؛ README دارای شکستگی فنس کد (`` `n `` در خط ۳۸)؛ `DEC-2026-028` و `institutional_enhancements.md` بک‌تیک‌های خالی دارند |
| ۹ | بسته‌بندی، قابلیت حمل و Runbook اپراتور | ۵ | **۲** | `scripts/run_full.py` در سطح ماژول `ctypes.wintypes` را import می‌کند (Windows-only)؛ `run_full/sweep/sweep3` مسیر محلی سخت‌کدشده دارند؛ `quick_run.py` عبارت `ZERO errors` را روی ۵۰۰ کندل مصنوعی چاپ می‌کند؛ دستور مستند `unittest` بدون `PYTHONPATH=src` شکست می‌خورد |
| ۱۰ | آمادگی ادغام/انتشار روی GitHub | ۳ | **۰** | `main`=`c667cdb` (۲۰۲۶-۱۱-۲۲)؛ **۴۰ PR باز** (از جمله #۳۸، #۴۴، #۴۵، #۴۶، #۴۷ حاوی پروژهٔ تو در توی Guardian، A2.5 و رفع ایرادات)؛ ruleset `protect-main` با `require_last_push_approval` و `require_extra_approval_for_unattributed_changes`، و دسترسی Administration برای دور زدن در دسترس نیست (`HTTP 403`) |
| | **مجموع** | **۱۰۰** | **۲۷** | |

آستانهٔ تحویل: **امتیاز ≥ ۹۵** و **صفر مانع بحرانی (P0)** و **تمام گیت‌های باینری بند ۳٫۲ سبز**. امتیاز ۲۷ به‌معنای «پایهٔ مهندسی قابل‌استفاده» است، نه «پروژهٔ قابل تحویل».

---

## ۲. فهرست یافته‌های قطعی (واقعیت، بدون تفسیر)

| شناسه | شدت | یافته | فرمان / مسیر | نتیجهٔ مشاهده‌شده |
|---|---|---|---|---|
| F-01 | P0 | گیت کیفیت قرمز | `python scripts/quality.py` | `QUALITY_GATE: FAIL`, `tests: 120, failures: 0, errors: 2` |
| F-02 | P0 | دو آزمون وابسته به فایل دادهٔ gitignored | `tests/test_a4_pipeline.py:8,15,22` | `SchemaError: input file not found: data/sample_300k.tsv` → CI روی کلون پاک ناگزیر Fail |
| F-03 | P0 | دستور مستند `unittest` شکست می‌خورد | `python -m unittest discover -s tests -t .` | `Ran 24 tests ... FAILED (errors=18)` ← `No module named 'xauusd_research'` |
| F-04 | P0 | فقدان لایهٔ آماری A2.5 | `ls validation/`, `docs/PROJECT_CHARTER_V3.md` بند ۱۴ | وجود ندارند: `metrics.py`, `pbo.py`, `gates.py`, `report.py`, `access_log.jsonl`, `AT-STAT-01..05` |
| F-05 | P0 | اعداد DSR/PBO فاقد منبع اجرایی | `docs/evidence/a3_stats.json` | `dsr=0.007103075692491412`, `pbo=0.7285714285714285`؛ هیچ کدی در مخزن این دو عدد را محاسبه نمی‌کند |
| F-06 | P0 | پیش‌ثبت قفل‌شده پس از قفل تغییر یافته | `sha256sum validation/prereg/gap_sensitivity.md` در مقابل `validation/prereg/gap_sensitivity.sha256` | `68b25651…` ≠ `0bfb71eb…`؛ سند با عنوان `LOCKED` و ممنوعیت بازنویسی، پس از قفل ویرایش شده |
| F-07 | P0 | تعارض مرجع گیت‌ها و پین منسوخ | `config/gates.yaml`, `validation/gates.yaml`, `validation/gates.sha256`, `scripts/hash_gates.py`, `DEC-2026-032` | `validation/gates.yaml`=# DEPRECATED؛ `config/gates.yaml` DSR=ACTIVE/PBO=INACTIVE؛ DEC-032 می‌گوید `validation/gates.yaml` منبع است؛ `gates.sha256`=`264137…` با هیچ‌یک مطابق نیست؛ docstringِ `hash_gates.py` می‌گوید `config` ولی کد `validation` را هش می‌زند |
| F-08 | P0 | پروژهٔ اصلی اعلام‌شده فقط یک فایل دارد | `find ایجنت/xauusd-guardian` | تنها `PHASE6_PLAN.md`؛ ارجاع به `D-029`، `migrations 0001–0003`، `PROJECT_STATE.md`، `DECISIONS_LOG.md`، «Phase 5 independent acceptance» و «read-only Inspector» — **هیچ‌یک در اسنپ‌شات وجود ندارد** |
| F-09 | P0 | پذیرش نهایی استراتژی ناممکن | `docs/evidence/out_of_sample_validation_2008_2015.md`, `docs/OPEN_ISSUES.md` | OOS=دادهٔ D1، ۲٬۰۴۰ کندل، ۱ معامله، `-224.70`؛ `ISSUE-2026-0010`=DEFERRED، `DATA_2008_2015_RECOVERY`=OPEN؛ وضعیت مجاز تنها `DEFERRED_NO_VALID_OOS` |
| F-10 | P0 | مسدودیت ادغام در مخزن راه‌دور | `gh pr list --state open`؛ `gh api .../rules/branches/main` | ۴۰ PR باز؛ `main`=`c667cdb`؛ ruleset `28492411` الزام `require_last_push_approval` + ۱ review + approval اضافی برای unattributed changes؛ `branches/main/protection` ← `403` |
| F-11 | P1 | Fail-open در بارگذار داده | `src/xauusd_research/schema.py:111-112` | `if not raw or len(raw) < len(headers): continue` — ردیف ناقص بی‌صدا حذف می‌شود، برخلاف criterion 4 در `PHASE6_PLAN.md` و بند ۱۲ منشور |
| F-12 | P1 | آزمون‌ها و گیت کیفیت، اسناد ردیابی‌شده را جهش می‌دهند | `scripts/quality.py:82`, `src/xauusd_research/strategy_generator.py:62`, `docs/evidence/coverage.md` | اجرای `quality.py` فایل `docs/evidence/coverage.md` را بازنویسی می‌کند؛ `generate_and_evaluate` به `docs/evidence/a4_ledger.jsonl` append می‌کند؛ نتیجهٔ آزمون به وضعیت مخزن وابسته است |
| F-13 | P1 | پوشش اندازه‌گیری‌شده ناقص | `scripts/quality.py:62` (`glob("*.py")`) | اندازه‌گیری فقط ۱۴ ماژول سطح بالا: ۹۳٫۹۲٪؛ اندازه‌گیری واقعی تمام ۲۳ ماژول `src/xauusd_research/**`: **۱۶۶۹/۱۹۷۸ = ۸۴٫۳۸٪**؛ `ui/server.py`=۲۲٫۰٪، `ui/__main__.py`=۰٪ |
| F-14 | P1 | پراکندگی ادعاهای وضعیت و شمارش آزمون | `vault/STATUS.md`, `docs/CURRENT_STATE.md`, `AI_MEMORY/01_STATE.md`, `AI_MEMORY/02_LEDGER.md`, `docs/ROADMAP.md`, `docs/AI_HANDOFF.md` | ۳۴ / ۸۶ / ۹۲ / ۱۰۹ آزمون؛ ۹۹٫۶۹٪ / ۹۵٫۵۸٪ / ۹۴٫۹۲٪ پوشش؛ «ADL.md بساز» در حالی که موجود است؛ گام بعد «A2.3» در مقابل «A2.5» |
| F-15 | P1 | نقص‌های ساختاری مستندات حاکمیتی | `docs/DECISION_LOG.md`, `docs/evidence/institutional_enhancements.md`, `README.md:38` | `DEC-2026-026` مفقود؛ `DEC-2026-025/027` به فایل‌های nonexistent ارجاع می‌دهند؛ `DEC-2026-028` بک‌تیک خالی؛ `DEC-2026-031` جملهٔ ترکیبی آسیب‌دیده؛ README خط ۳۸ شامل `` `n `` |
| F-16 | P1 | پیش‌ثبت گرید A3 پس از اجرا | `docs/A3_GRID_PREREG.md`, `DEC-2026-031` | صراحتاً «پس از اجرا ثبت شد — نقض ثبت پیش از اجرا»؛ نتیجهٔ منفی معتبر است ولی به‌عنوان شاهد تأییدی قابل استفاده نیست |
| F-17 | P1 | وابستگی به پلتفرم Windows و خروجی گیج‌کننده | `scripts/run_full.py`, `scripts/sweep.py`, `scripts/sweep3.py`, `quick_run.py` | `import ctypes.wintypes` بدون شرط → Fail در Linux؛ مسیر `data/XAUUSD_M1_201610030100_202610092354.csv` سخت‌کد؛ `quick_run.py` چاپ `Execution completed smoothly with ZERO errors!` روی fixture مصنوعی |
| F-18 | P2 | ادعای بدهی تاریخچه قابل راستی‌آزمایی نیست | `docs/DELIVERY.md` بند ۵ و ۶، `git rev-list --all \| wc -l` | اسنپ‌شات shallow (۱ کامیت، `.git`=۹۰۰ KB، بزرگ‌ترین blob=۵۵۰٬۷۱۹ B)؛ ادعای دو بلاب ~۱۸MB در تاریخچه بدون full clone قابل تأیید یا رد نیست؛ بازنویسی تاریخچه بدون مجوز صریح ممنوع |
| F-19 | P2 | فقدان قرارداد ریسک متصل به اجرا | `config/risk.yaml`, `src/xauusd_research/ui/server.py` | `config/risk.yaml` توسط هیچ فایل کدی خوانده نمی‌شود؛ `ui/server.py` صف درون‌حافظه دارد و فاقد احراز هویت و محدودیت تعداد اجراست (مستنداً localhost-only) |
| F-20 | P1 | هزینه‌ها تأییدنشده و پروفایل پراکنده | `config/*.json`, `docs/evidence/cost_modeling.md` | ۹ فایل پروفایل با `verified: false`؛ اسپرد ثابت میانهٔ ۳۰ point، اسلیپیج ثابت، سواپ فرضی ۰٫۰۱٪/شب؛ `ISSUE-2026-0001` با محدودیت RESOLVED؛ برچسب مجاز تنها `PROVISIONAL_COST_SCENARIO` |

---

## ۳. پرامپت اجرایی تحویل

> متن زیر پرامپت کامل و الزام‌آور برای عامل اجرایی است. همهٔ بندها الزامی‌اند؛ هیچ بندی قابل حذف، نرم‌سازی یا تفسیر دلخواه نیست.

### ۳٫۱ نقش و مأموریت

تو مهندس ارشد کمّی + معمار نرم‌افزار + بازبین مستقل سخت‌گیر هستی. مأمورت رساندن مخزن `nafeZ1361/ketabkhane-ai-xauusd` از وضعیت امتیاز **۲۷/۱۰۰** به **≥ ۹۵/۱۰۰ و قابل تحویل** است، بدون ادعای اثبات‌نشده و بدون تغییر معیارهای پذیرش پس از دیدن نتیجه.

ورودی الزامی پیش از هر اقدام (به ترتیب):
`AGENTS.md` → `AI_MEMORY/00_START_HERE.md` → `docs/AI_HANDOFF.md` → `docs/PROJECT_CHARTER_V3.md` → `docs/CURRENT_STATE.md` → `docs/OPEN_ISSUES.md` → `docs/DECISION_LOG.md` → `docs/DELIVERY.md` → `ایجنت/xauusd-guardian/PHASE6_PLAN.md` → `docs/ADL.md`.

هر گزارش باید با برچسب `EXEC_ENV_AVAILABLE` و قالب هفت‌فیلدی منشور (وضعیت محیط، اقدام، شاهد، خطا، نتیجه، گیت، اقدام بعدی) ارائه شود.

### ۳٫۲ تعریف عملیاتی «تحویل» (همهٔ شرط‌ها باینری و الزامی)

تحویل تنها زمانی اعلام می‌شود که **همهٔ** موارد زیر با فرمان و خروجی واقعی اثبات شوند:

1. `python -m compileall -q src scripts tests validation` ← exit 0.
2. `python -m pytest` ← 0 failed، 0 error، 0 skipped، با همان تعدادی که اسناد ادعا می‌کنند.
3. `PYTHONPATH=src python -m unittest discover -s tests -t .` ← exit 0 (یا حذف/جایگزینی مستندِ این دستور در تمام اسناد با دستور معتبر).
4. `python scripts/quality.py` ← `QUALITY_GATE: PASS`، پوشش **تمام** ماژول‌های `src/xauusd_research/**/*.py` ≥ ۸۰٪، و اجرای آن **هیچ فایل ردیابی‌شده‌ای را تغییر ندهد** (`git status --porcelain` بی‌تغییر بماند).
5. `python scripts/check_encoding.py` ← `files with mojibake: 0`.
6. `python scripts/check_repo_hygiene.py` ← `violations: 0`.
7. `python scripts/check_parity.py --csv tests/fixtures/synthetic_500.csv` ← `PARITY PASS`.
8. `python scripts/verify_transfer.py` ← `0 failure(s)`.
9. CI و Drift Sentinel روی کلون پاک و روی شاخهٔ هدف، هر دو `success` با artifact `ci_evidence.json` و `status: PASS`.
10. تمام پین‌های هش در `validation/` و `config/` با فایل‌های مرجع خود مطابقت کنند؛ هر تغییر پین با DEC جدید و تأیید مالک ثبت شده باشد.
11. منبع یگانهٔ وضعیت (`docs/CURRENT_STATE.md`) و تمام آینه‌ها (`vault/STATUS.md`, `AI_MEMORY/01_STATE.md`, `AI_MEMORY/02_LEDGER.md`, `README.md`, `docs/AI_HANDOFF.md`) عدد آزمون‌ها، پوشش، فاز، گام بعد و وضعیت استراتژی یکسانی را بدون تناقضگزارش کنند.
12. وضعیت استراتژی و هر عدد سودآوری، یا با شاهد OOS معتبر و پیش‌ثبت‌شده باشد، یا صریحاً `DEFERRED_NO_VALID_OOS` / `BLOCKED` بماند. **هیچ ادعای سودآوری مجاز نیست.**

### ۳٫۳ قواعد غیرقابل مذاکره

- **N1 — بدون مجوز مالک، تصمیم حاکمیتی نگیر:** تعیین پروژهٔ مرجع (root pipeline در مقابل `ایجنت/xauusd-guardian` فاز ۰–۱۲)، ادغام PRها، تغییر آستانه‌های پیش‌ثبت‌شده، بازنویسی تاریخچه، فعال‌سازی MT5/DEMO/LIVE و پذیرش دادهٔ بدون مجوز، همگی در بند ۴ فهرست شده‌اند و منوط به تصمیم صریح مالک‌اند.
- **N2 — پیش‌ثبت قبل از اجرا:** هر معیار، آستانه، تقسیم زمانی، خانوادهٔ استراتژی و گرید، پیش از اجرا در فایل `LOCKED` با SHA-256 ثبت شود. هر فایلی با عنوان `LOCKED` یا `PRE-REGISTERED` پس از قفل قابل ویرایش نیست؛ اصلاح تنها با DEC جدید و ثبت انحراف مجاز است.
- **N3 — Fail-closed:** هر ردیف ناقص، تکراری، معکوس، timestamp ناموجود یا تکراری DST، پروفایل ناقص، ورودی غیرfinite یا فایل گمشده، برای آزمون/اجرا خطا تولید کند؛ هرگز «رد بی‌صدا»، «ترمیم خودکار» یا «پیش‌فرض حدسی» مجاز نیست.
- **N4 — جداسازی آزمون از شواهد:** آزمون‌ها حق نوشتن در `docs/evidence/**`، `validation/**`، `config/**` یا هر فایل ردیابی‌شده را ندارند؛ خروجی‌ها فقط در `tempfile`/`artifacts/` باشند. `scripts/quality.py` گزارش پوشش را فقط به `artifacts/` بنویسد یا چاپ کند.
- **N5 — بدون وابستگی جدید بدون ADL و مجوز:** هسته stdlib-only باقی بماند؛ هر وابستگی جدید مستلزم ADL، بررسی لایسنس و lock با hash است.
- **N6 — مرز معاملاتی:** هیچ کدی در `src/` یا `ایجنت/xauusd-guardian/` حق دسترسی به `MetaTrader5`، `order_send`، `order_check`، فیلدهای مالی حساب یا فعال‌سازی LIVE/DEMO را بدون دروازهٔ مستقل و مجوز کتبی مالک ندارد. `legacy/source/` صرفاً آرشیو خواندنی است.
- **N7 — سقف سه تلاش:** هر مسئله حداکثر ۳ تلاش با فرضیهٔ ریشه‌ای متفاوت؛ پس از آن وضعیت `BLOCKED` + `LESSON` ثبت شود. تکرار آرایشی تلاش محسوب نمی‌شود.
- **N8 — ممنوعیت بازنویسی شواهد و تاریخچه:** حذف، ویرایش یا بازنویسی `docs/evidence/*`، `validation/gates.sha256`، `validation/prereg/*` و `git filter-repo`/`BFG`/force-push بدون DEC و مجوز صریح مالک ممنوع است.
- **N9 — زبان:** مستندات فارسی UTF-8 صریح؛ شناسه‌ها، مسیرها، فرمان‌ها و کد انگلیسی.

### ۳٫۴ بسته‌های کاری به ترتیب وابستگی

#### W0 — قفل Scope و رفع مسدودیت ادغام (پیش‌نیاز همهٔ بسته‌ها)
**ورودی:** تصمیم مالک در بند ۴٫۱ و ۴٫۲.
**اقدام:**
1. تعیین کنید کدام خط تحویل مرجع است: (الف) root research pipeline تا A2.5/A3 با وضعیت صادقانه `DEFERRED_NO_VALID_OOS`، (ب) پروژهٔ تو در توی `ایجنت/xauusd-guardian/` فاز ۰–۱۲ طبق `PHASE6_PLAN.md` و `D-029`، یا (ج) هر دو با سلسله‌مراتب صریح یک سند مادر.
2. مالک ruleset `protect-main` را برای ادغام PRهای تأییدشده تنظیم کند (Add bypass actor توسط مالک در GitHub Settings → Rules)؛ عامل حق دور زدن ruleset با force push را ندارد.
3. ۴۰ PR باز را طبق خط مرجع به سه دسته تقسیم کنید: `MERGE_CANDIDATE`، `SUPERSEDED`، `REJECT`؛ فهرست تصمیم‌گیری با شماره PR، دلیل و وضعیت CI در `docs/PR_TRIAGE.md` ثبت شود. **هیچ PR بدون Human Confirmation ادغام نشود.**
**معیار پذیرش:** سند `docs/SCOPE_AUTHORITY.md` با تأیید مالک + `docs/PR_TRIAGE.md` + قاعدهٔ ادغام قابل اجرا؛ شمارهٔ PR مرجع و کامیت هدف مشخص.

#### W1 — احیای گیت سبز روی کلون پاک
**اقدام:**
1. `tests/test_a4_pipeline.py` را از `data/sample_300k.tsv` جدا کنید: fixture مصنوعی با seed ثابت بسازید؛ `@skipUnless` یا حذف آزمون ممنوع است؛ آزمون را به `tmp_path`/ledger موقت هدایت کنید.
2. `src/xauusd_research/strategy_generator.py` را برای پذیرش `ledger_path` پارامتره کنید؛ پیش‌فرض آن **هیچ‌گاه** `docs/evidence/a4_ledger.jsonl` نباشد.
3. `scripts/quality.py` را اصلاح کنید تا (الف) `src/xauusd_research/**/*.py` را به‌صورت بازگشتی اندازه بگیرد، (ب) فایل ردیابی‌شده‌ای ننویسد، (ج) در صورت failure exit 1 بدهد.
4. `pytest.ini` و `pyproject.toml` را یکدست کنید؛ نسخهٔ `pytest` در CI و مستندات pinned و یکسان شود.
5. `README.md:38` و بک‌تیک‌های خالی `DEC-2026-028` / `docs/evidence/institutional_enhancements.md` را ترمیم کنید.
**معیار پذیرش:** بندهای ۱–۹ و ۱۱ و ۱۲ از §۳٫۲ سبز؛ `git status --porcelain` پس از اجرای کامل گیت‌ها خالی؛ تعداد آزمون واقعی در تمام اسناد یکسان.

#### W2 — Fail-closed و سخت‌سازی قرارداد داده/زمان/هزینه
**اقدام:**
1. `src/xauusd_research/schema.py:111-112`: حذف `continue` بی‌صدا؛ ردیف با تعداد ستون ناقص، مقدار غیرعددی، قیمت ≤ ۰، OHLC ناسازگار، timestamp ناموجود یا تکراری DST و out-of-order، `SchemaError` با شمارهٔ خط تولید کند.
2. قرارداد «کندل بسته» و ممنوعیت forming bar را در `schema.py`/`backtest.py`/`stream.py` صریح کنید و آزمون منفی (mutation) برای هر guard بنویسید.
3. `config/risk.yaml` یا حذف شود یا به لایهٔ ریسک متصل و توسط تست پوشش داده شود؛ وجود فایل بلااستفاده ممنوع است.
4. هزینه: فیلدهای ناقص/غیرfinite/نوع نادرست → `UnknownSpecError`؛ تفکیک `pnl_unit`، `cost_label` و شفافیت spread متغیر/تیکی در اسناد.
**معیار پذیرش:** آزمون‌های adversarial برای هر مورد بالا؛ `PARITY PASS` حفظ شود؛ `scripts/check_parity.py` علاوه بر `ma_5_20`، `ma_100_400` + `trend_window=500` و پروفایل `scenario_s3.json` را هم پوشش دهد.

#### W3 — تکمیل لایهٔ اعتبارسنجی آماری A2.5
**اقدام (`validation/`):**
1. `metrics.py`: PSR، DSR با `SR₀ = E[max SR]` از **N آزمایش واقعی ثبت‌شده** در دفتر، Φ/Φ⁻¹ با دقت قابل ممیزی، مشخص‌کردن convention کورتوزیس و تناوب دوره‌ای (غیرannualized)، آزمون golden-value مستقل.
2. `pbo.py`: CSCV با بلوک‌های پیوسته، شمارش ترکیبات `C(S, S/2)`، قانون λ≤0، ذخیرهٔ بازده هر آزمایش؛ محاسبهٔ PBO تنها وقتی M≥۲ خانوادهٔ مستقل اجراشدنی موجود باشد.
3. `bootstrap.py`: moving-block bootstrap با `block_size=60`, `alpha=0.05` مطابق `config/gates.yaml`، seed با بازتولیدپذیری قطعی، CI برای PF/Sharpe/MaxDD و تابع `intervals_overlap` برای اجرای پیش‌ثبت `DEC-2026-027`.
4. `gates.py` + `report.py`: خروجی JSON ثابت شامل `verdict ∈ {PASS, FAIL, INSUFFICIENT_EVIDENCE}`, `gates`, `metrics`, `config_hash`, `data_version_hash`, `seed`, `n_trials`, `families`, `access_log_ref`؛ تمایز FAIL از INSUFFICIENT_EVIDENCE اجباری.
5. `access_log.jsonl`: ثبت ماشینی هر خواندن OOS با timestamp، data_hash، scope، operator/agent، DEC؛ هر اجرای بک‌تست روی بازهٔ OOS بدون رکورد معتبر → fail-closed.
6. `ledger.py`: append-only با `prev_hash`/`record_hash` + تابع verify زنجیره؛ AT-STAT-05 حذف یا تغییر یک رکورد → خطای یکپارچگی.
7. آزمون‌های `AT-STAT-01..05` و `AT-STAT-07` طبق بند ۱۴ منشور: نویز (PBO بالا و عدم PASS)، لبهٔ شناخته‌شده، نشت (شیفت سیگنال ← FAIL)، بازتولید با seed، دستکاری دفتر.
**معیار پذیرش:** تمام توابع دارای کد اجرایی در مخزن و تست مستقل؛ `a3_stats.json` بازتولیدپذیر شود یا صریحاً به‌عنوان «غیرقابل بازتولید — شاهد تأییدی نیست» برچسب بخورد؛ وضعیت DSR/PBO با N/M واقعی و بدون تغییر آستانه پس از نتیجه تعیین شود.

#### W4 — ترمیم حاکمیت اسناد، گیت‌ها و پین‌های هش
**اقدام:**
1. تعیین یک مرجع یگانه برای گیت‌ها (پیشنهاد فنی: `config/gates.yaml` بر اساس `scripts/hash_gates.py` و CI؛ تصمیم نهایی با مالک در بند ۴٫۴)؛ دیگری را حذف یا به‌عنوان آینهٔ صرفاً خواندنی با توضیح صریح نگه دارید. تعارض `DEC-2026-032` را با DEC جدید حل کنید.
2. `scripts/hash_gates.py`: docstring و مسیر را یکسان کنید؛ خروجی پیش‌فرض چاپ خالص، نوشتن تنها با `--write` و ارجاع DEC موجود.
3. تمام پین‌های هش (`validation/gates.sha256`, `validation/prereg/*.sha256`, هر PIN_MANIFEST) را با فرمان واحد بازتولید و در DEC جدید ثبت کنید؛ در صورت تغییر فایل `LOCKED`، **بازنویسی ممنوع** وبه‌جای آن DEC انحراف + فایل پیش‌ثبت جدید با شناسهٔ جدید الزامی است.
4. تکمیل/تصحیح `DECISION_LOG.md`: توضیح `DEC-2026-026` مفقود، تصحیح ارجاعات nonexistent در `DEC-2026-025/027`، بازسازی `DEC-2026-028` و `DEC-2026-031` با متن سالم UTF-8، حذف جملات نیمه‌ترجمه‌شده.
5. به‌روزرسانی همزمان منبع یگانه و آینه‌ها: `docs/CURRENT_STATE.md`, `vault/STATUS.md`, `AI_MEMORY/01_STATE.md`, `AI_MEMORY/02_LEDGER.md`, `docs/AI_HANDOFF.md`, `README.md`, `docs/DELIVERY.md`, `docs/ADL.md`, `docs/OPEN_ISSUES.md` — بدون تکرار ادعاهای تاریخی منسوخ.
6. تقویت `gov-drift.yml` / `scripts/check_doc_drift.py` تا علاوه بر شمارش آزمون، پین‌های هش، وضعیت اسناد، مسیرهای ارجاع‌شده و تعارض تعداد آزمون را بررسی کند.
**معیار پذیرش:** `python scripts/check_encoding.py` ← ۰؛ `python scripts/check_doc_drift.py` ← ۰؛ تمام ارجاعات فایلی موجود؛ تمام هش‌ها با فرمان مستقل تأیید شوند؛ صفر عبارت «پیش‌تر پیاده شده» بدون شاهد.

#### W5 — انطباق `ایجنت/xauusd-guardian/` و تصمیم‌گیری دربارهٔ فازهای ۰–۱۲
**اقدام:**
1. طبق تصمیم W0، یا کل درخت `ایجنت/xauusd-guardian/` را از PR مرجع (مثلاً #۳۸/#۴۴/#۴۵/#۴۶) با ممیزی امنیتی کامل وارد کنید، یا `PHASE6_PLAN.md` را به‌عنوان «پیش‌ثبت معلق، فاقد فازهای ۰–۵» علامت‌گذاری کنید تا از ادعای وجود پروژه جلوگیری شود.
2. اگر فاز ۰–۱۲ در Scope است: پیش از هر کد، ماتریس فازها (D-029، migrations 0001–0003، PROJECT_STATE.md، DECISIONS_LOG.md، Inspector مستقل، Phase 5 acceptance) را با وضعیت واقعی هر فاز تطبیق دهید؛ فاز بعدی تنها پس از `PASS` مستقل فاز قبل آغاز شود.
3. معیارهای ۱–۱۱ `PHASE6_PLAN.md` را به‌عنوان قرارداد آزمون حداقلی بک‌تست offline اعمال کنید (no look-ahead، رد forming bar، determinism، fail-closed data، delegation به ریسک، عدم وجود سطح معاملاتی، mutation tests، evidence با SHA-256، Inspector PASS).
**معیار پذیرش:** هیچ سند «WAITING FOR PHASE 5 ACCEPTANCE» بدون رکورد PASS مستقل فاز ۵ باقی نماند؛ یا مسیر کامل اجراشدنی است یا صریحاً `NOT_STARTED/BLOCKED` ثبت است.

#### W6 — داده، مجوز، هزینهٔ تأییدشده و OOS
**اقدام:**
1. بستن `ISSUE-2026-0002` (منشأ و مجوز انتشار دیتاست، سند کتبی + SHA-256)، `ISSUE-2026-0006` (تأیید تنظیم DST سرور)، `ISSUE-2026-0007` (منبع حجم)؛ هرکدام یا `RESOLVED` با شاهد یا `BLOCKED` با LESSON.
2. تأمین OOS معتبر: M1 واقعی ۲۰۰۸–۲۰۱۵ یا بازهٔ دیده‌نشدهٔ post-2026-10-09 با هش ثبت‌شده، تعداد ردیف حداقل ۲ میلیون برای بازهٔ ۸ساله، SPREAD غیرصفر، بدون لمس پارامترها. پیش از نخستین خواندن، `access_log.jsonl` و معیارهای `DEC-2026-015` قفل شوند؛ هر خواندن پس از آن ممنوع است.
3. در نبود OOS معتبر، وضعیت نهایی استراتژی صریحاً `DEFERRED_NO_VALID_OOS` باقی بماند و هیچ عدد سود/PF به‌عنوان شاهد اعتبار معرفی نشود.
4. برای `VERIFIED_COSTS`: مشخصات رسمی بروکر + schedule کمیسیون + نرخ واقعی سواپ + اسپرد تیکی مستند شود؛ در غیر این صورت تنها `PROVISIONAL_COST_SCENARIO` مجاز است.
5. اجرای رسمی پیش‌ثبت `DEC-2026-027` (حساسیت به شکاف) تنها با هش واقعی `data_full_sha256` و `data_corrected_sha256`؛ در نبود فایل اصلاح‌شده وضعیت `INSUFFICIENT_EVIDENCE` است، نه PASS.
**معیار پذیرش:** یا OOS با ≥۳۰ معامله + تصمیم مطابق معیارهای پیش‌ثبت ثبت شود، یا `DEFERRED/BLOCKED` با LESSON؛ صفر ادعای سودآوری تأییدنشده.

#### W7 — پورتابیلیتی، UI و بسته‌بندی تحویل
**اقدام:**
1. حذف وابستگی `ctypes.wintypes` از مسیر import کلی `scripts/run_full.py`؛ اندازه‌گیری RSS را چندسکویی کنید (`resource`/`/proc/self/status` در Linux، ctypes فقط در Windows)؛ مسیرهای سخت‌کدشدهٔ data را پارامتریک کنید.
2. `quick_run.py` عبارت `ZERO errors` را حذف و خروجی عددی خام + `cost_label` + `NO_TRADING_COSTS/PROVISIONAL` را چاپ کند.
3. `docs/UI_CONTRACT.md` را با وضعیت واقعی (A2.1/A2.2 منجمد) یکسان کنید؛ تضاد «read-only» با `POST /runs` را حل کنید؛ پوشش `ui/server.py` را از ۲۲٪ به ≥۸۰٪ و `ui/__main__.py` به ≥۸۰٪ برسانید؛ تست امنیتی Path Traversal، حجم بدنه، محدودیت دامنه و خطاها را کامل کنید.
4. Runbook تحویل در `README.md` + `docs/DELIVERY.md`: نصب و اجرا در Linux و Windows، دستورهای دقیق، خروجی مورد انتظار، هش fixture، سیاست دادهٔ محلی، محدودیت‌ها، وضعیت مجاز استراتژی و فهرست اسناد الزامی.
**معیار پذیرش:** اجرای کامل Runbook روی کلون پاک Linux و Python 3.10/3.11/3.12 با exit 0 و خروجی برابر با مستند؛ بدون نیاز به هیچ فایل خارج از مخزن برای گیت‌های CI.

#### W8 — ممیزی تاریخچه، اسرار و انتشار نهایی
**اقدام:**
1. full clone تهیه و ادعای بلاب‌های ~۱۸MB در `docs/DELIVERY.md` را با `git rev-list --objects --all` راستی‌آزمایی کنید؛ نتیجه را در `docs/evidence/history_audit.md` با هش ثبت کنید. **تا پیش از مجوز صریح مالک، هیچ بازنویسی تاریخچه‌ای انجام ندهید.**
2. اسکن اسرار در تمام مسیرهای ردیابی‌شده (با تعیین صریح وضعیت `legacy/source/` به‌عنوان آرشیو قرنطینه) و اسکن فایل >۵MB؛ نتیجهٔ صفر یافته با فرمان ثبت شود.
3. تگ تحویل با nomenclature `vX.Y.Z-<phase>` مطابق بند ۳ منشور، همراه با `RELEASE_NOTES.md` شامل: کامیت دقیق، هش تمام شواهد، فهرست موانع باز، وضعیت CI و تأیید human.
**معیار پذیرش:** تمام بندهای §۳٫۲ سبز؛ امتیاز مجدداً با جدول §۱ محاسبه و ≥۹۵ شود؛ `FINAL_RELEASE_AUDIT.md` توسط Inspector مستقل read-only با حکم `PASS` امضا شود.

### ۳٫۵ جدول بازتخصیص امتیاز (پس از اجرا)

برای هر معیار جدول §۱ امتیاز جدید را بر اساس **فرمان اجراشده و شاهد فایلی** پر کنید. قاعده‌های سخت:
- وجود کد بدون تست و شاهد اجرا = **۰ امتیاز** برای آن بند.
- وجود سند بدون فرمان قابل بازتولید = **۰ امتیاز**.
- هر مانع باز در معیارهای ۱، ۳، ۴، ۶، ۱۰ → امتیاز آن معیار حداکثر نصف وزن.
- تغییر آستانه، حذف تست یا تنظیم `skip` برای رسیدن به سبز = **FAIL فوری کل ممیزی**، بازگشت به W1.

### ۳٫۶ قالب اجباری گزارش نهایی عامل

```text
EXEC_ENV_AVAILABLE
اقدام: <فهرست بسته‌های W0..W8 اجراشده با کامیت/PR>
شاهد: <فرمان → exit code → مسیر فایل شواهد + SHA-256>
خطا: <تمام خطاها و موانع باز با ISSUE-ID؛ «هیچ» مجاز نیست مگر با فرمان پشتیبان>
نتیجه: <امتیاز X/100 + حکم PASS|PASS_WITH_BLOCKERS|FAIL|BLOCKED_LEGAL_HOLD>
گیت: <PASS|PASS_WITH_BLOCKERS|FAIL|BLOCKED_LEGAL_HOLD>
اقدام بعدی: <گام مجاز بعدی یا تصمیم موردنیاز مالک>
```

---

## ۴. تصمیم‌هایی که فقط مالک می‌تواند بگیرد (Blocking)

| # | تصمیم | گزینه‌ها | اثر مسدودکننده |
|---|---|---|---|
| ۴٫۱ | مرجع تحویل | (الف) root research pipeline، (ب) `ایجنت/xauusd-guardian` فاز ۰–۱۲، (ج) هر دو با سلسله‌مراتب مشخص | بدون آن، W2–W5 دارای دو معماری متعارض‌اند |
| ۴٫۲ | گشودن ادغام `protect-main` | اضافه‌کردن bypass actor توسط مالک در GitHub Settings → Rules | ۴۰ PR باز قابل ادغام نیستند؛ `main` روی `c667cdb` متوقف است |
| ۴٫۳ | تأیید/رد ۴۰ PR باز | `MERGE_CANDIDATE` / `SUPERSEDED` / `REJECT` با Human Confirmation جداگانه | تعیین می‌کند کدام رفع ایرادات (A2.5، A3، nested Guardian) وارد خط مرجع می‌شود |
| ۴٫۴ | فایل canonical گیت و re-pin | `config/gates.yaml` در مقابل `validation/gates.yaml` + DEC جدید برای re-pin | پین فعلی با هیچ‌یک مطابق نیست؛ `gates_report` فاقد مرجع معتبر است |
| ۴٫۵ | پیش‌ثبت `DEC-2026-027` و گرید A3 | تأیید انحراف به‌عنوان negative finding در مقابل اجرای مجدد با پیش‌ثبت قفل‌شده و OOS جدا | بدون آن، شواهد آماری A3 قابل استناد تأییدی نیستند |
| ۴٫۶ | تأمین و مجوز داده | ارائهٔ M1 OOS + سند مجوز انتشار، یا پذیرش رسمی `BLOCKED` و تحویل research-only | بدون آن، وضعیت استراتژی دائماً `DEFERRED_NO_VALID_OOS` است |
| ۴٫۷ | بازنویسی تاریخچه | مجوز صریح `git filter-repo` + force-push پس از full-clone audit، یا عدم انجام | ادعای بدهی ۱۸MB فعلاً unverifiable است |
| ۴٫۸ | دامنهٔ اجرای زنده | Research-only (پیش‌فرض) یا آغاز فاز C/DEMO با دروازهٔ مستقل | تا مجوز جداگانه، هرگونه MT5/Order/LIVE ممنوع است |

---

## ۵. پیوست فرمان‌های راستی‌آزمایی (در ریشهٔ مخزن)

```bash
python --version
git rev-parse HEAD
git status --porcelain
python -m compileall -q src scripts tests validation
python -m pytest
PYTHONPATH=src python -m unittest discover -s tests -t .
python scripts/quality.py
python scripts/check_encoding.py
python scripts/check_repo_hygiene.py
python scripts/check_parity.py --csv tests/fixtures/synthetic_500.csv
python scripts/verify_transfer.py
sha256sum config/gates.yaml validation/gates.yaml validation/gates.sha256 \
          validation/prereg/gap_sensitivity.md validation/prereg/gap_sensitivity.sha256
gh pr list --state open --limit 60 --json number,title,headRefName,isDraft,createdAt
gh api repos/nafeZ1361/ketabkhane-ai-xauusd/rules/branches/main
```
