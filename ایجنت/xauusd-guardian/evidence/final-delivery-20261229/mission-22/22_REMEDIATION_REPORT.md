# 22_REMEDIATION_REPORT — گزارش اصلاح مأموریت ۲۲

## شناسنامه

| مورد | مقدار |
|---|---|
| مأموریت | ۲۲ — REJECTED CANDIDATE REMEDIATION AND NEW RELEASE CANDIDATE |
| مخزن | `nafeZ1361/ketabkhane-ai-xauusd` |
| شاخهٔ اجرا | `arena/6b394740-ketabkhane-ai-xauusd` |
| SHA پایه (fork از `main`) | `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` |
| SHA `main` هنگام اجرا | `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` (بدون تغییر) |
| تاریخ اجرا | 2026-12-29 |
| محیط | Linux / Python 3.11.2 / `pytest` نصب‌نشده |
| `EXECUTION_AUTHORIZATION` | `NONE` |
| **حکم این تحویل** | **`BLOCKED` — دلیل: `EVIDENCE_MISSING` (گزارش مأموریت ۲۱ و ۲۸ disposition آن بازیابی نشد)** |
| **وضعیت Candidate** | **`NOT RELEASE-READY`** |
| تعداد اصلاح انجام‌شده | **۰ (صفر)** |
| تعداد تست افزوده‌شده | **۰ (صفر)** |
| تغییر در کد، پین، آستانه، preregistration | **۰ (صفر)** |

> این گزارش ادعای اصلاح نمی‌کند. هیچ نقصی «اصلاح‌شده» اعلام نشده است، زیرا هیچ نقص تأییدشده‌ای از مأموریت ۲۱ در دسترس نبود.

---

## ۱) حکم اجرایی

طبق دستور صریح مرحله ۱ مأموریت:

> «اگر گزارش یا patch قبلی موجود نیست، حدس نزن و همان ابتدا BLOCKED ثبت کن.»

گزارش `21_INDEPENDENT_RELEASE_CANDIDATE_AUDIT.md` — که مرجع ۲۸ disposition است — در هیچ جای این مخزن، هیچ شاخهٔ ریموت، هیچ PR، هیچ history محلی و هیچ مسیری از فایل‌سیستم این محیط وجود ندارد. بنابراین:

- **۲۸ disposition بازیابی‌شده: ۰ از ۲۸.**
- تبدیل نقص‌ها به «شناسه، فایل، علت، شدت، تست بازتولیدکننده، معیار پذیرش» **غیرممکن** است؛ انجام آن فقط با ساختن شناسه/علت/فایلِ حدسی ممکن بود که ممنوع است.
- در نتیجه مرحله ۲ و ۳ (اصلاح به ترتیب خطر) **اجرا نشد**، چون لیست نقص موجود نیست و «اصلاح حداقلی» بدون نقص مرجع معنا ندارد.
- هیچ patch کدی تولید نشد. `22_RELEASE_CANDIDATE.patch` عمداً **بدون هیچ hunk** است.

---

## ۲) مرحله ۱ — بازیابی شواهد (اجرا شده، با خروجی واقعی)

### ۲.۱ روش و دامنه

بازیابی در پنج لایه انجام شد تا ادعای «موجود نیست» قابل اتکا باشد.

