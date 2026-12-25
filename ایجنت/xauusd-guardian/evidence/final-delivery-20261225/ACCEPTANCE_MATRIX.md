# ACCEPTANCE_MATRIX — گیت‌های پذیرش (Master Execution Mission)

سه وضعیت نهایی هرگز با هم قاطی نمی‌شوند: **A) تحویل مهندسی** (این مخزن/شاخه)، **B) پذیرش پژوهشی/آماری**، **C) مجوز عملیاتی**.

| گیت | معیار | وضعیت | شاهد |
|---|---|---|---|
| A1 Repository Integrity | درخت/تاریخچه سالم؛ پین‌ها دست‌نخورده؛ بدون rewrite | PASS فقط برای integrity-known-state | `check_hash_pins` known-state را PASS می‌کند، اما ۳ entry BLOCKED، دو pin mismatch و صفر VERIFIED است؛ `main` بدون تغییر |
| A2 Engineering | نقص‌های کد یافت‌شده اصلاح‌شده؛ معماری بدون سطح اجرا | PASS | MF-01..MF-15, MF-19..MF-22 در `FINDINGS_REGISTER.md`؛ grep سطح اجرا خالی |
| A3 Tests | سوئیت واقعی سبز، بدون سبزشدن صوری | PASS | ۲۴۹ passed، ۱ skipped؛ quality ۲۵۰ tests، coverage ۸۷٫۹۹٪ (`TEST_RESULTS.md`) |
| A4 Regression | تست رگرسیون برای هر نقص + منفی‌ها | PASS | فایل‌های hardening/ML-012/UI؛ فازی ۲۰۰ جهش |
| A5 ML | پایپ‌لاین کامل و قابل بازتولید؛ بدون ادعای جعلی | PASS (plumbing) | `ML_COMPLETION_REPORT.md`؛ دادهٔ واقعی: MF-16 |
| A6 Data Integrity | رد دادهٔ فاسد در مرز؛ provenance صادقانه | PASS مکانیزم؛ دادهٔ واقعی BLOCKED بیرونی (MF-16) | `DATA_INTEGRITY_REPORT.md` |
| A7 Guardian | fail-closed کد موجود؛ Phase5/6 بی‌ادعا | PASS موجود؛ Phase 5 NOT_VERIFIED، Phase 6 NOT STARTED (O4) | `GUARDIAN_SECURITY_REPORT.md` |
| A8 CI/CD | گردش‌کارها هم‌تراز قرارداد؛ drift پوشش‌دار | **PASS** | test run `51838219442` و drift run `51838219460` هر دو PASS؛ count=250 (`CI_CD_VERIFICATION.md`) |
| A9 Installation | نصب تمیز + smoke | PASS (Linux Python 3.11.18 و Windows hosted Python 3.11.9)؛ Windows 10 محلی NOT_RUN | `INSTALLATION_AND_SMOKE_TEST.md` |
| A10 Documentation | اسناد هم‌تراز کد واقعی | PASS | README/AI_HANDOFF اجرا-محور؛ ادعاهای drift به‌روز |
| A11 Security | صفر Critical/High بازِ کد این درخت | PASS | MF-16 بیرونی است نه نقص کد؛ F-04 تاریخی مستند و نیازمند O1/O2 |
| A12 Independent Audit | بازرسی **مستقل شخص ثالث** | **FAIL (برآورده نشده)** | `INDEPENDENT_AUDIT_REPORT.md` — self-audit دو دوره انجام شد؛ بازرس جدا در محیط نبود |
| A13 Artifacts | ۱۷ مصنوع استاندارد + هش قابل‌بررسی | PASS (در کامیت تحویل تکمیل می‌شود) | `ARTIFACT_MANIFEST.sha256` + ‏`sha256sum -c` |
| A14 Governance | بدون تصمیم‌گیری نیابتی؛ DEC/پین/prereg دست‌نخورده | PASS | O1..O6 در `BLOCKERS_AND_OWNER_DECISIONS.md`؛ هیچ DEC/پینی تغییر نکرد |

## احکام سه‌گانه
- **A. ENGINEERING DELIVERY:** به‌علت FAIL گیت A12 بر اساس تعریف خودش، حکم نهایی **`DELIVERY BLOCKED`** است (تنها مانع مهندسی: نبود بازرس مستقل جدا؛ همهٔ گیت‌های کدی/A5-A11/A13/A14 پاس‌اند).
- **B. RESEARCH / SCIENTIFIC ACCEPTANCE:** **`BLOCKED`** — `STATISTICAL_ACCEPTANCE = BLOCKED` (O3)؛ DSR مردود؛ N=23/M=1؛ prereg پس از اجرا. بدون تغییر.
- **C. OPERATIONAL AUTHORIZATION:** **`NONE`** — هیچ مجوز DEMO/LIVE/اتصال وجود ندارد و صادر نشد.
