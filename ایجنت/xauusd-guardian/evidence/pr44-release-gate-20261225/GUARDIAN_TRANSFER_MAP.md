# GUARDIAN TRANSFER MAP — selective independent transfer plan (Mission 3)

## شناسنامه

| مورد | مقدار |
|---|---|
| شاخهٔ مرجع بررسی‌شده | `origin/work/guardian-phase5-final-closure-20261129` |
| SHA اسنپ‌شات | `1e0c761e419acb1bad4ebe43d0eb01432f09d514` (2026-11-29، «F8: synchronize pinned harness…») |
| اندازهٔ اسنپ‌شات | ۴۴۹ فایل tracked؛ مسیرهای مشترک با `main` ‏(c667cdb…) ‏۱۴۵ از ۱۴۶؛ مسیرهای فقط-گارین ۳۰۴ |
| مسیر فقط در `main` (در اسنپ‌شات نیست) | `ایجنت/xauusd-guardian/PHASE6_PLAN.md` — در PR انتقال **حفظ** شود، با اسنپ‌شات جایگزین نشود |
| تاریخ | 2026-12-25 |
| مبنای وضعیت | انتقال انجام نشده است؛ این سند نقشهٔ انتخابی است، نه ادغام. شاخهٔ بزرگ PR #43 (`codex/guardian-ledger-integrity-20261211` @ ‏`958bd3ed…`) عیناً ادغام نمی‌شود. |

## ۱) مجموعهٔ انتقال انتخابی (از اسنپ‌شات `1e0c761…`)

| دسته | مسیرها روی اسنپ‌شات | تعداد | یادداشت انتقال |
|---|---|---:|---|
| هستهٔ گاردین | `ایجنت/xauusd-guardian/src/guardian/**` | ۳۴ | adapters(۲)، application(۳)، audit(۲)، config(۱)، contracts(۴)، domain(۸)، firewall(۷: ipc, kill_switch, launcher, policy, risk, worker, worker_security)، observability(۱)، reporting(۱)، storage(۲) + `__init__` ‏ها |
| تست‌ها | `ایجنت/xauusd-guardian/tests/**` | ۴۱ | unit + security + `conftest.py` + یک fixture؛ با پایتون‌پث خودش (بند ۳) اجرا می‌شوند |
| اسکریپت‌ها | `ایجنت/xauusd-guardian/scripts/**` | ۱۱ | شامل `preflight.py` (گیت ۲ Phase 5) و `build_wheelhouse.py` (D-008) |
| پیکربندی/دیتابیس | `configs/` ‏(۱) + `migrations/` ‏(۴) | ۵ | مهاجرت‌های 0001–0003 دست‌نخورده (قید `PHASE6_PLAN.md`) |
| تأییدیه‌ها | `approvals/` | ۸ | زنجیرهٔ A-01…A-08؛ A-04/A-05 همچنان غایب |
| وابستگی‌ها | `requirements.lock`، `requirements-hashed.lock`، `WHEELHOUSE.sha256`، `pyproject.toml` | ۴ | مجموعهٔ hermetic ‏D-008 ‏(۸ wheel پین‌شده؛ Python 3.11.8)؛ MetaTrader5 فقط در این زیرپروژه (بند ۳) |
| سوابق تصمیم/وضعیت | `DECISIONS_LOG.md`، `PROJECT_STATE.md`، `CHANGELOG.md`، `AGENTS.md` تو‌در‌تو، `README.md` | ۵ | رکوردهای D-001…D-045؛ ادعاهای وضعیت بدون تغییر برچسب منتقل می‌شوند (بند ۴) |
| برنامه‌ها | `PHASE2_PLAN.md` … `PHASE5_PLAN.md` + ‏`PHASE5_F1..F8_*_PLAN.md` ‏(۸) + `PHASE7..12` ‏(۶) + `PROJECT_COMPLETION_PLAN.md`، `MONTE_CARLO.md` | ۲۱ | برنامه‌های فازهای بعد صرفاً سابقه‌اند؛ وضعیتشان را تغییر نمی‌دهند |
| تحویل/گزارش | `HANDOFF/` ‏(۲۶) + `reports/` ‏(۱۵) | ۴۱ | شامل `REPORT-PHASE5-F1-REMEDIATION*.md` |
| شواهد | `evidence/` | ۱۰۵ | شامل `evidence/external-inspector/PHASE5-F1-INSPECTION-e48729c-REGISTRATION.md` و sidecarهای هش‌دار؛ قبل/بعد انتقال با SHA-256 فایل‌به‌فایل راستی‌آزمایی شود |
| نادیده‌گرفتار | `.gitignore` زیرپوشهٔ گاردین | ۱ | حفظ شود تا JSONهای خام محلی وارد درخت نشوند |

## ۲) گردش‌کارها و زیرساخت ریشه‌ای (انتقال جداگانه، هم‌نام‌ها بازنویسی نمی‌شوند)

مسیرهای مشترک با `main` ‏(۱۴۵) شامل `ci.yml` و `gov-drift.yml` ریشه است؛ نسخهٔ اسنپ‌شات آن‌ها
**جایگزین نمی‌شود**. فقط افزودنی‌های زیر منتقل می‌شوند (مسیرشان فقط به پوشهٔ گاردین گره خورده است):

- `.github/workflows/guardian-ci.yml` + `guardian-f1-independent-inspector.yml` … ‏`guardian-f8-…` ‏(مجموع ۹)
- `.github/guardian-inspector/` ‏(۵): ‏`f1_inspector.py` … ‏`f4_inspector.py` + `run_as_inspector.ps1`