| # | لایه | فرمان/روش | نتیجهٔ واقعی |
|---|---|---|---|
| L1 | درخت کاری محلی | `find . -name "*INDEPENDENT_RELEASE_CANDIDATE_AUDIT*"`، `grep -rl` روی کل مخزن | **۰ مورد**. پوشهٔ `ایجنت/xauusd-guardian/` فقط شامل `PHASE6_PLAN.md` است (۱ فایل) |
| L2 | history محلی git | `git log --all --oneline`، `git reflog --all`، `git stash list`، `git fsck --lost-found --dangling`، `git worktree list` | history محلی **۱ کامیت** (`c667cdb`، کلون)؛ stash خالی؛ `fsck` هیچ object معلق برنگرداند؛ **۱ worktree**؛ شاخه‌های محلی: فقط `main` و شاخهٔ این نشست |
| L3 | کل فایل‌سیستم محیط | `find /home/user …`، `find / …` برای نام گزارش و پوشهٔ `*guardian*` | **۰ مورد**. تنها مسیر guardian: همان `ایجنت/xauusd-guardian` مخزن |
| L4 | تمام refهای ریموت | `git ls-remote origin` → **۱۷۳ ref** = ۹۱ `refs/heads/*` + ۸۱ `refs/pull/*` + `HEAD` (بازشمارش پس از push این شاخه: ۱۷۴ = ۹۲ head + ۸۱ pull + HEAD)؛ سپس `git fetch --depth=1 --filter=blob:none origin '+refs/heads/*:refs/tmp/all/*'` و `git ls-tree -r --name-only` روی **هر ۹۱ شاخه** | **۰ مورد** برای `21_INDEPENDENT_RELEASE_CANDIDATE_AUDIT.md`. هیچ مسیری با الگوی `/2[0-9]_`، `RELEASE_CANDIDATE`، `MISSION-2x`، `final-delivery-20261228` یا `mission-21` یافت نشد |
| L5 | GitHub API | `gh api -X GET search/code -f q="21_INDEPENDENT_RELEASE_CANDIDATE_AUDIT repo:nafeZ1361/ketabkhane-ai-xauusd"` | `total_count = 0` (با احتیاط: code search گیت‌هاب پیش‌فرض فقط شاخهٔ default را ایندکس می‌کند؛ به همین دلیل L4 به‌عنوان شاهد قوی‌تر تلقی می‌شود) |

### ۲.۲ شواهد مکمل: هیچ رجیستری با ۲۸ disposition وجود ندارد

همهٔ رجیستری‌های یافتهٔ موجود در شاخه‌های بازیابی‌شده شمارش شد؛ هیچ‌کدام ۲۸ ردیف ندارد:

| رجیستری | شاخه / SHA | تعداد یافته | برابر ۲۸؟ |
|---|---|---|---|
| `evidence/final-delivery-20261225/FINDINGS_REGISTER.md` | `arena/10bc6d84…` @ `5d8060b` | ۲۲ (`MF-01`…`MF-22`) | خیر |
| `evidence/pr44-release-gate-20261225/FINDINGS_REGISTER.md` | `arena/10bc6d84…` @ `5d8060b` | ۲۲ (`F-01`…`F-22`) | خیر |
| `evidence/final-delivery-20261227/01_REPOSITORY_FORENSIC_AUDIT.md` | `arena/5ff2f2d8…` @ `093f7a0` | ۱۳ (`F-01`…`F-13`) | خیر |
| `evidence/pr43-remediation-20261225/REMEDIATION_REPORT.md` | `codex/guardian-ledger-integrity-20261211` @ `d338d4b` | ۱۱ (`R43-01`…`R43-11`) | خیر |

### ۲.۳ شواهد مکمل: هیچ کار ریموتی بعد از ۲۰۲۶-۱۲-۲۷ وجود ندارد

- جدیدترین کامیت ریموت: `2026-12-27 22:05:52 +0330` روی `integration/pr44-pr46-delivery-20261227`.
- جدیدترین PR: **#46** (باز، `2026-12-27`، `arena/5ff2f2d8…`). مجموع PRها: ۴۶.
- هیچ شاخه، PR، کامیت یا پوشهٔ evidence با تاریخ ۲۰۲۶-۱۲-۲۸ یا ۲۰۲۶-۱۲-۲۹ وجود ندارد.

**نتیجهٔ مرحله ۱: `BLOCKED` (EVIDENCE_MISSING). بازیابی ناموفق بود؛ هیچ حدسی انجام نشد.**

---

## ۳) dispositionهای ۲۸گانه — وضعیت واقعی

جدول زیر **۲۸ اسلات** را ثبت می‌کند، چون مأموریت تعداد را ۲۸ اعلام کرده است. شمارهٔ ردیف، **شمارهٔ ترتیبی مفروض** است و **شناسهٔ واقعی نقص نیست**. هیچ فایل، علت، شدت یا تست بازتولیدکننده‌ای ادعا نمی‌شود؛ هر خانه‌ای که با شاهد پر نشده باشد `UNRECOVERABLE` است.

