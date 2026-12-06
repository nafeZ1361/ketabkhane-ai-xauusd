# P0-4 — گیت شواهد در CI — ۲۰۲۶-۱۲-۰۶

## وضعیت
PASS (محلی + CI) — گیت با baseline هش‌شده پیاده شد و روی CI سبز است.

## یک‌خطی
`verify_evidence.py` اکنون با `--baseline` فقط رکورد جدید/تغییرکرده را می‌شکند؛ ۱۹ رکورد قدیمی هش‌پین شده‌اند و CI سبز می‌ماند.

## شواهد
- Baseline: `configs/evidence-baseline.json` با ۱۹ رکورد (۱۸ `LEGACY_CRLF` + ۱ `MISMATCH` با `disposition=KNOWN_UNRESOLVED`).
- اجرا: `python scripts/verify_evidence.py --baseline configs/evidence-baseline.json --fail-on-legacy` → `total=26 ok=7 baselined=19 legacy_crlf=0 mismatch=0`، exit 0.
- تست: `python -m pytest tests/unit/test_verify_evidence.py -q` → **۲۰ passed**.
- CI: step «Verify evidence records» در PR #36 روی `f62d87d` سبز شد؛ job `test` (run `47668321312`) و `test` دوم (run `47668327234`) هر دو pass.
- سایر checkها: `test (3.10)`, `test (3.12)`, `readiness-fixtures`, `validate-charter-docs` هم pass.

## چه شد
- `scripts/verify_evidence.py` از کامیت `1f30204` به این شاخه منتقل شد.
- `--baseline` اضافه شد: هر جفت `(target, declared)` در baseline → `BASELINED` (بدون fail)؛ رکورد جدید یا هش تغییرکرده → fail.
- `--fail-on-legacy` فقط روی رکوردهای legacy غیر-baselined اثر دارد.
- تست‌های جدید: baseline معتبر → 0؛ legacy جدید → 1؛ mismatch baselined → 0 و تغییر hash → 1؛ baseline نامعتبر → 2.

## چه چیزی NOT VERIFIED
- تست «رکورد legacy جعلی → CI قرمز» در سطح GitHub انجام نشده؛ فقط در تست واحد اثبات شده.
- mismatch موجود (`phase3-bom-correction`) با baseline فقط grandfather شده و **حل نشده** است؛ gate آن را تأیید نمی‌کند.

## قدم بعدی
1. تست قرمز‌شدن با یک رکورد legacy جدید روی شاخهٔ موقت (پس از تأیید مالک).
2. تصمیم مالک برای رفع mismatch و بازانتشار ۱۸ sidecar.
