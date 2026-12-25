## به‌روزرسانی وضعیت مهندسی و شواهد CI (2026-12-25)

این بخش مرجع جاری است و اعداد/SHA تاریخی پایین‌تر را برای HEAD فعلی supersede می‌کند.

- HEAD شاخه PR #45: `8d87637da85862f23f3f002782e4c8ce4693bbad`
- تغییرات ML-012: strict falsey-config rejection، publication اتمیک کل پوشهٔ evidence، load/hash-validate/inference API، regression/fault-injection tests.
- تغییرات regime: fail-closed در warmup ناکافی، OHLC/window validation، True Range با لحاظ gap؛ مستندات classifier و feedback به‌عنوان heuristic اصلاح شدند.
- CI Python 3.11.18: 241 passed، 1 skipped؛ quality gate: 242 tests، 0 failure، 0 error؛ coverage **85.59%**؛ encoding/hygiene/parity/transfer/ledger/hash-pin همگی PASS.
- CI runs: test `51836640753` و drift `51836640764`، هر دو PASS.
- PR #45 همچنان OPEN و base آن شاخهٔ PR #44 است، نه main. main تغییر نکرده و merge انجام نشده است.
- این وضعیت، Engineering CI را سبز می‌کند؛ گیت A12 بازرسی شخص ثالث همچنان باز است. Research acceptance همچنان BLOCKED و Operational Authorization برابر NONE است.

# ENGINEERING_COMPLETION_REPORT — Master Execution Mission

- **SHA مبنای شواهد تست:** `5827e88f73bf3bfb8f689a634d43e25e74eb6b64` (کد؛ کامیت‌های بعدی این پوشه فقط اسناد شواهدند — در `FINAL_DELIVERY_REPORT.md` فهرست شده‌اند)
- **شاخه/PR:** `arena/10bc6d84-ketabkhane-ai-xauusd` / PR #45 (→ `arena/32cb9841-…` @`49a4624`)
- **نتیجهٔ مهندسی:** همهٔ نقص‌های یافت‌شده اصلاح و با تست اثبات شدند؛ تنها گیت برآورده‌نشده، بازرسی مستقلِ شخص ثالث است (رجوع به `INDEPENDENT_AUDIT_REPORT.md` و حکم نهایی).

## چه چیزی کامل شد

### ۱) Fail-closed در همهٔ مرزهای داده (MF-01..MF-09, MF-12, MF-19..MF-22)
ریشهٔ مشترک نقص‌ها: مقایسه‌های NaN در پایتون همیشه False‌اند؛ پس مقادیر غیرمتناهی/نامعتبر از چک‌های `<=0`/OHLC رد می‌شدند و خروجی «قابل معامله» تولید می‌کردند. اصلاح در لایهٔ ورود هر ماژول (`schema`, `validation`, `strategies`, `backtest`, `stream`, `costs`, `fracdiff`, `meta_labeling`, `ml_engine/*`, `regime`) + تست رگرسیون برای هر مورد (`tests/test_failclosed_hardening.py`، ۳۹ تست).

### ۲) ورودی CLI واقعی (MF-10)
`python -m xauusd_research.cli` قبلاً بی‌صدا با exit 0 هیچ کاری نمی‌کرد. گارد `__main__` + اسکریپت کنسول `xauusd-research` اضافه شد؛ تست subprocess واقعی + smoke نصب تمیز.

### ۳) UI سرور (MF-11)
پروفایل غیررشته‌ای دیگر اتصال را crash نمی‌کند (400 تمیز)؛ `trend_window` فقط int واقعی JSON؛ escape در HTML. ۴ تست HTTP واقعی.

### ۴) رانر ML-012 (MF-13) — رجوع به `ML_COMPLETION_REPORT.md`

### ۵) CI/Python (MF-14, MF-15) — رجوع به `CI_CD_VERIFICATION.md`

### ۶) اسناد هم‌تراز کد (R9)
README: دستورات اجرا-محور تأیید شدند؛ مثال `sample_300k` (غایب از مخزن) با فیكسچر جایگزین شد؛ بخش Requirements/Limitations افزوده شد. ادعاهای TEST/coverage در اسناد drift به‌روز و با منطق gov-drift محلی PASS شدند.

## معماری (تأییدشده)
- جهت وابستگی یک‌سویه: `schema → validation → strategies/backtest/stream → report`؛ `ml_engine` مصرف‌کنندهٔ سطح بالا، بدون مسیر بازگشتی و بدون هیچ سطح اجرا (grep ‏`order_send|MetaTrader5|place_order` در `src` خالی).
- کانفیگ واحد: پروفایل بروکر فقط از `BrokerProfile.from_dict` با اسکیمای سخت‌گیر؛ گیت‌های آماری فقط از `config/gates.yaml` (کاننیکال، پین‌ها دست‌نخورده).
- مسیرها portable (Pathlib)، بدون مسیر ماشینی؛ هیچ secret در مخزن نیست (grep + hygiene gate).
- logging: CLI خروجی متنی محدود به stdout/stderr با exit code معنایی (0/2/3)؛ UI لاگ HTTP را خاموش و خطاها را ساخت‌یافته برمی‌گرداند.

## آمار تحویل (از خروجی ابزار، نه ادعا)
- تست‌ها: ۱۷۴ → **۲۳۴** (+۶۰ تست جدید: ۳۹ hardening+۴ UI+۱ CLI entry+۱۶ ML-012… جمع‌بندی دقیق در `TEST_RESULTS.md`)
- پوشش خطی کل بسته: ۸۴٫۷۹٪ → **۸۵٫۹۴٪** (آستانه ۸۰٪، `scripts/quality.py`)
- کامیت‌های کد این مأموریت: `ff45cf8` (hardening+CLI)، `ff08e06` (UI)، `3e61be7` (ML-012+baseline)، `ad867d4` (CI/Python)، `e17f2eb` (audit r1)، `809d242` (docs)، `5827e88` (audit r2) + کامیت‌های اسناد شواهد.