| ردیف | گروه موضوعی (طبق متن مأموریت) | شناسهٔ واقعی | فایل | علت | شدت | تست بازتولیدکننده | معیار پذیرش | وضعیت |
|---|---|---|---|---|---|---|---|---|
| 01 | G1 Guardian fail-open / canonicalization | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 02 | G1 | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 03 | G1 | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 04 | G1 | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 05 | G2 Ledger transaction integrity | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 06 | G2 Ledger transaction integrity | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 07 | G2 Ledger transaction integrity | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 08 | G2 Ledger transaction integrity | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 09 | G2 Kill-switch | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 10 | G2 Kill-switch | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 11 | G3 ML-012 leakage | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 12 | G3 ML-012 leakage | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 13 | G3 Purging | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 14 | G3 Purging | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 15 | G3 مرزبندی زمانی | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 16 | G3 مرزبندی زمانی | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 17 | G4 input/output aliasing | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 18 | G4 input/output aliasing | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 19 | G4 جلوگیری از overwrite | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 20 | G4 جلوگیری از overwrite | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 21 | G5 `gap_factor` | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 22 | G5 `gap_factor` | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 23 | G5 verdict threshold validation | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 24 | G5 verdict threshold validation | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 25 | G6 A3 provenance | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 26 | G6 A3 provenance | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 27 | G6 سایر نقص‌های تأییدشده | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |
| 28 | G6 سایر نقص‌های تأییدشده | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | UNRECOVERABLE | BLOCKED |

> تخصیص تعداد ردیف به هر گروه در این جدول **صرفاً توزیع نمایشی** است؛ مأموریت تعداد هر گروه را مشخص نکرده و این توزیع هیچ ادعای محتوایی ندارد.

### خلاصهٔ گروه‌ها

| گروه | موضوع | تعداد تأییدشدهٔ بازیابی‌شده | وضعیت |
|---|---|---|---|
| G1 | Guardian fail-open و canonicalization | ۰ | BLOCKED |
| G2 | Ledger transaction integrity و kill-switch | ۰ | BLOCKED |
| G3 | ML-012 leakage، purging، مرزبندی زمانی | ۰ | BLOCKED |
| G4 | input/output aliasing و جلوگیری از overwrite | ۰ | BLOCKED |
| G5 | `gap_factor` و verdict threshold validation | ۰ | BLOCKED |
| G6 | A3 provenance و سایر | ۰ | BLOCKED |

---

## ۴) موجودی واقعی اجزای نام‌برده‌شده (شاهد عینی، جهت رفع ابهام در گام بعد)

برای اینکه گام بعدی سریع شود، وجود/عدم وجود اجزایی که مأموریت نام برده در snapshotهای موجود **راستی‌آزمایی** شد (فقط وجود فایل؛ هیچ داوری دربارهٔ صحت آن‌ها انجام نشده):

