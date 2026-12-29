# 23_INTEGRATION_PLAN — برنامهٔ ساخت مبنای یکپارچه

## خلاصهٔ تصمیم

| مورد | مقدار |
|---|---|
| مبنای Research پیشنهادی | `5d8060b974eb0d74e31f9fe7c3a9dc8fe59bd3df` (PR45) |
| مبنای Guardian پیشنهادی | `19a19fd3615b3be49de20bfcbc09e05b2787ecb` (f5-clear-state) |
| ترتیب ادغام | Guardian **داخل** Research (Research به‌عنوان `ours`) |
| تعارض پیش‌بینی‌شده / مشاهده‌شده | **۲ / ۲** (تطابق کامل) |
| فایل افزوده‌شده با ادغام | ۶۲۱ |
| تست Research پس از ادغام آزمایشی | **۲۵۵ / ۲۵۵ سبز** |
| SHA یکپارچهٔ نهایی | **ساخته نشد** (ساخت شاخه در این نشست مجاز نیست — §۶) |
| آمادگی یکپارچه‌سازی | **`INTEGRATION_READY = NO`** — چهار مانع باز (§۷) |

> این سند «امکان‌سنجی اثبات‌شده» است، نه ادغام انجام‌شده. هیچ شاخه، PR یا merge روی مخزن واقعی ساخته نشد.

---

## ۱) دلیل انتخاب مبناها

### Research = `5d8060b` (PR45)
- تنها خطی که **رانر ML-012 + تست آن** را دارد (`src/xauusd_research/ml_engine/runner.py`).
- بیشترین تست سبز: **۲۵۵/۲۵۵** در worktree واقعی.
- **schema fail-closed**: `nan`/`inf` → `SchemaError` (آزمون تجربی، `23_SOURCE_MAP.md` §۵.۲).
- `requires-python = ">=3.11,<3.12"` مطابق قرارداد رسمی و Python نصب‌شده در این محیط (3.11.2).
- PR44 و PR46 سبز اما کم‌دامنه‌ترند؛ INTEG **شکسته** است.

### Guardian = `19a19fd` (f5-clear-state)
- سر تازه‌تر و بزرگ‌تر خط Guardian (۵۷ ماژول src / ۷۷ ماژول تست).
- شامل کل زنجیره: `indicator-port` → `f01-f06` → `f5`.
- `phase5-final-closure` جدّ آن است؛ `trusted-attestation` خواهر آن (تصمیم O-1).

---

## ۲) اثبات امکان‌سنجی: ادغام آزمایشی واقعی

اجرا در worktree جدا با HEAD معلق (detached): **هیچ شاخه‌ای ساخته نشد، هیچ refی تغییر نکرد، هیچ pushی انجام نشد.** لاگ خام: `verification/TRIAL_MERGE.log`.

```bash
git worktree add --detach /tmp/trial-m23 5d8060b
cd /tmp/trial-m23
git merge --no-commit --no-ff 19a19fd
# CONFLICT (content):  tests/test_a4_pipeline.py
# CONFLICT (add/add):  ایجنت/xauusd-guardian/PHASE6_PLAN.md
git checkout --ours tests/test_a4_pipeline.py "ایجنت/xauusd-guardian/PHASE6_PLAN.md"
git add -A && git commit -m "TRIAL MERGE (throwaway)"
```

### نتیجهٔ اندازه‌گیری‌شده

| سنجه | مقدار |
|---|---|
| merge-base | `1dad958` |
| جلو/عقب (`5d8060b...19a19fd`) | `1` / `1090` |
| تعارض‌ها | **۲** |
| فایل‌های افزوده | ۶۲۱ |
| کل فایل درخت ادغام‌شده | ۸۲۰ |
| کامیت merge (throwaway، بی‌شاخه) | `fd95ea4` و در اجرای دوم `bc0fbd4` — SHA به‌دلیل timestamp تکرارپذیر نیست؛ بایت‌های درخت یکسان است |
| سوئیت Research روی درخت ادغام‌شده | `Ran 255 tests … OK` ، exit 0 |
| `compileall` روی ۱۶۲ فایل | exit 0 |
| هر دو پکیج قابل import هم‌زمان | ✅ `xauusd_research` + `guardian` |
| رفتار `nan`/`inf` پس از ادغام | `SchemaError` (حفظ‌شده) |
| سوئیت Guardian روی درخت ادغام‌شده | ❌ اجرا نشد (`pytest` نصب نیست) |

لاگ‌ها: `verification/TRIAL_MERGE.log`، `TRIAL_MERGE_research_suite.log`، `TRIAL_MERGE_compileall.log`، `TRIAL_MERGE_guardian_suite.log`، `GUARDIAN_PYTEST_BLOCKER.log`.

