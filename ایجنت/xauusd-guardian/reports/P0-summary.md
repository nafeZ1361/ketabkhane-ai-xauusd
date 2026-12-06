# P0 — خلاصهٔ نهایی — ۲۰۲۶-۱۲-۰۶

## وضعیت
PASS — P0 کامل؛ P0-1 READY_FOR_MERGE؛ P1-1 BLOCKED (دیتاست).

## یک‌خطی
P0-5، P0-2، P0-4 و P0-3 بسته شدند؛ قطار ادغام P0-1 به‌دلیل نبود Inspector روی headهای فعلی مسدود است.

## شواهد
- PR: https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/36 (Draft)
- Branch: `work/P0-5-agents-skill-20261206`
- gh: `2.106.1`، حساب `nafeZ1361`، scopeهای `repo`, `workflow`, `read:org`
- اجرای محلی: ۲۰/۲۰ تست ابزار شواهد؛ `verify_evidence --baseline --fail-on-legacy` → exit 0
- CI: همهٔ ۶ check روی `f62d87d` سبز — `test` (×۲)، `test (3.10)`، `test (3.12)`، `readiness-fixtures`، `validate-charter-docs`.

## جدول P0

| گام | موضوع | وضعیت | دلیل/شاهد |
|---|---|---|---|
| P0-5 | AGENTS + SKILL | **PASS** | ۱۰۴/۹۹ خط؛ حکم مالک روی `be27d74` (A6) |
| P0-2 | بستن C1–C10 | **PASS** | C1/C9 در body؛ C2–C4 با A4 |
| P0-1 | قطار ادغام | **READY_FOR_MERGE** | ۹ PR سبز/mergeable؛ ادغام به Final Audit موکول شد |
| P0-4 | گیت شواهد CI | **PASS** | baseline ۱۹ رکورد؛ step در CI سبز روی `f62d87d` |
| P0-3 | بازرسی مستقل | **PASS (مالک)** | فقط مستندات P0-5؛ استقلال ثابت نشده |
| P1-1 | بک‌تست مرجع | **BLOCKED** | فقط ۸۰k کندل M1 (۲٫۵ ماه) از MT5؛ commission UNKNOWN |

## چه چیزی انجام شد
- gh نصب و با device flow احراز هویت شد؛ شاخه push و PR #36 ساخته شد.
- P0-2: جدول C1–C10 نهایی؛ C1 (#25) و C9 (#31/#32) در GitHub اعمال شدند؛ C2–C4 با تصمیم A4 بسته شدند.
- P0-1: آمادگی ۹ PR بررسی شد؛ همه mergeable/CLEAN اما هیچ‌کدام شرط Inspector را ندارند؛ هیچ merge انجام نشد.
- P0-4: `verify_evidence.py` با `--baseline`، baseline هش‌شده، ۴ تست جدید و step CI اضافه شد.
- Block 0: اسکریپت و adapter استخراج MT5 ساخته شد؛ ۸۰٬۰۰۰ کندل M1 (۲۰۲۶-۰۹-۱۵ → ۲۰۲۶-۱۲-۰۴)، SHA `cb953b65…`؛ CSV محلی و gitignored، `data/DATA_SOURCE.md` کامیت شد.
- P0-3: حکم مالک با دامنه و محدودیت ثبت شد.
- AGENTS و PROJECT_STATE با وضعیت P0 به‌روز شدند.

## چه چیزی NOT VERIFIED
- اجرای CI گیت‌هاب روی head نهایی (`f62d87d`) سبز است؛ ولی تست «رکورد legacy جعلی → CI قرمز» در GitHub اجرا نشده.
- Inspector مستقل روی head نهایی وجود ندارد؛ حکم A6 فقط مستندات `be27d74` را پوشش می‌دهد.
- mismatch `phase3-bom-correction` با baseline فقط grandfather شده و حل نشده است.

## چرا P1 متوقف شد
Block 0 انجام شد و ۸۰٬۰۰۰ کندل M1 از MT5 استخراج و هش شد؛ اما تاریخچهٔ موجود ≈۲٫۵ ماه است، نه ۲۴ ماه، و commission هم UNKNOWN است → P1-1 BLOCKED. بلوک‌های ۳ تا ۸ به همین داده/هزینه یا به P1-1 وابسته‌اند و شروع نشدند.

## قدم بعدی
1. مالک مسیر و SHA دیتاست ۳٫۲M و DB UTC را بدهد.
2. پس از آن P1-1 اجرا و سپس بلوک‌های ۳–۸.
3. Final Audit روی ۹ head قطار ادغام و سپس اجرای merge.