| جزء | `main` (`c667cdb`) | `codex/guardian-ledger-integrity-20261211` (`d338d4b`, PR #43) | `arena/10bc6d84` (`5d8060b`, PR #45) | `arena/5ff2f2d8` (`093f7a0`, PR #46) |
|---|---|---|---|---|
| کد Guardian (`ایجنت/xauusd-guardian/src/guardian/**`) | **غایب** (فقط `PHASE6_PLAN.md`) | **موجود** (۲۵ ماژول `.py` در `src/guardian/` از ۲۹۰ فایل پروژه: `storage/db.py`، `domain/market/quality.py`، `domain/risk/*`، `application/*`، `adapters/mt5_readonly.py`) | **غایب** (۰ ماژول `src/guardian/`؛ ۲۷ فایل پروژه، همه evidence/سند) | **غایب** (۰ ماژول `src/guardian/`؛ ۷۲ فایل پروژه) |
| `src/xauusd_research/validation.py` (`gap_factor`) | موجود (خط ۳۵–۸۷) | موجود | موجود | موجود |
| `validation/verdict.py` / `validation/ledger.py` / `validation/splits.py` | موجود | موجود | موجود | موجود |
| `src/xauusd_research/ml_engine/runner.py` (رانر ML-012) | **غایب** | **غایب** | **موجود** | **غایب** |
| `docs/A3_GRID_PREREG.md` | موجود | موجود | موجود | موجود |

مشاهدهٔ مهم: واژگان مأموریت (kill-switch، canonicalization، ML-012، `gap_factor`، verdict threshold، A3 provenance) روی **یک snapshot واحد** نگاشت نمی‌شود؛ بخشی در کد Guardian (PR #43) و بخشی در هستهٔ پژوهش (`main`/PR #45/#46) قرار دارد. بنابراین حتی با وجود گزارش، «SHA مبنا» باید توسط مالک صریحاً تعیین شود.

---

## ۵) چرا حدس نزدم (و چرا این کار درست است)

اگر بدون گزارش مأموریت ۲۱ اقدام به «اصلاح» می‌کردم، یکی از این سه تخلف ناگزیر رخ می‌داد:

1. **جعل شاهد:** ساختن شناسه/علت/فایل برای نقص‌هایی که تأییدِ مستند ندارند.
2. **اصلاح نامرتبط:** تغییر کد بر اساس حدس، که صریحاً ممنوع شده است («اصلاحات نامرتبط را وارد patch نکن»).
3. **ادعای PASS بی‌خروجی:** نوشتن تست سبز برای رفتار دلخواه و اعلام «اصلاح شد».

هر سه با قواعد سخت مخزن (`AI_MEMORY/00_START_HERE.md`: «هیچ ادعای تأییدشده بدون شاهد واقعی») و با محدودیت‌های همین مأموریت («عدم ادعای PASS بدون خروجی واقعی») در تضاد است. بنابراین BLOCKED تنها گزینهٔ صادقانه بود.

---

## ۶) مرحله ۲ و ۳ — وضعیت اجرا

| مرحله | وضعیت | دلیل |
|---|---|---|
| ۲.۱ Guardian fail-open و canonicalization | `NOT_PERFORMED` | نقص تأییدشده در دسترس نیست |
| ۲.۲ Ledger transaction integrity و kill-switch | `NOT_PERFORMED` | همان |
| ۲.۳ ML-012 leakage، purging، مرزبندی زمانی | `NOT_PERFORMED` | همان |
| ۲.۴ input/output aliasing و overwrite | `NOT_PERFORMED` | همان |
| ۲.۵ `gap_factor` و verdict threshold validation | `NOT_PERFORMED` | همان |
| ۲.۶ A3 provenance و سایر | `NOT_PERFORMED` | همان |
| ۳ نوشتن تست بازتولیدکنندهٔ رفتار معیوب | `NOT_PERFORMED` | تستِ نقصِ ناشناخته قابل نوشتن نیست |
| ۳ اصلاح حداقلی + تست مثبت/منفی/fault-injection/regression | `NOT_PERFORMED` | وابسته به مرحلهٔ قبل |

---

## ۷) مرحله ۴ — اعتبارسنجی: چه چیزی واقعاً اجرا شد

این بخش فقط خروجی واقعی ثبت می‌کند. هیچ‌کدام «اعتبارسنجی Candidate» نیست.

| بررسی | وضعیت | خروجی واقعی | شاهد |
|---|---|---|---|
| کاوش توان اجرای سوئیت در این محیط (ENV_PROBE) | `RAN` (اطلاعاتی، **نه** اعتبارسنجی Candidate) | `Ran 120 tests … FAILED (errors=2)`، `exit_code=1`؛ علت ۲ خطا: نبود فایل `data/sample_300k.tsv` (شرط موجود در `main`، همان F-01 که در PR #44/#46 اصلاح شده) | `verification/env_probe.log` |
| نصب `pytest` برای اجرای رسمی سوئیت | `NOT_RUN` | `No module named pytest`؛ نصب وابستگی بدون مجوز ممنوع است | `verification/env_probe.log` |
| اجرای `scripts/quality.py` (coverage) | `NOT_RUN` | نیازمند pytest؛ و موضوع آن Candidate است که وجود ندارد | — |
| `compileall` روی کد تغییرکرده | `NOT_RUN` | هیچ کد تغییرکرده‌ای وجود ندارد (diff خالی) | `22_RELEASE_CANDIDATE.patch` |
| `scripts/check_encoding.py` | `RAN` | `files with mojibake: 0`، `exit=0` (شامل همین اسناد فارسی) | خروجی بالا |
| `scripts/check_repo_hygiene.py` | `RAN` (پیش از کامیت) | `tracked files: 146 violations: 0`، `exit=0`؛ اجرای پس از کامیت در `22_EVIDENCE_COMMIT.txt` | خروجی بالا |
| اعمال‌پذیری patch | `RAN` | `error: No valid patches in input (allow with "--allow-empty")`، `exit=128` — تأیید خالی‌بودن | `22_RELEASE_CANDIDATE.patch` |
| تست متمرکز هر گروه (G1..G6) | `NOT_RUN` | گروه‌ها شناسایی نشده‌اند | — |
| سازگاری Windows | `NOT_RUN` | محیط Linux؛ هیچ تغییری برای آزمودن نیست | — |
| Python 3.11 | `RAN` (محیط) | `Python 3.11.2` | `verification/env_probe.log` |
| CI روی SHA نهایی | `NOT_RUN` | `gh run list --branch arena/6b394740-ketabkhane-ai-xauusd` → `[]`؛ هیچ runی برای این شاخه ساخته نشد (workflowها روی PR/`main` فعال‌اند) | — |

---

## ۸) برای رفع BLOCKED چه چیزی لازم است (دقیق و کوتاه)

هر یک از سه گزینه کافی است:

1. **فایل گزارش:** محتوای `21_INDEPENDENT_RELEASE_CANDIDATE_AUDIT.md` (یا پیوست آن) در اختیار قرار گیرد — به‌ویژه جدول ۲۸ disposition با شناسه/فایل/شدت.
2. **اشاره به محل:** اگر گزارش روی شاخه/PR/کامیت خاصی است که در ۹۱ شاخهٔ بالا نیست، نام آن (یا لینک PR) اعلام شود.
3. **بازسازی لیست:** اگر گزارش مفقود است، مالک می‌تواند ۲۸ نقص را در قالب «شناسه | فایل | رفتار معیوب | شدت» بدهد؛ در آن صورت مأموریت ۲۲ از مرحله ۲ قابل اجراست.

همچنین تصمیم مالک لازم است برای:

- **SHA مبنای Candidate** (طبق بخش ۴، اجزا روی snapshotهای متفاوت‌اند؛ پیشنهاد حداقلی: `codex/guardian-ledger-integrity-20261211` @ `d338d4b` برای Guardian و `arena/10bc6d84…` @ `5d8060b` برای هستهٔ پژوهش که رانر ML-012 را دارد).
- **مجوز نصب `pytest`** برای اجرای رسمی سوئیت/coverage (در حال حاضر `NOT_RUN` است).

---

## ۹) محدودیت‌های حفظ‌شده (بازبینی‌شده در این تحویل)

| محدودیت | وضعیت |
|---|---|
| تغییر مستقیم `main` / merge | انجام نشد (`main` همچنان `c667cdb`) |
| تغییر پین‌ها، آستانه‌ها، preregistration، معیار علمی | انجام نشد (diff خالی) |
| اتصال MT5 / خواندن حساب / ارسال سفارش | انجام نشد |
| `EXECUTION_AUTHORIZATION` | `NONE` (بدون تغییر) |
| حفظ شواهد تاریخی و mirror لاگ‌ها | هیچ فایل موجودی حذف/بازنویسی نشد (فقط فایل جدید) |
| نصب وابستگی | انجام نشد |
| ادعای PASS بدون خروجی | انجام نشد (۰ ادعای اصلاح) |
| overwrite پوشهٔ تحویل | پوشه پیش از ایجاد وجود نداشت (`target exists: NO`) |

### یادداشت فنی دربارهٔ refهای موقت

برای L4، ۹۱ شاخه با `--depth=1 --filter=blob:none` زیر `refs/tmp/all/*` و چند ref موقت (`refs/tmp/pr43`، `refs/tmp/m21-integration`، …) fetch شد. این‌ها **فقط ref محلی** هستند، در `refs/heads` نیستند، شاخهٔ کاری و `main` را تغییر نداده‌اند و در patch این تحویل نیستند. برای پاک‌سازی:

```bash
git for-each-ref --format='%(refname)' refs/tmp | xargs -r -n1 git update-ref -d
```
