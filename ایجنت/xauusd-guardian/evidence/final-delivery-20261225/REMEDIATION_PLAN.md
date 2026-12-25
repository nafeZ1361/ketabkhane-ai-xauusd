# REMEDIATION_PLAN — Master Execution Mission

اولویت (§Phase 1 مأموریت): critical/security ← architecture/data-integrity ← Guardian fail-closed ← ML/data-pipeline ← research/validation ← tests/CI ← docs/DX ← cleanup.

| # | کار | یافته | اولویت | خروجی قابل اثبات |
|---|---|---|---|---|
| R1 | سخت‌گیرسازی fail-closed مرزهای ورودی (schema/validation/costs/signals/backtest/stream/fracdiff/meta/feedback/regime) | MF-01..MF-09, MF-12 | انجام شد (`ff45cf8`) | ۳۳ تست رگرسیون + سوئیت سبز |
| R2 | ورودی CLI واقعی (گارد `__main__` + کنسول اسکریپت) | MF-10 | انجام شد (`ff45cf8`) | تست subprocess + smoke نصب تمیز |
| R3 | سخت‌گیرسازی نوع JSON در UI | MF-11 | انجام شد (`ff08e06`) | ۴ تست HTTP واقعی |
| R4 | ساخت رانر آزمایش ML-012 در `src/xauusd_research/ml_engine/runner.py` | MF-13 | بالا | رانر + تست + JSON/manifest + هش + اجرای کامل روی فیكسچر و بازاجرای reproducibility |
| R5 | هم‌ترازی Python/CI با قرارداد رسمی `>=3.11,<3.12`؛ path filterهای drift | MF-14, MF-15 | بالا | `pyproject`+ماتریس 3.11؛ CI سبز در SHA نهایی |
| R6 | به‌روزرسانی ادعاهای تعداد تست/پوشش در اسناد drift (۱۷۴→عدد واقعی نهایی، پس از تثبیت سوئیت) | MF-15 مرتبط | بالا | gov-drift سبز بدون drift |
| R7 | اجرای جامع شواهد: سوئیت کامل با ثبت دقیق (دستور، env، نسخه، SHA، زمان، شمارش، exit)، smoke نصب تمیز، کنترل‌های اسکریپتی | — | بالا | `TEST_RESULTS.md`, `INSTALLATION_AND_SMOKE_TEST.md` |
| R8 | ممیزی تطبیقی مستقل (بازبینی diff، تلاش برای شکستن، تست منفی تازه، چک ادعاهای doc-vs-code) و پیگیری یافته‌ها تا اصلاح+تست | — | بالا | `INDEPENDENT_AUDIT_REPORT.md` (با برچسب صادقانهٔ استقلال) |
| R9 | اسناد کاربر هم‌تراز کد واقعی (README/Quick Start/Testing/Troubleshooting/Security/Limitations/Known Issues) | — | متوسط | بدون دستور/قابلیت خیالی؛ هر ادعا قابل اجرا |
| R10 | گزارش نهایی + ماتریس پذیرش + manifest هش‌ها + پاسخ ۲۱ سؤال | — | بالا | `FINAL_DELIVERY_REPORT.md` (پاسخ ۲۱ سؤال با شاهد) |

## مرزهای غیرقابل عبور (در همهٔ Rها)

- بدون merge به `main`، بدون تغییر DEC/پین/prereg/آستانه‌ها، بدون DEMO/LIVE/اتصال بروکر.
- O1/O2 فقط پیش‌نویس‌های موجود؛ O3 (پذیرش آماری) BLOCKED می‌ماند؛ O4 (انتقال Guardian) تصمیم مالک است.
- تایم‌زون `UNVERIFIED`؛ دادهٔ واقعی غایب → هیچ ادعای real-data.
- سبز کردن تست با حذف assertion/skip توجیه‌ناپذیر ممنوع؛ یک استثنای مستند: تبدیل `test_empty_stream` به قرارداد fail-closed جدید (MF-08) چون خود تست رفتار معیوب را encode کرده بود.
