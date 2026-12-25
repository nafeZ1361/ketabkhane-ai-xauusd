# BASELINE_AUDIT — Master Execution Mission (Phase 0)

- **تاریخ ثبت:** 2026-12-25
- **شاخهٔ کاری:** `arena/10bc6d84-ketabkhane-ai-xauusd` (مبنای PR #45)
- **HEAD شروع مأموریت:** `1e19f1c92ea8ab759ad8840849cba4e28f582d5f`
- **روش:** خواندن زندهٔ GitHub (`gh`/`git ls-remote`) + موجودی محلی؛ هیچ تغییری در این فاز اعمال نشد.

## ۱) وضعیت زندهٔ GitHub (لحظهٔ شروع)

| مورد | مقدار دقیق |
|---|---|
| `main` | `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` (در کل مأموریت‌های قبلی بدون تغییر) |
| PR #43 | OPEN → `main`، head `958bd3ed7…` روی `codex/guardian-ledger-integrity-20261211`، ۸۹۳ فایل، MERGEABLE / `BLOCKED` |
| PR #44 | OPEN → `main`، head `49a4624225431fd1139ccf09673a3344728fcf4a`، ۵۸ فایل، MERGEABLE / `BLOCKED` (با وجود CI سبز)، ۰ ریویو/ترد باز |
| PR #45 | OPEN → `arena/32cb9841-ketabkhane-ai-xauusd` (ثابت روی `49a4624…`)، head هنگام شروع `1e19f1c…`، MERGEABLE / `CLEAN` |
| کل PRهای باز / شاخه‌های ریموت | ۳۸ PR باز، ۸۹ شاخهٔ ریموت |
| CI روی PR #44/#45 | هر دو سبز (runs `51825375264`/`51825375274` برای #44؛ `51829217466`/`51829217509` برای #45) |
| Ruleset روی `main` | فقط `deletion` + `non_fast_forward` (id 28491450)؛ endpoint حفاظت کلاسیک 403 (integration token) |
| شاخهٔ Guardian مرجع | `origin/work/guardian-phase5-final-closure-20261129` @ `1e0c761e419acb1bad4ebe43d0eb01432f09d514` (۴۴۹ فایل) |
| شاخهٔ remediation PR43 | `origin/fix/pr43-review-remediation-20261225` @ `8a2c19a5e…` |

رابطهٔ PRها: #45 روی #44 استک شده؛ #44 و #43 هر دو مستقیم به `main`. هیچ merge انجام نمی‌شود مگر با دستور صریح مالک.

## ۲) ساختار مخزن (درخت کاری این شاخه)

```
AGENTS.md  AI_MEMORY/  README.md  artifacts/  config/  data/ (فقط .gitkeep)
docs/  legacy/  pyproject.toml  pytest.ini  quick_run.py  run_mvp.py
scripts/  src/  tests/  validation/  vault/  ایجنت/
src/xauusd_research/    backtest cli costs fracdiff meta_labeling regime
                          report schema strategies strategy_generator stream
                          timezones validation  indicators/  ui/  ml_engine/
src/xauusd_research/ml_engine/   feedback_loop.py  regime_tree.py  (فقط همین دو)
tests/                  ۳۱ فایل تست (شروع مأموریت) + fixtures/synthetic_500.csv
```

- فایل‌های تکراری/ناسازگار شناخته‌شده: `validation/gates.yaml` (stub منسوخ، عمدی) در برابر `config/gates.yaml` (کاننیکال) — از مأموریت‌های قبلی مستند؛ `docs/agent-log/` و `ایجنت/agent-log/` آینهٔ بایت‌به‌بایت (۶/۶ فایل، SHA-256 برابر — تأییدشده در Mission 3).
- markerهای `TODO/FIXME/XXX/NotImplemented` در `src`+`scripts`: **هیچ‌کدام**.
- درخت کاری هنگام شروع: تمیز (clean)، بدون فایل ناشناخته.

## ۳) موجودی ML واقعی

| جزء | وضعیت واقعی در این درخت | شواهد |
|---|---|---|
| `fracdiff.py` (FFD) | موجود، تست‌شده (`test_institutional`, `test_ml_integration`) | نقص NaN → MF-05 |
| `meta_labeling.py` (Triple Barrier) | موجود، تست‌شده | نقص ایندکس منفی → MF-06 |
| `ml_engine/regime_tree.py` | موجود، تست‌شده (`test_ml_feedback`) | classify(NaN)=ALLOW_RANGE → MF-04 |
| `ml_engine/feedback_loop.py` | موجود، تست‌شده (`test_ml_feedback`, `test_feedback_denominator`) | NaN pnl → MF-07 |
| ML-007/009/010/011 | **فقط ذکر در** `MASTER_REMAINING_WORK_EXECUTION_PLAN_20261218.md` (شاخهٔ PR43)؛ هیچ سند/تست با این IDها در هیچ شاخه‌ای نیست | MF-17 (UNVERIFIED در سطح ID؛ ماژول‌ها و تست‌هایشان در SHA دقیق revalidate شدند) |
| ML-012 (رانر آزمایش ML) | **در هیچ شاخه‌ای کدی وجود ندارد**؛ فقط شرح نقص در پلن: «runner configuration-key error, string/numeric comparison issue, and missing final JSON/manifest» | MF-13 → ساخت رانر در مسیر استاندارد موجود |
| دادهٔ واقعی `data/sample_300k.tsv` | در main/PR43/Guardian **غایب** | MF-16 (BLOCKED_EXTERNAL) |
| `data/research/xauusd_research_utc_corrected.sqlite3` | در main/PR43 **غایب** | MF-16 |
| Brain2 | در این درخت **غایب**؛ وضعیت پلن: `NOT_VERIFIED / SOURCE_RECONCILIATION_REQUIRED` | MF-18 |

## ۴) فازهای Guardian

- Phase 5 (100/100، D-034..D-045 + D-008): فقط روی شاخهٔ Guardian (`1e0c761…`)؛ در درخت main/PR44/PR45 اثری نیست → **NOT_VERIFIED در این درخت** تا انتقال انتخابی طبق `GUARDIAN_TRANSFER_MAP.md` (Mission 3) + بازرسی مستقل. انتقال، تصمیم مالک (O4) است و در این مأموریت انجام نمی‌شود.
- Phase 6: **NOT STARTED** در هر دو درخت؛ تنها فایل مرتبط در main: `ایجنت/xauusd-guardian/PHASE6_PLAN.md`.
- در این درخت هیچ سطح اجرایی وجود ندارد: grep برای `order_send|MetaTrader5|place_order|…` در `src` خالی است (تأییدشده).

## ۵) Research / Backtesting / Data Pipeline

- پایپ‌لاین: `schema → validation → strategies/backtest|stream → report` با پین‌های هش (`validation/PIN_MANIFEST.json` هر ۳ ورودی `BLOCKED_PENDING_OWNER_DECISION`، بدون تغییر در این مأموریت).
- DSR `0.007103075692491412 < 0.95` FAIL پایدار؛ PBO `0.728571` نامعتبر تحت M=1 اصلاح‌شده؛ `STATISTICAL_ACCEPTANCE = BLOCKED` (O3).
- تایم‌زون: `UNVERIFIED` (هیچ شاهد جدیدی در این مأموریت تولید نشد؛ دادهٔ sqlite اصلاح‌شده غایب است).
- دادهٔ مرجع واقعی در مخزن نیست؛ `data/` فقط `.gitkeep`. تست‌ها روی `tests/fixtures/synthetic_500.csv` (۵۰۰ کندل مصنوعی) اجرا می‌شوند.

## ۶) وابستگی‌ها و محیط

- `pyproject.toml`: `requires-python = ">=3.10"`, `dependencies = []` (ریشه stdlib-only).
- **ناسازگاری با قرارداد رسمی:** سیاست رسمی پروژه `>=3.11,<3.12` (هدف محلی `C:\Python311\python.exe`؛ شاخهٔ Guardian همین را دارد). CI فعلی 3.10+3.12 تست می‌کند → MF-14.
- محیط این سندباکس: Python 3.11.2 (`/usr/bin/python3.11`)؛ pytest 8.3.4 در venv موقت `/tmp/venv-pr44`. نصب تمیز (`pip install .`) بدون وابستگی ممکن است (تأییدشده در Phase 8).

## ۷) خروجی این فاز

- این فایل + `BASELINE_STATE.json` (همان داده‌ها، ماشین‌خوان).
- فهرست نقص‌ها: `FINDINGS_REGISTER.md` (MF-01..MF-18 + ارجاع F-01..F-22 تاریخی).
- نقشهٔ اجرا: `REMEDIATION_PLAN.md`؛ ردیابی: `MASTER_PROGRESS.md`.
- شواهد تاریخی (از جمله پوشهٔ `pr44-release-gate-20261225/`) دست‌نخورده حفظ شد؛ نسخهٔ موازی ساخته نشد.
