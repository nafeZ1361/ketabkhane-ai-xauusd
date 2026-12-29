# 23R — راستی‌آزمایی مستقل شاخهٔ ساخت و انتقال ML-012

- تاریخ: 2026-12-29
- روش: fetch مستقیم از GitHub + اجرای واقعی در worktreeهای موقت git (بدون ساخت شاخه/PR، بدون push)
- محیط: Linux، **Python 3.11.2** (قرارداد پروژه)، `pytest` نصب‌نشده
- `EXECUTION_AUTHORIZATION = NONE`

## ۱) ادعاها در برابر اندازه‌گیری

| # | ادعا | اندازه‌گیری مستقل | حکم |
|---|---|---|---|
| 1 | شاخهٔ `integration/mission23-build-20261229`، آخرین کامیت `da0f6d2c1f9080cced5d06c2ad499901eb49710a` | `git ls-remote` + fetch: HEAD دقیقاً `da0f6d2c…`، والد آن `7c4e7b8…` | ✅ تأیید |
| 2 | مبنا `7c4e7b8c…` | والد مستقیم `da0f6d2` است | ✅ تأیید |
| 3 | دو فایل منتقل شده: `runner.py` + `test_ml012_runner.py` | `git diff --name-status 7c4e7b8 da0f6d2c` = دقیقاً همین دو فایل، هر دو `A` | ✅ تأیید |
| 4 | Fixture از قبل موجود و SHA یکسان | `tests/fixtures/synthetic_500.csv` در `5d8060b`, `7c4e7b8`, `da0f6d2c` همه = `962b2726b23be111…` | ✅ تأیید |
| 5 | تست ML-012: ۲۷/۲۷ سبز | `PYTHONPATH=src python3 -m unittest tests.test_ml012_runner` → `Ran 27 tests … OK`، exit 0 (**روی Python 3.11.2**) | ✅ تأیید و **بسط** (اجرای شما روی 3.13.5 بود؛ قرارداد پروژه 3.11 است) |
| 6 | شاخهٔ نقشه `integration/mission23-canonical-source-map-20261229` @ `c59b11fb…` | SHA موجود و منطبق | ✅ تأیید |
| 7 | «`integration/pr44-pr46-delivery-20261227` مبنای مناسب است» | همان درخت ۷ تست قرمز دارد و در ۳ ورودی غیرمتناهی **fail-open** است (§۲) | ❌ **رد می‌شود** |

شواهد: `verification/review-20261229/BUILD_ml012_suite.log`، `BUILD_full_suite.log`، `STRICTNESS_PROBE.log`.

## ۲) وضعیت واقعی کل سوئیت روی شاخهٔ ساخت

```
HEAD da0f6d2c (base 7c4e7b8) | Python 3.11.2 | exit_code=1
Ran 260 tests → FAILED (failures=3, errors=4)
```

۲۶۰ تست = ۲۳۳ تست خط INTEG + ۲۷ تست ML-012. یعنی انتقال ML-012 **چیزی را سبز نکرد و چیزی را هم خراب نکرد**؛ ۷ نقص پایه دست‌نخورده باقی مانده‌اند:

| # | تست | نوع | منشأ |
|---|---|---|---|
| 1–3 | `test_non_finite_csv_numbers_are_rejected` برای `nan`, `inf`, `-inf` | FAIL | schema خط PR44/INTEG |
| 4–6 | `test_hash_gates` (۳ تست) | ERROR: `TypeError: main() got an unexpected keyword argument 'root'` | ناسازگاری API |
| 7 | `tests.test_quality_tool` | ERROR: `ImportError: cannot import name 'quality_passed'` | ناسازگاری API |

## ۳) ریسک علمی مهم‌تر از تست‌های قرمز: قراردادهای ورودی

تست‌های ۲۷گانهٔ ML-012 سبزند، اما همان‌ها **این ورودی‌ها را پوشش نمی‌دهند**. سنجش مستقیم روی هر دو درخت:

| ورودی | شاخهٔ ساخت (`da0f6d2`) | PR45 (`5d8060b`) |
|---|---|---|
| قیمت `nan` / `inf` / `-inf` در CSV | **ACCEPTED (fail-open)** | `SchemaError` (fail-closed) |
| `get_triple_barriers(pt_points=NaN, sl_points=NaN)` | **ACCEPTED** → ۳ لیبل جعلی با `barrier_hit=time_expiry` | `ValueError: pt_points must be a finite number, got nan` |
| `get_triple_barriers(events_indices=[-1])` | **ACCEPTED** → رویداد جعلی در `entry_index=0` با لیبل `stop_loss` | `ValueError: event index must be a non-negative integer, got -1` |
| `frac_diff_ffd(d=NaN)` | `ValueError` (سخت‌گیر) | `ValueError` (سخت‌گیر) |

**تفسیر:** رانر ML-012 برچسب‌گذاری triple-barrier را مصرف می‌کند. روی مبنای انتخاب‌شده، موانع `NaN` و ایندکس منفی **بی‌صدا** لیبل تولید می‌کنند. یعنی یک آزمایش ML-012 می‌تواند روی دادهٔ فاسد «موفق» شود و لیبل‌های بی‌معنا بسازد — دقیقاً همان کلاس نقصی که مأموریت ۲۲ نگران آن بود. این با «سبز بودن ۲۷ تست» پوشانده نمی‌شود.

## ۴) انتقال ML-012 عملاً «کارِ اضافه» است

هر دو فایل منتقل‌شده **بایت‌یکسان** با نسخهٔ PR45 هستند:

```
src/xauusd_research/ml_engine/runner.py   IDENTICAL  f745956515e39753777cb4a1be1556947644385f273f3204b405513e2a0a7329
tests/test_ml012_runner.py                IDENTICAL  9df31c5cba343afe7f4371a3179cfe298639fdce3ea25df6da2ac04db0d05df3
```

یعنی روی مبنای PR45 (`5d8060b`) این کامیت **هیچ محتوایی ندارد** — فایل‌ها از قبل همان‌جا هستند و در ۲۵۵ تست سبز نیز شمرده می‌شوند.

## ۵) اختلاف مبنای انتخاب‌شده با مبنای پیشنهادی

`git diff --stat 7c4e7b8 5d8060b -- src/xauusd_research` → **17 فایل، ۹۴۶ افزوده / ۲۰۹ حذف‌شده**، شامل:

```
schema.py, meta_labeling.py, fracdiff.py, costs.py, backtest.py, cli.py, jsonutil.py,
regime.py, strategies.py, stream.py, validation.py, indicators/tv_indicators.py,
ui/server.py, ml_engine/{__init__,feedback_loop,regime_tree,runner}.py
```

تفاوت‌های اثرگذار بر ML-012: `schema.py` (fail-open → fail-closed)، `meta_labeling.py` (بدون اعتبارسنجی موانع → با اعتبارسنجی)، `fracdiff.py` (پیام/اعتبارسنجی متفاوت)، `ml_engine/regime_tree.py`، `feedback_loop.py`.

## ۶) آنچه هنوز اجرا نشده

| مورد | وضعیت |
|---|---|
| انتقال کد Guardian به شاخهٔ یکپارچه | `NOT_RUN` (کار بعدی اعلام‌شده) |
| سوئیت Guardian روی یک SHA | `NOT_RUN` — ۵۹/۷۸ ماژول نیازمند `pytest` (نصب مجاز نیست) |
| Python 3.11 برای ML-012 | ✅ **اکنون اجرا شد** (این سند) |
| Windows | `NOT_RUN` |
| CI روی SHA یکپارچه | `NOT_RUN` |
| اتصال timezone ورودی ML-012 به شواهد معتبر | `NOT_RUN` (مانع باز، مطابق گزارش شما) |

## ۷) جمع‌بندی

انتقال ML-012 **از نظر مکانیکی درست** انجام شده (فایل‌ها بایت‌یکسان، تست‌ها روی 3.11 سبز، fixture معتبر) و ادعاهای آن تأیید می‌شوند. اما دو مسئله باقی است:

1. مبنای `7c4e7b8` **شکسته** است: ۷ تست قرمز و سه ورودی بحرانی fail-open.
2. روی مبنای پیشنهادی (PR45)، همان انتقال **لازم نیست** چون فایل‌ها از قبل با همان بایت‌ها و در سوئیت سبز وجود دارند.

تصمیم پیشنهادی و دستورهای دقیق در `23R_BASE_DECISION.md`.
