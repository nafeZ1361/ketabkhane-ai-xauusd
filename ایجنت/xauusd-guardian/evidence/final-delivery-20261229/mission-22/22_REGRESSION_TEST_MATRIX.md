# 22_REGRESSION_TEST_MATRIX — ماتریس تست رگرسیون مأموریت ۲۲

- تاریخ: 2026-12-29
- شاخه: `arena/6b394740-ketabkhane-ai-xauusd` @ `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`
- حکم: **`BLOCKED` / `EVIDENCE_MISSING`**
- **تست افزوده‌شده: ۰ | تست اصلاح‌شده: ۰ | تست حذف/ضعیف‌شده: ۰**

## قاعدهٔ حاکم بر این ماتریس

مأموریت ۲۸ disposition مأموریت ۲۱ را مرجع اصلاح می‌داند. آن گزارش بازیابی نشد (تفصیل در `22_REMEDIATION_REPORT.md` §۲). بنابراین:

- هیچ تست بازتولیدکننده‌ای نوشته نشد، چون رفتار معیوب مشخص نیست.
- هیچ خانه‌ای `PASS` نیست. خانه‌های خالی `NOT_RUN` یا `UNRECOVERABLE` هستند.
- هیچ تستی برای «سبز شدن» تغییر داده نشد؛ هیچ assertion حذف یا سست نشد؛ هیچ skip اضافه نشد.

## ۱) ماتریس اصلی (۲۸ ردیف)

ستون‌ها همان چهار سطح الزامی مأموریت است: **مثبت / منفی / fault-injection / regression**.

| ردیف | گروه | نقص (شناسه) | تست بازتولید رفتار معیوب (قبل از اصلاح) | اصلاح | مثبت | منفی | Fault-injection | Regression | نتیجه | شاهد |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | G1 Guardian fail-open | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 02 | G1 Guardian fail-open | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 03 | G1 canonicalization | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 04 | G1 canonicalization | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 05 | G2 ledger transaction integrity | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 06 | G2 ledger transaction integrity | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 07 | G2 ledger transaction integrity | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 08 | G2 ledger transaction integrity | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 09 | G2 kill-switch | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 10 | G2 kill-switch | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 11 | G3 ML-012 leakage | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 12 | G3 ML-012 leakage | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 13 | G3 purging | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 14 | G3 purging | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 15 | G3 مرزبندی زمانی | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 16 | G3 مرزبندی زمانی | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 17 | G4 input/output aliasing | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 18 | G4 input/output aliasing | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 19 | G4 جلوگیری از overwrite | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 20 | G4 جلوگیری از overwrite | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 21 | G5 `gap_factor` | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 22 | G5 `gap_factor` | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 23 | G5 verdict threshold validation | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 24 | G5 verdict threshold validation | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 25 | G6 A3 provenance | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 26 | G6 A3 provenance | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 27 | G6 سایر | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |
| 28 | G6 سایر | UNRECOVERABLE | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | BLOCKED | — |

توزیع نمایشی ردیف‌ها بین گروه‌ها (G1=۴، G2=۶، G3=۶، G4=۴، G5=۴، G6=۴؛ جمعاً ۲۸) هیچ ادعای محتوایی دربارهٔ تعداد واقعی نقص در هر گروه ندارد.

## ۲) تنها اجرای واقعی این تحویل — ENV_PROBE (اطلاعاتی)

| مورد | مقدار |
|---|---|
| هدف | کاوش توان اجرای سوئیت در محیط (نه اعتبارسنجی Candidate) |
| فرمان | `PYTHONPATH=src python3 -m unittest discover -s tests -t .` |
| محیط | Linux / Python 3.11.2 / `pytest` نصب‌نشده |
| خروجی | `Ran 120 tests in 5.8s` → `FAILED (errors=2)`، `exit_code=1` |
| علت خطاها | `SchemaError: input file not found: data/sample_300k.tsv` (۲ تست A4) — شرط موجود در `main`، همان F-01 که در شاخه‌های PR #44/#46 اصلاح شده است |
| تفسیر مجاز | فقط «این محیط می‌تواند سوئیت را اجرا کند و فیکسچر A4 در `main` غایب است» |
| تفسیر غیرمجاز | هیچ استنباطی دربارهٔ Candidate، صحت Guardian، یا وضعیت مأموریت ۲۱ |
| شاهد | `verification/env_probe.log` (خروجی خام، ۲۳۹۳ بایت) |

## ۳) موارد `NOT_RUN` (صادقانه و بدون ادعا)

| بررسی | چرا NOT_RUN |
|---|---|
| تست متمرکز G1..G6 | نقص‌ها شناسایی نشده‌اند |
| کل سوئیت با pytest (اجرای رسمی پروژه) | `pytest` نصب نیست؛ نصب وابستگی بدون مجوز ممنوع |
| coverage (`scripts/quality.py`) | نیازمند pytest |
| `compileall` | هیچ فایل پایتونی تغییر نکرده است |
| سازگاری Windows | محیط Linux است و تغییری برای آزمودن وجود ندارد |
| CI روی SHA نهایی | Candidate‌ای برای گیت وجود ندارد؛ اجرای CI دربارهٔ ادعای بی‌محتوا، شاهد بی‌معنا تولید می‌کند |

## ۳.۵) بررسی‌های کیفیت/بهداشت مخزن که واقعاً اجرا شد

| بررسی | فرمان | خروجی واقعی | تفسیر |
|---|---|---|---|
| encoding | `PYTHONPATH=src python3 scripts/check_encoding.py` | `files with mojibake: 0` / `exit=0` | فایل‌های فارسی این بسته سالم و UTF-8 هستند؛ شامل همین اسناد |
| repository hygiene | `PYTHONPATH=src python3 scripts/check_repo_hygiene.py` | `tracked files: 146 violations: 0` / `exit=0` | این اجرا **پیش از** ردیابی شدن بستهٔ شاهد انجام شد (۱۴۶ فایل ردیابی‌شدهٔ `main`)؛ اجرای مجدد پس از کامیت در `22_EVIDENCE_COMMIT.txt` ثبت شده است |
| اعمال‌پذیری patch | `git apply --stat 22_RELEASE_CANDIDATE.patch` | `error: No valid patches in input (allow with "--allow-empty")` / `exit=128` | تأیید عینی اینکه بستهٔ patch هیچ تغییری حمل نمی‌کند (به‌عمد) |
| دست‌نخوردگی کد | `git diff --stat c667cdb..HEAD -- src tests validation config docs` | بدون خروجی | هیچ کد/پیکربندی/سندی از snapshot موجود تغییر نکرده است |

> این چهار مورد «اعتبارسنجی Candidate» نیستند؛ فقط سلامت خود بستهٔ شاهد و اثبات خالی‌بودن patch را نشان می‌دهند.



| ادعا | شاهد |
|---|---|
| هیچ فایل تستی تغییر نکرد | `git diff c667cdb..HEAD --stat` خالی است (به‌جز افزودن همین بستهٔ شاهد) |
| هیچ assertion حذف/سست نشد | diff خالی |
| هیچ skip جدید اضافه نشد | diff خالی |
| هیچ آستانه/پین/preregistration تغییر نکرد | diff خالی |
