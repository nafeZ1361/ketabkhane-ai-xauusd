# 23_TEST_EVIDENCE — شواهد اجرای واقعی

- تاریخ: 2026-12-29
- محیط: Linux، Python **3.11.2**، `pytest` **نصب‌نشده** (نصب انجام نشد)
- قاعده: هر عدد در این سند از یک لاگ خام در `verification/` می‌آید. هیچ نتیجه‌ای تخمینی نیست.

## ۱) سوئیت Research روی هر snapshot

روش معتبر: `git worktree add --detach <dir> <sha>` و اجرای زیر داخل worktree واقعی git:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -t .
```

| snapshot | SHA | تست اجراشده | نتیجه | exit | لاگ |
|---|---|---|---|---|---|
| `main` (شاخهٔ کاری جاری) | `c667cdb` | ۱۲۰ | `FAILED (errors=2)` — نبود `data/sample_300k.tsv` | 1 | `../mission-22/verification/env_probe.log` |
| PR44 | `903ec73` | ۱۹۸ | `OK` | 0 | `WT_PR44.log` |
| **PR45** | **`5d8060b`** | **۲۵۵** | **`OK`** | **0** | `WT_PR45.log` |
| PR46 | `093f7a0` | ۱۵۵ | `OK` | 0 | `WT_PR46.log` |
| **INTEG** | `7c4e7b8` | ۲۳۳ | **`FAILED (failures=3, errors=4)`** | **1** | `WT_INTEG.log` |
| Guardian f5 — تست‌های research ریشه | `19a19fd` | ۱۲۰ | `OK` | 0 | `WT_GUARDf5.log` |

## ۲) نقص‌های تأییدشدهٔ INTEG (`7c4e7b8`)

| # | تست | خطا | شدت | تفسیر |
|---|---|---|---|---|
| I-01 | `tests.test_integrity_regressions.SchemaFailClosedTests.test_non_finite_csv_numbers_are_rejected` (value=`nan` و `inf`) | `AssertionError: SchemaError not raised` | بالا (fail-open) | schema خط PR44 روی تست خط PR46 سوار شده؛ مقدار غیرمتناهی پذیرفته می‌شود |
| I-02 | `tests/test_hash_gates.py` (۳ تست) | `TypeError: main() got an unexpected keyword argument 'root'` | متوسط | ناسازگاری API بین تست و `scripts/hash_gates.py` |
| I-03 | `tests.test_quality_tool` | `ImportError: cannot import name 'quality_passed' from 'scripts.quality'` | متوسط | تست از خط PR46، ماژول از خط PR44 |

### ۲.۱ آزمون تجربی مستقل (مستقل از تست‌های خود پروژه)

CSV با ۳۱ کندل که کندل آخر مقدار غیرمتناهی دارد؛ `xauusd_research.schema.load_candles`:

| snapshot | `nan` | `inf` |
|---|---|---|
| PR44 | ACCEPTED | ACCEPTED |
| **PR45** | **SchemaError** | **SchemaError** |
| PR46 | SchemaError | SchemaError |
| **INTEG** | **ACCEPTED** | **ACCEPTED** |
| Guardian f5 | ACCEPTED | ACCEPTED |
| درخت ادغام‌شدهٔ آزمایشی | SchemaError | SchemaError |

**نتیجه:** PR44/INTEG/Guardian (که Research را از `1dad958` دارند) fail-open هستند؛ PR45 و PR46 حفاظت را دارند. پس در ادغام، نسخهٔ Research (PR45) باید غالب بماند.

## ۳) درس روش‌شناختی: اجرای اول باطل شد (ثبت صادقانه)

اجرای اول روی درخت‌های استخراج‌شده با `git archive` در `/tmp/snaps/*` انجام شد و خطاهای pin/hash نشان داد. آن مسیرها **مخزن git نیستند**، در حالی که `tests/test_git_blob_hashes.py` و `tests/test_hash_gates.py` با `subprocess.run(["git", …], cwd=ROOT)` کار می‌کنند.

- لاگ‌های باطل: `verification/superseded_no_git_context/` (با README توضیحی).
- اجرای معتبر: `verification/WT_*.log` (داخل worktree واقعی).
- **قاعدهٔ ثبت‌شده:** نتیجهٔ تست بدون بررسی وابستگی تست به context (`.git`، `cwd`، env) معتبر نیست.

## ۴) ادغام آزمایشی

| سنجه | نتیجه | لاگ |
|---|---|---|
| تعارض‌ها | ۲ (`tests/test_a4_pipeline.py`, `PHASE6_PLAN.md`) | `TRIAL_MERGE.log` |
| فایل افزوده | ۶۲۱ | `TRIAL_MERGE.log` |
| سوئیت Research پس از ادغام | `Ran 255 tests … OK` ، exit 0 | `TRIAL_MERGE_research_suite.log` |
| `compileall` (۱۶۲ فایل) | exit 0 | `TRIAL_MERGE_compileall.log` |
| import هم‌زمان `xauusd_research` + `guardian` | موفق | `TRIAL_MERGE_ancillary.log` |
| سوئیت Guardian | اجرا نشد (pytest) | `TRIAL_MERGE_guardian_suite.log` |

## ۵) مانع سوئیت Guardian (کمّی)

| سنجه | مقدار |
|---|---|
| ماژول‌های تست Guardian (f5) | **۷۸** |
| ماژول‌هایی که `import pytest` می‌کنند | **۵۹** (۷۵٫۶٪) |
| `python3 -c "import pytest"` | `ModuleNotFoundError: No module named 'pytest'` |
| وابستگی ثالث در کد تولیدی `src/guardian/**` | **هیچ** (`numpy`/`pandas` فقط در تست‌ها) |
| `.whl` در مخزن برای نصب آفلاین | موجود نیست (`WHEELHOUSE.sha256` هست، فایل چرخ‌ها نه) |
| تلاش `unittest discover` | `ImportError: Start directory is not importable` (بدون `__init__.py`) + توقف روی `import pytest` |

لاگ: `GUARDIAN_PYTEST_BLOCKER.log`.

## ۶) بررسی‌های کیفیت روی درخت آزمایشی

| بررسی | فرمان | نتیجه |
|---|---|---|
| compile | `python3 -m compileall -q src validation ایجنت/xauusd-guardian/src ایجنت/xauusd-guardian/tests` | exit 0، ۱۶۲ فایل |
| encoding (درخت ادغام‌شده) | `PYTHONPATH=src python3 scripts/check_encoding.py` | `files with mojibake: 0`، exit 0 — `TRIAL_MERGE_ancillary.log` |
| import دوسویه | `PYTHONPATH=src:ایجنت/xauusd-guardian/src python3 -c "import xauusd_research, guardian"` | موفق — بدون تداخل نام پکیج (`TRIAL_MERGE_ancillary.log`) |

## ۷) آنچه اجرا **نشد**

| مورد | دلیل |
|---|---|
| سوئیت Guardian (۵۹ ماژول pytest) | نصب `pytest` مجاز نیست (O-4) |
| پوشش کد (coverage) | نیازمند pytest/coverage |
| Windows | محیط Linux |
| CI روی SHA نهایی | SHA یکپارچه ساخته نشد؛ شاخهٔ جدید مجاز نیست |
| دادهٔ واقعی بازار | در مخزن موجود نیست (خارج از دامنهٔ این مأموریت) |
