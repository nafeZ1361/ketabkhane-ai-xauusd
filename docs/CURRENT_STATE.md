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
- آزمون‌ها: ۲۰۳ آزمون، پوشش ۹۴٫۱۲٪ روی کل بسته (به‌روزرسانی ۲۰۲۶-۱۲-۱۴؛ شمارش مطابق `scripts/quality.py`؛ دامنه از این تاریخ: `src/xauusd_research/**` + `validation/*.py`، ۲۶۰۱ statement).

## فاز A2 — رابط کاربری
- A2.1: `/health` و `/quality` (read-only، localhost) — `docs/evidence/a2_1_ui_skeleton.md`.
- A2.2: `GET /`، `GET /datasets`، `POST /runs`، `GET /runs/{id}` با صف در حافظه و محافظت Path Traversal — `docs/evidence/a2_2_run_form.md`.
- گام بعد: A2.3 (صفحهٔ نتایج و جدول معاملات) — پس از A2.5 که ساخته شد؛ A2.4-جزئی هم اعمال شد (به‌روزرسانی ۲۰۲۶-۱۲-۱۴).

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

## به‌روزرسانی ۲۰۲۶-۱۲-۱۳ (رفع drift گیت‌ها + الحاق پروژهٔ ایجنت)
- `tests/test_a4_pipeline.py` دیگر به `data/sample_300k.tsv` (gitignored) وابسته نیست؛ با TSV مصنوعی deterministic اجرا می‌شود (رویکرد PR #9) — suite روی checkout تمیز سبز است: **۱۵۰ passed**.
- ادعاهای شماره تست در همین سند و `AI_MEMORY/01_STATE.md` با شمارش واقعی (۱۵۰) و پوشش واقعی (`scripts/quality.py` = 95.78%) هم‌تراز شد تا گیت `gov-drift` سبز شود.
- پروژهٔ توده‌ای `ایجنت/xauusd-guardian/` (۲۴۳ فایل: src/tests/scripts/docs/evidence) به‌همراه `.github/workflows/guardian-ci.yml` و `docs/agent-log/` از شاخهٔ `fix/w1-timezone-validation` روی این شاخه آورده شد؛ پیش‌تر `main` فقط `PHASE6_PLAN.md` را از این پروژه داشت.
- `README.md`: بلوک کد UI (بک‌تیک-`n`) اصلاح و Layout با `ایجنت/` و `docs/agent-log/` کامل شد.
- اصلاحات کد پروژهٔ ایجنت (redaction، `settings.py`، `ema_cross.py`، `session.py`، README/HANDOFF، `guardian-ci`، تست‌های جدید) در همین تغییر است؛ جزئیات در `ایجنت/xauusd-guardian/CHANGELOG.md`.
- `docs/evidence/a4_ledger.jsonl` به نسخهٔ commitشده بازگردانده شد (اجرای تست‌ها ۵۰ سطر تکراری به آن اضافه کرده بود؛ اثبات‌شدنِ «دست نزدن به evidence» لازم بود).
- **سخت‌سازی CI:** `guardian-ci.yml` حالا `permissions: contents: read`، `concurrency`، `workflow_dispatch` و نصب `--require-hashes` دارد؛ `requirements.lock` وابستهٔ جاافتادهٔ pytest 9 یعنی `pygments` را (با sha256 برای ۸ چرخ) گرفت و با `pip download --require-hashes --platform win_amd64 --python-version 311 --implementation cp` تا انتها تأیید شد.
- **بررسی drift به `scripts/check_doc_drift.py` استخراج شد** (همان منطق sentinelِ `gov-drift`؛ اجرای محلی ~۱ ثانیه‌ای + هوک اختیاری `.githooks/pre-push` با `git config core.hooksPath .githooks`).
- **`.github/skills/` اضافه شد** — سه skill متعلق به پروژه برای agentهای Copilot: `guardian-verify` (تعریف واحدِ «سبز»)، `guardian-fail-closed` (فقط DEMO، مرزهای ورود MetaTrader5، تأییدنامه‌های A-04/A-05، redaction، تأییدنامه‌های فقط‌افزودنی)، `research-memory` (جای ثبت تصمیم/درس/وضعیت — بدون سند وضعیت رقیب).
- `vault/STATUS.md` با واقعیت هم‌تراز شد (نسخهٔ قبلی وضعیتِ پیش‌از-اصلاحات را می‌گفت).
- **لایهٔ آماری A2.5 ساخته شد** (`validation/stats.py`: PSR/DSR/E[max]، PBO با CSCV، بوت‌استرپ بلوکی، پارسر و ارزیگ gates — فقط stdlib) به‌همراه ۳۰ آزمون AT-STAT-07 (مجموع ۱۵۰). جزئیات: DEC-2026-033.
- `scripts/hash_gates.py` به stub قدیمی اشاره می‌کرد؛ به `config/gates.yaml` اصلاح و `config_hash` بازمحاسبه شد (`4d268cf5…`).
- A3: گزارش `docs/evidence/a3_grid_report.md` (از شواهد موجود) + پیش‌ثبت قفل‌شدهٔ `validation/prereg/a3_grid_rerun.md`؛ اجرای شاهدِ خانوادهٔ دوم به‌علت نبودِ دادهٔ واقعی در workspace مسدود است (`ISSUE-2026-0017`).
- «درس از خطا» (LESSON) به الگوی `docs/agent-log/README.md` اضافه شد؛ بج‌های سه گیت CI به README اضافه شد.

## به‌روزرسانی ۲۰۲۶-۱۲-۱۴ (رفع یافته‌های بازرسی مشورتی — DEC-2026-034)
- **گیت پوشش (`scripts/quality.py`)**: دامنهٔ سنجش از فقط `src/xauusd_research/*.py` (۷۵۸ statement) به کل بسته گسترش یافت — `src/xauusd_research/**/*.py` (زیرپکیج‌های `ui/`, `indicators/`, `ml_engine/`) + `validation/*.py` = ۲۳۳۵ statement؛ ترسیم threadها با `threading.settrace` تا کد سرور UI هم دیده شود. عدد جدید: **93.96%** (۲۱۹۴/۲۳۳۵)؛ آستانهٔ ۸۰٪ روی کل دامنه. سه آزمون ابزار در `tests/test_quality_tool.py` (مجموع ۱۵۳).
- آزمون‌ها: **۱۵۳ passed** ریشه؛ `docs/evidence/coverage.md` با دامنهٔ جدید بازتولید شد.
- **امنیت UI (H-03)**: `Host` allow-list (403 FORBIDDEN_HOST)، `Origin`/`Sec-Fetch-Site` (403 FORBIDDEN_ORIGIN)، `Content-Type: application/json` (415), `html.escape` برای گزینه‌های صفحه، جدول `RUNS` سقف‌دار (۲۰۰ ردیف + پاک‌سازی `artifacts/ui_runs/<id>`) و سقف ۴ اجرای هم‌زمان (503 BUSY). ۸ آزمون جدید در `tests/test_ui_security.py` → **۱۶۱ passed**؛ `docs/UI_CONTRACT.md` §۱۰/§۱۱ به‌روز شد.
- **بازتولیدپذیری و گیت‌مندی (H-01/H-05)**: بلوک `verdict` (min_trades=30، pf_min=1.0، dd_max=1000) به `config/gates.yaml` اضافه و `validation/verdict.py` از همان می‌خواند؛ `config_hash` جدید = `0f7d6e817f25…`؛ ردیف‌های لجر اکنون `seed`/`data_sha256`/`gates_sha256`/`commit` دارند؛ خروجی‌های JSON با `allow_nan=False` و `profit_factor` بی‌نهایت به `null` + پرچم `profit_factor_infinite`؛ `meta_labeling` پیش‌فرض محافظه‌کارانهٔ `sl_first` و `point_size` پارامتری؛ حذف تابع مردهٔ `count_families`؛ ۶+۴+۱ آزمون جدید (`test_verdict_gates.py`، `TestBarrierConvention`، `LedgerProvenanceTests`) → **۱۷۲ passed**.
- **اسکریپت اجرای زنجیرهٔ اعتبارسنجی (H-01)**: `scripts/run_validation.py` — بارگذاری داده، `splits.walk_forward` با purge/embargo، بک‌تست پنجرهٔ آزمون با گرم‌کردن از انتهای قطار، PSR و بوت‌استرپ PF، PBO اختیاری با ماتریس بازدهی، `gates_report` روی `config/gates.yaml`، `verdict.evaluate`، ثبت ردیف لجر با provenance و گزارش JSON اکید (`validation-report/v1`). `scripts/gap_sensitivity.py` پیاده‌سازی قفل‌شدهٔ DEC-2026-027 (fail-closed: تا `data_corrected_sha256=TBD` اجرا با exit 3 رد می‌شود). ۱۱ آزمون جدید (`test_run_validation.py` ۵، `test_gap_sensitivity.py` ۶) → **۱۸۵ passed**.
- `vault/STATUS.md` و `.github/skills/guardian-verify/SKILL.md`: شمارش کهنهٔ «۱۲۰» به «۱۵۳» اصلاح شد (تناقض قدیمی با ۱۵۰/۱۵۳).

- **CI/ابزار (M-04/M-07)**: `ci.yml` حالا `check_repo_hygiene`، `hash_gates.py --check`، `check_parity` روی fixture و `requirements-ci.txt` هش‌دار (pytest 9.2.0، هم‌نسخه با lock نستد) را هم اجرا می‌کند؛ `guardian-ci.yml` شغل لینوکسی برای ۳۷۹ آزمون نستد + شغل اختیاری `research-ci` گرفت؛ `pytest.ini` حذف و `pyproject.toml` تنها منبع تنظیمات pytest شد؛ `LICENSE` (MIT) و `CHANGELOG.md` اضافه شدند.
- **پزشکی‌بودن ابزار (M-03/M-06)**: `scripts/check_doc_drift.py` بازنویسی شد — ادعاهای شمارش «همه» باید با شمارش واقعی بخوانند (نه یکی)، شمارش نستد هم چک می‌شود، `vault/` و `.github/skills/` پوشش داده می‌شوند و پین `config/gates.yaml` با `validation/gates.sha256` و ذکر پیشوند در CURRENT_STATE بررسی می‌شود. `quick_run.py` دیگر هرگز «ZERO errors» با ۰ معامله نمی‌گوید (exit 1)، با fixture روی `ma_5_20` ۱۸ معامله می‌دهد؛ `run_full/sweep/sweep3` به `--csv` منتقل شدند و `run_full` روی لینوکس RSS می‌دهد.
- **جداسازی پژوهش (H-06)**: `research_edge.py` و دو تست pandas/sklearn از درخت Guardian به `research/` منتقل شدند (`research/requirements.lock` هش‌دار: numpy 2.4.6، scipy 1.17.1، scikit-learn 1.9.1، pandas 3.1.2 + pytest 9.2.0؛ ۶ تست روی venv جدا سبز)، `collect_ignore` در conftest نستد حذف شد (DEC-2026-038).
- **خانوادهٔ دوم اجرایی — Donchian breakout (پیش‌ثبت A3)**: `strategies.breakout_specs()` ۹ ترکیب قفل‌شدهٔ `validation/prereg/a3_grid_rerun.md` (`N∈{20,50,100}`, `M∈{10,20,50}`) را می‌سازد؛ `signals`/`breakout_signals` و `stream._feed_breakout` هم‌ارز بیت‌به‌بیت (تست parity برای هر ۹ ترکیب)؛ ورود بسته بالای بالاترین High N کندل قبل، خروج زیر پایین‌ترین Low M کندل قبل؛ `STRATEGY_BY_NAME` شامل `bo_*` شد و `strategy_generator.EXECUTABLE_FAMILIES = ("ma", "breakout")` → M≥2 و PBO/DSR با N واقعی قابل محاسبه است (DEC-2026-040).
- **سیم‌کشی `config/risk.yaml` (H-05)**: ماژول جدید `risk.py` (پارسر stdlib + `RiskConfig` + `RiskState`)؛ `run_backtest`/`StreamingBacktester`/`run_pipeline` پارامترهای `risk=` و `initial_equity=` گرفتند؛ CLI: `--risk-config` و `--initial-equity`؛ سقف ضرر روزانه (٪ equity)، سقف تعداد معامله در روز و سقف اسپرد روی هر ورود اعمال می‌شود؛ خلاصهٔ خروجی `kind`/`risk_config`/`initial_equity` را ثبت می‌کند.
- **رفع شکست CI پس از پوش (۲۰۲۶-۱۲-۱۴)**: (۱) `test (3.10)` — pytest 9.2.0 روی پایتون <3.11 به `exceptiongroup`/`tomli` نیاز دارد و `exceptiongroup` به `typing-extensions` → این سه با مارکر `python_version < "3.11"` و هش sha256 به `requirements-ci.txt` اضافه شدند؛ اعتبارسنجی با `pip download --python-version 3.10 ... -r` (۹ چرخ، exit 0) و نصب کامل روی venv 3.11 (exit 0)؛ (۲) `test-linux` — `--hash=` روی خط فرمان pip مجاز نیست («no such option: --hash») → همان فایل هش‌دار ریشه (`$GITHUB_WORKSPACE/requirements-ci.txt`) از طریق `-r` نصب می‌شود؛ نستد روی لینوکس 3.11 با همین venv: ۳۷۹ passed + compileall OK؛ (۳) تست رگرسیون `tests/test_ci_requirements.py` (۳ آزمون: پین دقیق/هش هر سطر، نسخه‌ها، وجود سه وابستگی مارکری 3.10) → ریشه **۲۰۳ passed**. LESSON در `docs/agent-log/2026-12-14-advisory-remediation.md` بخش «پیوست».
- آزمون‌ها: **۲۰۳ passed** ریشه، **۳۷۹ passed** نستد.