---

## ۳) نقشهٔ فایل‌به‌فایل (۸۲۰ مسیر)

فایل کامل: **`23_MERGE_MAP.csv`** — ستون‌ها: `path, area, class, base_blob, research_blob, guardian_blob`، همه نسبت به `merge-base = 1dad958` محاسبه شده‌اند.

| کلاس | تعداد | معنا و اقدام |
|---|---|---|
| `GUARDIAN_ONLY_PATH` | ۶۲۱ | فقط در Guardian؛ با ادغام افزوده می‌شود (خودکار، بی‌تعارض) |
| `UNCHANGED` | ۱۰۴ | در هیچ طرف تغییر نکرده |
| `RESEARCH_ONLY_PATH` | ۵۳ | فقط در Research (شامل رانر ML-012، ابزارهای pin/provenance، `.claude/*`) |
| `TAKE_RESEARCH` | ۴۰ | Guardian دست‌نخورده، Research تغییر داده → نسخهٔ Research می‌ماند |
| `CONFLICT_BOTH_CHANGED` | **۲** | هر دو طرف تغییر داده‌اند → §۴ |
| `BOTH_CHANGED_IDENTICAL_RESULT` | ۰ | — |

> تطابق پیش‌بینی سه‌طرفه (۲) با تعارض واقعی merge (۲) یک کنترل صحت است: نقشه قابل اتکاست.

---

## ۴) دو تعارض و راه‌حل

### ۴.۱ `tests/test_a4_pipeline.py` — تعارض محتوایی
هر دو طرف وابستگی به دادهٔ واقعی (`data/sample_300k.tsv`) را حذف کرده‌اند، با دو راه‌حل:

| طرف | راه‌حل | مالک |
|---|---|---|
| Research (`ours`) | فیکسچر کامیتی `tests/fixtures/synthetic_500.csv` | PR44/PR45/PR46 |
| Guardian (`theirs`) | ساخت TSV سنتتیک ۱۲۰۰ ردیفی در `tempfile` | خط Guardian |

هر دو معتبرند و به یک هدف می‌رسند. **پیشنهاد: `--ours` (نسخهٔ Research)** چون:
1. توسط ۲۵۵ تست سبز پوشش دارد و ریشهٔ آن در PR44/MF-01 ثبت شده است؛
2. تست‌های Research دیگر به همان فیکسچر متکی‌اند (`tests/fixtures/synthetic_500.csv`)، پس یکنواختی حفظ می‌شود.
3. نسخهٔ Guardian در محیط Guardian با pytest تست می‌شود و از دست نمی‌رود (در شاخهٔ f5 باقی است).

ریسک باقی‌مانده: نسخهٔ Guardian ممکن است در آینده با `phase12_support` سازگاری بیشتری داشته باشد؛ در Mission 24 باید هر دو روی درخت ادغام‌شده اجرا و مقایسه شوند (یکی از دو تست باید حذف/ادغام شود — تصمیم مستند).

### ۴.۲ `ایجنت/xauusd-guardian/PHASE6_PLAN.md` — تعارض add/add
هر دو طرف فایل را مستقل افزوده‌اند (از `1dad958` که فایل نداشت):

| طرف | محتوا | ادعا |
|---|---|---|
| `main`/Research (`ours`) | «PHASE 6 — BACKTEST … PRE-REGISTERED / WAITING FOR PHASE 5 ACCEPTANCE (2026-11-22)» | پیش‌ثبت، منتظر پذیرش |
| Guardian (`theirs`) | «PHASE 6 — Deterministic Historical Backtest … **ACCEPTED — B1–B11 PASS (D-047, 2026-11-29)**» | پذیرفته‌شده |

**این یک تصمیم حاکمیتی است، نه فنی** (تغییر وضعیت پذیرش Phase 6 و ارجاع به D-047). بنابراین:

- در ادغام آزمایشی `--ours` گرفته شد تا **هیچ ادعای پذیرشی وارد نشود**؛
- تصمیم نهایی → **O-3 (مالک)**. تا آن زمان، نسخهٔ Research (پیش‌ثبت) باید غالب بماند.

---

## ۵) کارهای الزامی پس از ادغام (قبل از اعلام مبنا)

