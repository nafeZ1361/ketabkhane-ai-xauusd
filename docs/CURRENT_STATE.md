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
- CI در SHA `7ac899456664e04b8865161405abbe1a35eba97d`: Linux Python 3.10/3.11/3.12 هرکدام ۱۹۸ آزمون جمع‌آوری‌شده، ۱۹۸ PASS و بدون Skip؛ Windows Python 3.11 برابر ۱۹۷ PASS و یک Skip پلتفرمی مجاز؛ شکست صفر. پوشش کل ۹۵٫۵۸٪ تا ۹۵٫۶۱٪؛ پوشش `ui/server.py` برابر ۲۷۲/۲۷۲ (۱۰۰٪). گیت‌های CI و Drift سبز. دفتر خطا: ۱۹ مسئله، ۱۶ رفع‌شده، ۳ باز؛ ۴ رویداد رفع append-only. شواهد: `docs/evidence/coverage.md`.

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

## به‌روزرسانی راستی‌آزمایی ۲۰۲۶-۱۲-۲۷ — PR #44
- اجرای CI روی merge ref `da29bc663513eb87b1f97219cc63f4c91480dbab`، run `52134527803`: شمارش واقعی `pytest --co -q` برابر **۱۹۴ آزمون جمع‌آوری‌شده** است.
- Linux Python 3.12: **۱۹۴ passed، صفر failed، صفر errors** (artifact شناسهٔ `17985219296`).
- در زمان ثبت این یادداشت، jobهای Linux 3.10، Linux 3.11 و Windows 3.11 هنوز در حال اجرا بودند؛ نتیجهٔ کامل ماتریس هنوز تأیید نشده است.
- Drift-check همین run به علت ادعای قدیمی ۱۹۰ در اسناد شکست خورد؛ این یادداشت عدد جمع‌آوری فعلی را ثبت می‌کند. این اصلاح عدد، به‌معنای پذیرش آماری یا مجوز اجرا نیست.
