# 2026-12-07 (پیوست) — ثبت رشد دفتر A4 پس از فعال‌شدن تست‌ها

- ROLE: Developer · ACTOR: AutoClaw
- SCOPE: فقط `docs/evidence/a4_ledger.jsonl` (الحاق، بدون بازنویسی)؛ ارجاع به ثبت اصلی `2026-12-07-dataset-guard-and-backtest.md`.
- BASE: پس از کامیت `efcfc7f` روی شاخه `fix/w1-timezone-validation`.
- CHANGED: `docs/evidence/a4_ledger.jsonl` — ۲۰ رکورد الحاقی (زنجیرهٔ هش حفظ شده؛ هیچ رکورد قبلی تغییر نکرد). کامیت: `a61d107`.
- TESTS: `python scripts/quality.py` → exit 0، ۱۲۹ تست، ۰ failure، ۰ error، پوشش ۹۴٫۹۵٪ (آخرین اجرا پیش از این کامیت).
- VERDICT: **PASS** برای صحت زنجیره (الحاقی و بدون شکست زنجیره) — با یک یافتهٔ جانبی.
- EVIDENCE: `git show --stat a61d107`؛ شمارش: `git diff HEAD~1 HEAD -- docs/evidence/a4_ledger.jsonl` = ۲۰ افزودن، ۰ حذف.
- REMAINING: **یافتهٔ جانبی (جدید):** `tests/test_a4_pipeline.py` هر بار اجرا می‌شود، در یک فایل evidence ردیابی‌شده
  می‌نویسد؛ بنابراین هر `scripts/quality.py` موفق، worktree را dirty می‌کند. پیشنهاد (خارج از دامنهٔ این نشست):
  مسیر دفتر با متغیر محیطی قابل تغییر شود و در تست‌ها به یک فایل موقت اشاره کند. تا آن زمان، dirty شدن این فایل
  پس از هر اجرای تست، انتظارِ مستند است و نباید با `git checkout` دور ریخته شود (قاعدهٔ «شواهد بازنویسی نمی‌شوند»).
