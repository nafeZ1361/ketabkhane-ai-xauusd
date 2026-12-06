# P0 — خلاصهٔ نهایی — ۲۰۲۶-۱۲-۰۶

## وضعیت
PASS با یک مورد BLOCKED — چهار گام P0 کامل، P0-1 مسدود؛ P1 شروع نشد.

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
| P0-1 | قطار ادغام | **BLOCKED** | هیچ headای Inspector PASS ندارد؛ baseها زنجیره‌ای‌اند |
| P0-4 | گیت شواهد CI | **PASS** | baseline ۱۹ رکورد؛ step در CI سبز روی `f62d87d` |
| P0-3 | بازرسی مستقل | **PASS (مالک)** | فقط مستندات P0-5؛ استقلال ثابت نشده |

## چه چیزی انجام شد
- gh نصب و با device flow احراز هویت شد؛ شاخه push و PR #36 ساخته شد.
- P0-2: جدول C1–C10 نهایی؛ C1 (#25) و C9 (#31/#32) در GitHub اعمال شدند؛ C2–C4 با تصمیم A4 بسته شدند.
- P0-1: آمادگی ۹ PR بررسی شد؛ همه mergeable/CLEAN اما هیچ‌کدام شرط Inspector را ندارند؛ هیچ merge انجام نشد.
- P0-4: `verify_evidence.py` با `--baseline`، baseline هش‌شده، ۴ تست جدید و step CI اضافه شد.
- P0-3: حکم مالک با دامنه و محدودیت ثبت شد.
- AGENTS و PROJECT_STATE با وضعیت P0 به‌روز شدند.

## چه چیزی NOT VERIFIED
- اجرای CI گیت‌هاب روی head نهایی (`f62d87d`) سبز است؛ ولی تست «رکورد legacy جعلی → CI قرمز» در GitHub اجرا نشده.
- Inspector مستقل روی head نهایی وجود ندارد؛ حکم A6 فقط مستندات `be27d74` را پوشش می‌دهد.
- mismatch `phase3-bom-correction` با baseline فقط grandfather شده و حل نشده است.

## چرا P1 شروع نشد
شرط دستور «همهٔ P0 PASS» برقرار نیست: P0-1 BLOCKED است و P0-4/P0-3 هم شواهد GitHub/مستقل ندارند. طبق همان دستور، P1 (بک‌تست مرجع، رجیستری، آنالوگ M15) شروع نشد.

## قدم بعدی
1. مالک برای هر PR قطار، Inspector روی همان head بگیرد یا base نهایی (main) را تعیین کند.
2. CI گیت‌هاب پس از push بررسی و نتیجه ثبت شود.
3. تصمیم مالک برای mismatch و بازانتشار ۱۸ sidecar.
4. پس از رفع P0-1، P1 با دادهٔ UTC-corrected آغاز شود.