## ۳) وابستگی‌های ریشه‌ای و تعارض‌های قابل پیش‌بینی

| موضوع | ریشه (`main`) | گاردین (اسنپ‌شات) | قاعدهٔ انتقال |
|---|---|---|---|
| وابستگی پایتون | `dependencies = []` ‏(stdlib-only) | `MetaTrader5==5.0.6231` اعلامی ولی نصب از `requirements.lock` ‏(D-004)؛ ‏`requires-python >=3.11,<3.12` | گاردین زیرپروژهٔ مستقل با lock خودش می‌ماند؛ **هیچ وابستگی‌ای به ریشه اضافه نمی‌شود** |
| اجرای تست | `pytest.ini` ریشه → ‏`tests/` ریشه (۱۷۴ تست پژوهش) | `pyproject` گاردین: ‏`pythonpath=["src"]` ‏نسبی به پوشهٔ گاردین، `testpaths=["tests"]` | سوئیت گاردین فقط از پوشهٔ خودش اجرا شود (مثل `guardian-ci` روی windows-latest)؛ وارد شمارش ریشه نشود |
| نام workflowها | ‏`ci.yml`، ‏`gov-drift.yml` | همان نام‌ها روی اسنپ‌شات + ‏`guardian-*` ‏افزودنی | فقط `guardian-*` و پوشهٔ `guardian-inspector` منتقل شود |
| `PHASE6_PLAN.md` | موجود (تنها مسیر فقط-مین) | ناموجود | پس از انتقال هم موجود بماند؛ شروع Phase 6 همچنان منوط به پذیرش مستند Phase 5 |
| جدایی پژوهش/هسته | `src/xauusd_research` بدون import گاردین | `src/guardian` مستقل | هیچ import دوطرفه‌ای ساخته نشود؛ وابستگی research از هسته جدا می‌ماند |

## ۴) آینه‌های agent-log — نتیجهٔ مقایسهٔ واقعی

روش: برای هر فایل در دو پیشوند روی اسنپ‌شات `1e0c761…`، SHA-256 بلاب گیت محاسبه و مجموعه‌ها مقایسه شد.

```text
docs/agent-log files: 6 | ایجنت/agent-log files: 6
only in docs/agent-log: 0 | only in ایجنت/agent-log: 0
common: 6 | hash mismatches: 0
```

**نتیجه: هر ۶ فایل متناظر بایت‌به‌بایت برابرند.** قاعدهٔ انتقال: یک نسخهٔ canonical در
`ایجنت/agent-log/` (چسبیده به درخت گاردین) نگه داشته شود و `docs/agent-log/` آینهٔ
بایت‌برابر بماند؛ PR انتقال باید همین مقایسه را روی درخت نهایی بازاجرا کند (روش بالا
قابل بازتولید است).

## ۵) وضعیت فازها — بدون تغییر با این نقشه

- **Phase 5 را بدون شواهد پذیرش تغییر ندهید.** روی اسنپ‌شات، `PROJECT_STATE.md` مورخ
  2026-11-29 ادعای ‏F1 ACCEPTED ‏(D-034) تا F8 ACCEPTED ‏(D-045) و جمع ‏100/100 دارد و
  D-008 «ACCEPTED WITH DISCLOSED D-2/D-4 RESIDUALS» است؛ سوابق ورود (D-024/D-027 ‏MET،
  ‏D-028 ‏MET، redaction ‏MET، ‏AGENTS ‏MET، preflight با D-032 بسته) ثبت شده‌اند.
  در درخت `main`/PR #44 هیچ‌یک از این سوابق نیست: وضعیت درخت اصلی
  **PRE-REGISTERED / BLOCKED** می‌ماند و ادعاهای اسنپ‌شات در درخت اصلی **NOT_VERIFIED**
  اند تا وقتی درخت منتقل‌شده روی `main` با CI گاردین و بازرسی مستقل روی اسنپ‌شات منجمد
  خودش تأیید شود. نام‌گذاری: D-031/D-032 گاردین با DEC-2026-031/032 پژوهش یکی نیست.
- **Phase 6 همچنان NOT STARTED** (در هر دو درخت)؛ هیچ backtest مرجعی معتبر اعلام نمی‌شود؛
  شروع آن به پذیرش مستند Phase 5 در مسیر اصلی گره خورده است (`PHASE6_PLAN.md:3-4`).

## ۶) چک‌لیست PR انتقال (برای اجرای آینده، پس از تصمیم مالک O4)

1. انتقال انتخابی دسته‌های بند ۱ و گردش‌کارهای بند ۲ از `1e0c761…`؛ حفظ `PHASE6_PLAN.md` موجود.
2. مانیفست SHA-256 فایل‌به‌فایل قبل/بعد برای هر ۲۷۵+ فایل منتقل‌شده؛ مقایسهٔ آینه‌های agent-log (بند ۴).
3. اجرای `guardian-ci` (windows-latest، Python 3.11، نصب از `requirements.lock`) روی درخت منتقل‌شده.
4. بازرسی مستقل فقط‌خواندنی روی اسنپ‌شات منجمد منتقل‌شده؛ تنها پس از PASS آن، وضعیت Phase 5
   در `PROJECT_STATE.md` مسیر اصلی به‌روزرسانی شود — وگرنه NOT_VERIFIED می‌ماند.
5. هیچ تغییری در `src/xauusd_research`، آستانه‌ها، پین‌ها یا سوابق پژوهش در PR انتقال.
