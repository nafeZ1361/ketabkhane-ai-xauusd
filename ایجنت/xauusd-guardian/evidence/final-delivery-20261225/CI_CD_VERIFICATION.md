## وضعیت جاری CI پس از hardening (2026-12-25)

مرجع جاری روی SHA کد `4a4bb2f27779c4797ae23b8eac0590ed5c2bdf3b`:
- Linux / Python 3.11.18: run `51839189057` **PASS**؛ pytest 249 passed، 1 skipped.
- Windows / Python 3.11.9: job `160265745407` **PASS**؛ pytest 248 passed، 2 skipped.
- Quality gate: 250 tests، 0 failures، 0 errors؛ coverage 87.99% (حداقل 80%).
- UI server coverage: 127/260 (48.85%)؛ ERR-0016 هنوز OPEN است.
- GitHub Actions `drift-check`: run `51839189046`، **PASS**؛ docs claim=250 با pytest collected=250 برابر است.
- Manifest شواهد: 16/16 SHA-256 مستقل منطبق است.
- Encoding، repo hygiene، legacy transfer، batch/stream parity، error ledger و hash pins همگی PASS.
- Quality gate در Linux و Windows: 250 tests، صفر failure/error، coverage 87.99%؛ در Windows دو تست platform-specific skipped است.
- Windows hosted runner تأیید شد؛ اجرای محلی Windows 10 Pro 19045 با `C:\Python311\python.exe` همچنان NOT_RUN است.
- Hash pin gate PASS به معنی رفع mismatchهای شناخته‌شده یا تأیید مالکانهٔ pinها نیست؛ هشدار ERR-0011 و تصمیم‌های O1/O2 همچنان بازند.

# CI_CD_VERIFICATION — Master Execution Mission

## گردش‌کارهای این درخت
| فایل | نقش | مجوز | رفتار |
|---|---|---|---|
| `.github/workflows/ci.yml` | تست کامل + quality + کنترل‌ها + شواهد JSON | `contents: read` | فقط-خواندنی؛ هرگز commit/push/merge نمی‌کند |
| `.github/workflows/gov-drift.yml` | سنتینل drift اسناد/pinها/لجر خطا | `contents: read` | فقط-خواندنی؛ روزانه + روی تغییر مسیرهای مرتبط |

## اصلاحات این مأموریت (MF-14, MF-15)
1. **هم‌ترازی نسخهٔ پایتون با قرارداد رسمی:** ‏`pyproject.requires-python` از `>=3.10` به `>=3.11,<3.12`؛ ماتریس CI از `['3.10','3.12']` به `['3.11']` (لگ قراردادی). اجراهای تاریخی 3.10/3.12 در تاریخچهٔ GitHub می‌مانند ولی مدرک قرارداد نیستند. موفقیت روی نسخه‌های دیگر هرگز جایگزین تأیید محیط هدف (`C:\Python311`) نمی‌شود.
2. **path filterهای gov-drift:** افزودن `src/**`, `tests/**`, `pyproject.toml`, `.github/workflows/ci.yml`, و خود `gov-drift.yml` به هر دو رویداد push/PR — تغییر صرفِ کد/تست حالا drift ادعای تعداد تست را trigger می‌کند.

## اعتبارسنجی محلی (پیش از پوش)
- YAML هر دو گردش‌کار با `yaml.safe_load` بارگذاری شد (OK)؛ TOML با `tomllib` خوانده شد (`>=3.11,<3.12`).
- منطق drift (همان کد گردش‌کار) محلی اجرا شد: ۱۴ شناسهٔ OPEN_ISSUES، ادعاهای تست شامل ۲۳۴، اشاره‌گر vault سالم → **PASS**.
- نصب تمیز روی Python 3.11.2 با `requires-python` جدید موفق (`pip install .`).

## وضعیت CI روی گیتهاب
- روی HEAD اسناد `9aac61b24d9cdcc3e9147346100105b814d51dab`: ‏`test (3.11)` run **51831207295 PASS** (34s)، ‏`drift-check` run **51831207283 PASS** (8s) — ‏drift-check به‌علت مسیرهای جدید MF-15 روی همین تغییر کد اجرا شد و سبز بود.
- کامیت نهایی (فقط `FINAL_DELIVERY_REPORT.md` + همین به‌روزرسانی + مانیفست) تغییر کدی ندارد؛ انتظار می‌رود CI همان نتایج را تکرار کند و در کامنت PR #45 تأیید می‌شود.

## بررسی موارد شناخته‌شدهٔ قبلی (§10.2 مأموریت)
| مورد | وضعیت در این درخت |
|---|---|
| نبود `data/sample_300k.tsv` | تأیید شد، غایب در همهٔ شاخه‌ها؛ اسناد به فیكسچر اصلاح شدند (MF-16) |
| خطاهای پایپ‌لاین A4 / drift parser / PR #43 | A4 درخت این شاخه رفتار fail-closed دارد (تست‌هایش سبزند)؛ خطاهای PR #43 متعلق به شاخهٔ خودش‌اند و در این درخت ادغام نشده‌اند — remediation آن‌ها وظیفهٔ آن شاخه است |
| وابستگی pandas/sklearn | در این درخت وجود ندارند (stdlib-only) و رانر ML-012 نیز stdlib-only ساخته شد |
| Market Digest / duplicate batch keys / zero-R / signal invalidation / lexicographic approval ordering | این مفاهیم در سورس این درخت وجود ندارند (grep) → NOT_APPLICABLE به این درخت؛ به سطح بازبینی PR43 تعلق دارند |
| NaN در کانفیگ | MF-03/MF-13 اصلاح شد |
| max-lot خارج از گرید | MF-03 (`max_lot` + گرید `lot_step` سخت‌گیر) |
| ورودی خالی bars | MF-08 |
| اعتبار تاریخ تقویمی | سالم بود (پروب) |
