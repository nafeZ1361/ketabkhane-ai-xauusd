# 2026-11-22 — Branch divergence found during D-008 publication (discrepancy record)

- ROLE: Inspector/Orchestrator · ACTOR: AutoClaw (`DESKTOP-2NLF7CP\icFixer.ir`)
- RULE APPLIED: «هر مغایرتی دیدی بررسی و اصلاح کن» — بررسی شد؛ **رفع نیازمند تصمیم مالک است** (بازنویسی/ادغام تاریخ = عملیات حساس).
- SCOPE: انتشار logs بازرسی D-008؛ خارج از دامنه: force-push، rebase/merge خودسرانه، تغییر کد یا پلن‌ها.
- FACTS:
  - Local: `8a33cdd → 234e73e` (D-008 closure) `→ 0ff2abb` (logs) `→ <this commit>`.
  - Remote (`origin/fix/w1-timezone-validation`): `8a33cdd → … → f59a76b (phase9 plan) → 8ada861 (phase10) → dfa5c96 (phase11)`. **هیچ‌یک از فایل‌های D-008 در remote نیست** (WHEELHOUSE.sha256، requirements-hashed.lock، build_wheelhouse.py، evidence، report و آپدیت DECISIONS_LOG).
  - Remote محتوای دیگری دارد که در snapshot بازرسی‌شده نیست: `PROJECT_COMPLETION_PLAN.md` (D-029؛ وزن‌های فاز ۵ = 10/12/12/15/15/15/13/8 = 100)، `PHASE5_PLAN.md` (PRE-REGISTERED/BLOCKED ON D-008؛ D-028)، `PHASE7..11_PLAN.md`، و **تغییر کد نابازرسی‌شده**: `logging_setup.py` (حذف کلید خاموش‌کنندهٔ redaction — همان یافتهٔ P4)، `settings.py`، `test_config.py`، `test_logging_redaction.py`.
  - `git push` رد شد: non-fast-forward. **force-push انجام نشد** (ممنوع).
- VERDICT: `BLOCKED (publication)` — نه به‌خاطر D-008 (که PASS است)، بلکه به‌خاطر واگرایی تاریخ؛ حکم D-008 فقط روی snapshot `9a89352e…` معتبر است و شامل تغییرات کدِ remote نمی‌شود.
- FIX OPTIONS (تصمیم مالک): (A) cherry-pick/بازسازی `234e73e` روی `dfa5c96` و انتشار؛ (B) انتشار شاخهٔ جدا برای D-008؛ (C) کنار گذاشتن D-008 (توصیه نمی‌شود: PHASE5_PLAN صریحاً BLOCKED ON D-008 است). در هر حالت، تغییرات `logging_setup.py`/`settings.py` remote باید بازرسی مستقل جداگانه بگیرند.
- EVIDENCE: `artifacts/inspector-run-d008-20261122T165504/` (D-008 PASS) + خروجی `git fetch/log/diff` این جلسه (در گزارش نهایی نقل شده).
