# وضعیت جاری پروژه

- برچسب محیط: `EXEC_ENV_AVAILABLE`
- فاز: A — هسته، MVP-1، مدل هزینه، اعتبارسنجی و رابط کاربری
- تاریخ: 2026-10-25 (Asia/Tehran)

## استراتژی نامزد
**استراتژی MA 100/400 — نامزد تأیید. تأیید نهایی منوط به داده M1 خارج از نمونه (۲۰۰۸-۲۰۱۵) که فعلاً در دسترس نیست.**

- با هزینهٔ کامل: ‎+1,107.15‎ دلار، PF 1.0735، افت 768.71 — `docs/evidence/cost_modeling.md`.
- Sanity Check ۲۰۲۴–۲۰۲۶ (درون‌نمونه‌ای): ‎+1,712.62‎ دلار، PF 1.2213 — `docs/evidence/sanity_check_2024_2026.md`.
- `ISSUE-2026-0010` → **DEFERRED**.

## وضعیت موتور
- بک‌تست حافظه‌ای و جریانی (هم‌ارزی اثبات‌شده)، بارگذار CSV/TSV با تبدیل زمان، اعتبارسنجی، مدل هزینه، خروجی و manifest.
- آزمون‌ها: ۸۶ آزمون، پوشش ۹۵٫۵۸٪.

## فاز A2 — رابط کاربری
- A2.1: `/health` و `/quality` (read-only، localhost) — `docs/evidence/a2_1_ui_skeleton.md`.
- A2.2: `GET /`، `GET /datasets`، `POST /runs`، `GET /runs/{id}` با صف در حافظه و محافظت Path Traversal — `docs/evidence/a2_2_run_form.md`.
- گام بعد: A2.3 (صفحهٔ نتایج و جدول معاملات).

## محدودیت‌ها
- هیچ ادعای سودآوری مجاز نیست (بدون تأیید خارج از نمونه).
- معامله واقعی، MT5 و ارسال سفارش فعال نیست.
- `legacy/source/` فقط آرشیو خواندنی است.

## به‌روزرسانی ۲۰۲۶-۱۰-۲۵ (سند مادر ۲.۰)
- سند حاکم: `docs/PROJECT_CHARTER_V3.md` (نسخهٔ ۲.۰). ساختار حافظه: `AI_MEMORY/`. سند پنجم: `docs/ADL.md`.
- A2.2 **منجمد** شد (توسعهٔ بیشتر ندارد)؛ اولویت بعدی **A2.5** = ماژول اعتبارسنجی آماری (PSR/DSR/PBO/بوت‌استرپ/دفتر آزمایش).
- تا اتمام A2.5، هیچ قابلیت UI جدیدی «آماده» اعلام نمی‌شود (DEC-2026-024).

## به‌روزرسانی ۲۰۲۶-۱۰-۲۶ (DEC-2026-025)
- `validation/gates.yaml` ساخته شد: DSR `INACTIVE_N_TOO_SMALL` (آستانه ۱۰)، PBO `INACTIVE_M_LESS_THAN_2` (آستانه ۲)، OOS `DEFERRED_NO_VALID_OOS`.
- `validation/splits.py` + آزمون‌های `AT-STAT-06` (۶ آزمون) اضافه شد؛ کل آزمون‌ها ۹۲.
- A3 فعال شد (فقط گرید پارامتری، بدون GA) — `docs/A3_SCOPE.md`.
- A2.2 منجمد؛ ledger/metrics لایهٔ A2.5 هنوز ساخته نشده و گام بعد است.

## به‌روزرسانی ۲۰۲۶-۱۰-۲۸ (زیرساخت حاکمیتی CI — ISSUE-2026-0012 RESOLVED)
- گیت تست روی GitHub Actions فعال شد: `.github/workflows/ci.yml` — اجرای کامل suite در هر push/PR + تولید artifact ماشین‌قابل‌بررسی `ci_evidence.json` (schema `ci-test-evidence/v1`). **فقط‌خواندنی** است؛ هیچ auto-commit/push/merge ندارد (Human-in-the-loop حفظ شده).
- نگهبان drift: `.github/workflows/gov-drift.yml` — cron روزانه؛ شمارش واقعی تست‌ها را با ادعاهای `AI_MEMORY/01_STATE.md` مقایسه و در صورت drift fail می‌کند.
- رفع باگ collect در pytest 9: `pytest.ini` با `-p no:libtmux` (پلاگین bundled مخرب؛ پروژه هیچ استفاده‌ای از libtmux ندارد).
- شواهد: PR #1 (`a22ae23`) + PR #2 (`229a65d`)؛ run نهایی main: test-gate ✅ (هر دو پایتون 3.10/3.12)، sentinel ✅ «No document/repo drift detected»؛ evidence: passed=109, failed=0.
- تگ rollback: `checkpoint/pre-ci-gate-main` (روی `a0c67bd`).

## به‌روزرسانی ۲۰۲۶-۱۲-۲۷ (arena/5ff2f2d8 — remediation و delivery evidence)
- اجرای محلی: Linux / Python 3.11.2؛ `python scripts/quality.py` → **155 tests passed، 0 failed/errors/skipped، پوشش recursive 86.55٪**؛ gate غیرخالی، موفق و skip-free است و CI evidence نیز skip را fail می‌کند (DEC-2026-036).
- اصلاح‌های تأییدشده: رد fail-closed ردیف‌های ناقص/اضافی و هدرهای تکراری، رد NaN/Infinity، strict JSON، حساب یکسان PnL در batch/stream، causal Supertrend و FracDiff، stop-first barriers، denominator صحیح feedback، non-overlapping walk-forward، verified/locked ledger و hardening UI.
- `quick_run.py`: اجرای synthetic با `ma_5_20`/trend 20 و ۱۷ معامله؛ برچسب `SYNTHETIC_FIXTURE_ONLY` و توقف `NO_TRADES` در صورت صفر معامله. نتیجه سودآوری یا مجوز اجرا نیست (DEC-2026-037).
- `scripts/check_integrity.py`: ledger ۳۰ رکورد PASS؛ دو pin موجود mismatch و gate عمداً `FAIL/BLOCKED` است. هیچ pin یا preregistration بازنویسی نشد.
- وضعیت علمی/عملیاتی: `STATISTICAL_ACCEPTANCE = BLOCKED`، `TIMEZONE_STATE = UNVERIFIED`، `REFERENCE_BACKTEST = BLOCKED`، `EXECUTION_AUTHORIZATION = NONE`.
- Guardian و Phase 6 در این snapshot پیاده‌سازی/acceptance نشده‌اند؛ `PHASE6_PLAN.md` همچنان waiting for Phase 5 acceptance است.
- شواهد کامل: `ایجنت/xauusd-guardian/evidence/final-delivery-20261227/`.
