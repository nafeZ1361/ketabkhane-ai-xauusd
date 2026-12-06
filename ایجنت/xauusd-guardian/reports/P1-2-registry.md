# P1-2 — رجیستری آزمایش — ۲۰۲۶-۱۲-۰۶

## وضعیت
PASS (سه ورودی ثبت شد؛ امضا/بازبینی مستقل ندارد)

## یک‌خطی
`research/ledger/experiments.jsonl` ساخته شد و ورودی‌های Block 0، Block 1 و Block 2 با SHA و معیارها ثبت شدند.

## شواهد
- File: `research/ledger/experiments.jsonl` (۳ خط JSON، append-only)
- Block 0: dataset `e87db8f4…`، ۳٬۲۳۸٬۳۰۸ M1 / ۶۵۱٬۲۴۵ M5، verdict PASS
- Block 1: ۹ PR آماده، verdict READY_FOR_MERGE
- Block 2: dataset `e87db8f4…`، config `f7cd7d21cbaf…`، seed 42، ۱۲٬۷۸۷ معامله، PSR ۰٫۸۱، CI شامل صفر، verdict INCONCLUSIVE
- code_sha ورودی‌ها: `e0c1130a63c144a5bae07ab8dcf23391c061442e`

## چه شد
- اسکیمای ثابت: `dataset_sha`, `code_sha`, `config_sha`, `seed`, `metrics`, `verdict`, `reviewer`, `timestamp_utc`.
- سه ورودی با داده‌های واقعی همان بلوک‌ها نوشته شد؛ هیچ عددی جعل نشد.
- قاعدهٔ append-only: ویرایش خطوط قبلی ممنوع؛ اصلاح فقط با ورودی جدید.

## چه چیزی NOT VERIFIED
- reviewer ورودی Block 2 خالی/pending است؛ بازبینی مستقل انجام نشده.
- رجیستری امضای رمزنگاری یا hash-chain ندارد؛ فقط JSON خطی است.
- هیچ ابزار اعتبارسنجی خودکار برای schema هنوز ساخته نشده.

## قدم بعدی
1. افزودن `scripts/verify_experiment_ledger.py` برای اعتبارسنجی schema و زنجیرهٔ هش (Block 5/6).
2. ثبت reviewer پس از بازرسی.
3. ورودی Block 4/6 پس از اجرا اضافه شود.
