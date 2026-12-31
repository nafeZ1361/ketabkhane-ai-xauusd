# SUMMARY — اصلاح ریشه (Root fix) انجام و چک‌های PR #48 سبز شدند

- ریشهٔ شکست: تست‌های AT-A4-03/04 فایل gitignored ‏`data/sample_300k.tsv` را می‌خواندند (در clean checkout غایب) → ‏SchemaError.
- اصلاح: پورت رویکرد PR #9 — تولید TSV مصنوعی قطعی (۱۲۰۰ ردیف، تاریخ‌های زمستانی بدون زمان مبهم DST) در TemporaryDirectory؛ assertionها بدون تغییر (≥5 نتیجه، دلتا‌ی شمارش ledger برابر نتایج، verdict ∈ {PASS,FAIL,INSUFFICIENT_EVIDENCE}). فقط `tests/test_a4_pipeline.py` (+31/−4)، commit ‏`6ff6b9e98da01abf03736c10a6fb2237f639fff3`.
- محلی: pytest ‏120 passed exit 0؛ ‏`scripts/quality.py` ‏PASS ‎(120 تست، ۰ خطا، پوشش top-level ‏95.77%‎)؛ encoding ‏0. عوارض جانبی اجرا روی فایل‌های شواهد tracked برگردانده شد.
- GitHub: run ‏`52833294385` روی head ‏`6ff6b9e…` — هر دو جاب **pass** (py3.10 ‏33s،py3.12 ‏26s). PR #48: OPEN/MERGEABLE؛ mergeState همچنان BLOCKED به‌خاطر reviewهای ruleset و نبود مجوز merge مالک.
- دامنه: این PASS فقط workflow ریشه (`CI — Test & Evidence Gate`) است. D1 همچنان BLOCKED (exact-head ویندوزی Guardian، Trusted Inspector/attestation).
- نکته: PR #9 (همان اصلاح روی شاخه خودش) هنوز باز است و حالا محتوای هم‌ارزشش در #48 آمده؛ بستن #9 بدون دستور مالک انجام نمی‌شود.
