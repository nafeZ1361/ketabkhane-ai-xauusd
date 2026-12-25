# MASTER_PROGRESS — Master Execution Mission

وضعیت‌ها: `NOT_STARTED / IN_PROGRESS / FIXED / TESTED / INDEPENDENTLY_VERIFIED / BLOCKED_OWNER_DECISION / BLOCKED_EXTERNAL_DEPENDENCY / NOT_APPLICABLE`

| ID | کار | اولویت | وضعیت | اقدام | فایل‌های تغییرکرده | تست/اجرا | نتیجه | SHA مرتبط | بازرس مستقل | گام بعد |
|---|---|---|---|---|---|---|---|---|---|---|
| P0 | Phase 0 baseline | بالا | TESTED | موجودی زندهٔ GitHub/درخت/ML/Guardian/CI/env | `final-delivery-20261225/BASELINE_AUDIT.md`، `BASELINE_STATE.json` | `gh`/`ls-remote`/grep (ثبت‌شده در سند) | کامل | `1e19f1c` (شروع) | — (Phase 10) | P1 |
| R1 | Fail-closed مرزهای ورودی | بالا | TESTED | رفع MF-01..MF-09, MF-12 | ۱۱ ماژول `src` + `tests/test_failclosed_hardening.py` + `tests/test_stream.py` | pytest ۲۰۷ pass؛ quality PASS 85.14% | FIXED+TESTED | `ff45cf8` | pending (Phase 10) | R4 |
| R2 | ورودی CLI | بالا | TESTED | گارد `__main__` + `[project.scripts]` | `cli.py`, `pyproject.toml`, `tests/test_cli.py` | subprocess entry-point + نصب تمیز venv | FIXED+TESTED | `ff45cf8` | pending | R7 نهایی روی SHA پایانی |
| R3 | UI type-strictness | بالا | TESTED | رفع MF-11 | `ui/server.py`, `tests/test_ui_hardening.py` | ۲۳ تست UI pass | FIXED+TESTED | `ff08e06` | pending | — |
| R4 | رانر ML-012 | بالا | IN_PROGRESS | ساخت در مسیر استاندارد موجود؛ رفع سه نقص پلن با طراحی+تست | `ml_engine/runner.py` (جدید، در مسیر موجود)، `tests/test_ml012_runner.py` (جدید) | TBD (در گزارش ML) | — | در حال انجام | pending | JSON+manifest+repro |
| R5 | Python/CI alignment | بالا | NOT_STARTED | 3.11 contract + drift paths | `pyproject.toml`, `.github/workflows/*.yml` | CI در SHA پایانی | — | — | pending | R6 |
| R6 | به‌روزرسانی ادعاهای doc (تعداد تست) | بالا | NOT_STARTED | پس از تثبیت شمارش سوئیت | `docs/CURRENT_STATE.md`, `AI_MEMORY/01_STATE.md` | gov-drift محلی | — | — | pending | — |
| R7 | شواهد تست جامع + smoke نهایی | بالا | NOT_STARTED | روی SHA نهایی، یک اجرای ثبت‌شده | (خروجی در evidence) | TBD | — | — | pending | R8 |
| R8 | ممیزی تطبیقی مستقل | بالا | NOT_STARTED | پس از R4/R5/R7 | `INDEPENDENT_AUDIT_REPORT.md` | تلاش شکستن تازه روی diff نهایی | — | — | خودِ این ردیف | R9/R10 |
| R9 | اسناد کاربر | متوسط | NOT_STARTED | README و راهنماها هم‌تراز کد | `README.md`, `docs/*.md` (در صورت نیاز) | اجرای دستورات مستند | — | — | pending | R10 |
| R10 | گزارش نهایی + manifest | بالا | NOT_STARTED | ۱۷ مصنوع استاندارد + پاسخ ۲۱ سؤال | پوشهٔ `final-delivery-20261225/` | `sha256sum -c` | — | — | pending | تحویل |
| MF-16 | دادهٔ واقعی (sample_300k/sqlite) | بالا | BLOCKED_EXTERNAL_DEPENDENCY | مسیر provenance‌دار نیازمند مالک/دسترسی | — | — | غایب در همهٔ شاخه‌ها | — | — | تصمیم/دادهٔ مالک |
| MF-18/O4 | انتقال Guardian Phase 5 | بالا | BLOCKED_OWNER_DECISION | نقشه آماده (`GUARDIAN_TRANSFER_MAP.md`)؛ انتقال اجرا نمی‌شود | — | — | منتظر O4 | — | — | تصمیم مالک |

یادداشت صداقت: ستون «بازرس مستقل» تا Phase 10 برای همهٔ ردیف‌ها pending است؛ هیچ ردیفی بدون ممیزی
جداگانه `INDEPENDENTLY_VERIFIED` علامت نمی‌خورد.