| # | کار | چرا | معیار پذیرش |
|---|---|---|---|
| W1 | آشتی ۱۰ ماژول Guardian بین `d338d4b` و `19a19fd` | اصلاحات `R43-03..R43-11` در f5 کامل نیست (`23_SOURCE_MAP.md` §۴.۲) | جدول ماژول‌به‌ماژول: هر R43-fix یا در f5 موجود است یا به‌صورت patch منتقل و تست شده |
| W2 | تصمیم و اجرای تست Guardian | ۵۹ از ۷۸ ماژول تست `pytest` لازم دارند؛ نصب مجاز نیست | مجوز نصب (O-4) یا اجرای زیرمجموعهٔ stdlib و ثبت صریح بقیه `NOT_RUN` |
| W3 | گردآوری ۶ ماژول تست INTEG-only | `test_ledger_integrity`, `test_leakage_and_research_regressions`, `test_ui_security`, `test_integrity_regressions`, `test_hash_gates`, `test_quality_tool` | هر ماژول روی درخت ادغام‌شده اجرا شود؛ آن‌هایی که به API ناسازگار وابسته‌اند ابتدا سازگار شوند |
| W4 | یکدست‌سازی `tests/test_a4_pipeline.py` | §۴.۱ | یک نسخه، با تست سبز و مستندسازی دلیل |
| W5 | تأیید `git apply` روی patch شواهد مأموریت ۲۲ | جلوگیری از دوباره‌کاری | — |

## ۶) گام‌های اجرایی برای ساخت شاخهٔ Integration (نیازمند اجرای مالک/نشست مجاز)

این نشست اجازهٔ ساخت شاخه یا push به غیر از شاخهٔ خود را ندارد. دستورهای دقیق:

```bash
# 1) شاخهٔ یکپارچه از Research
git switch -c integration/canonical-<date> 5d8060b

# 2) ادغام Guardian (بدون fast-forward)
git merge --no-ff 19a19fd
#    سپس دو تعارض §۴ به‌صورت مستند حل شود (پیش‌فرض: --ours برای هر دو)

# 3) اجرای شواهد
PYTHONPATH=src python3 -m unittest discover -s tests -t .
python3 -m compileall -q src validation ایجنت/xauusd-guardian/src
PYTHONPATH=src python3 scripts/check_encoding.py
PYTHONPATH=src python3 scripts/check_repo_hygiene.py

# 4) پس از عبور W1..W4، ثبت SHA یکپارچه و اجرای CI
```

**هشدار:** شاخهٔ `integration/mission23-canonical-source-map-20261229` نباید به‌عنوان مبنا استفاده شود؛ SHA آن (`7c4e7b8`) همان INTEG شکسته است.

## ۷) موانع واقعی و تصمیم‌های مالک

| ID | مانع | شدت | نیاز |
|---|---|---|---|
| O-1 | دو پیاده‌سازی متفاوت `kill_switch.py` روی دو سر خواهر (`19a19fd` vs `71b032d`) | بالا (امنیتی) | مالک انتخاب کند کدام سر مبنای Guardian است (پیشنهاد: `19a19fd`) |
| O-2 | ۱۰ ماژول Guardian با اصلاحات R43 ناسازگار/ناهم‌پوشان | بالا | مجوز آشتی + بازبینی؛ بدون آن، احتمال از دست رفتن اصلاحات |
| O-3 | دو نسخهٔ متناقض `PHASE6_PLAN.md` (پیش‌ثبت vs «ACCEPTED/D-047») | بالا (حاکمیتی) | تصمیم مالک؛ تا آن زمان نسخهٔ پیش‌ثبت غالب |
| O-4 | `pytest` نصب نیست؛ ۵۹/۷۸ ماژول تست Guardian وابسته به آن | بالا | مجوز نصب وابستگی (یا پذیرش اجرای جزئی با ثبت `NOT_RUN`) |
| O-5 | INTEG شکسته (`7c4e7b8`) و alias به نام `mission23-…` | متوسط | حذف/علامت‌گذاری شاخه به‌عنوان نامعتبر؛ عدم استفاده به‌عنوان مبنا |

موانع محیطی (خارج از کنترل): سازگاری Windows و اجرای CI روی SHA نهایی → `NOT_RUN`.

## ۸) معیار پذیرش Mission 24 (اصلاح نقص‌های واقعی)

۱. درخت ادغام‌شده با SHA یکتا و مستند وجود داشته باشد.
۲. سوئیت Research کامل سبز باشد (حداقل ۲۵۵ تست).
۳. برای Guardian، دامنهٔ اجراشده و دامنهٔ `NOT_RUN` صریح ثبت شود.
۴. W1 (آشتی R43) با جدول شاهد بسته شده باشد.
۵. O-1..O-5 تصمیم‌گیری و ثبت شده باشند.
۶. `EXECUTION_AUTHORIZATION = NONE` حفظ شود؛ هیچ اتصال بروکر/MT5.
