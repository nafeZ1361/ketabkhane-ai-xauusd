## به‌روزرسانی لازم‌الاجرا پس از hardening و CI نهایی (2026-12-25)

این بخش مرجع جاری است و پاسخ‌های تاریخی پایین‌تر را در موارد SHA، تعداد تست، coverage، ML-012 و CI supersede می‌کند.

- آخرین کد: `4a4bb2f27779c4797ae23b8eac0590ed5c2bdf3b`؛ تشخیص خطای Manifest برای مسیرهای Windows/Linux نرمال شد و CI مستقل Windows اضافه شد.
- CI: Linux/Python 3.11.18 run `51839189057` PASS؛ Windows/Python 3.11.9 job `160265745407` PASS؛ drift run `51839189046` PASS.
- Linux pytest: **249 passed, 1 skipped**؛ Windows pytest: **248 passed, 2 skipped**. Quality gate هر دو سیستم‌عامل: **250 tests, 0 failures, 0 errors, 87.99% coverage**.
- Quality gate: **250 tests, 0 failures, 0 errors**؛ coverage **87.99%** (آستانه 80%). پوشش `ui/server.py` از **58/260 (22.31%)** به **127/260 (48.85%)** رسید؛ ERR-0016 هنوز باز است، چون پوشش اختصاصی UI هنوز کمتر از 50% است.
- `ARTIFACT_MANIFEST.sha256`: هر 16 فایل با SHA-256 مستقل دوباره محاسبه و تطابق همهٔ 16 مورد تأیید شد.
- Hash pin gate فقط known-state را پاس می‌کند: **3 BLOCKED, 2 mismatches, 0 VERIFIED**؛ ERR-0011/0012/0013 همچنان OPEN.
- ML-012 بعد از اجرای قبلی harden شد: ورودی falsey رد، انتشار کل پوشهٔ evidence اتمیک، مدل ذخیره‌شده با SHA و schema اعتبارسنجی، API بارگذاری و پیش‌بینی اضافه شد.
- Regime warmup ناکافی اکنون fail-closed است؛ RegimeDecisionEngine و FeedbackLoop صریحاً heuristic هستند و نباید مدل ML آموزش‌دیده تلقی شوند.
- Windows hosted runner تأیید شد؛ Windows 10 Pro 19045 محلی و `C:\Python311\python.exe` هنوز NOT_RUN است.
- PR #45 روی شاخهٔ `arena/10bc6d84-ketabkhane-ai-xauusd` باز است و base آن `arena/32cb9841-ketabkhane-ai-xauusd` (شاخهٔ PR #44) است. PR #44 هنوز به `main` مسدود است؛ بنابراین PR #45 با وجود checks سبز و mergeable بودن نسبت به base خود، مستقیماً main-ready نیست و merge نشده است.
- حکم تحویل همچنان **`DELIVERY BLOCKED`** به‌علت نبود بازرسی مستقل شخص ثالث (A12). پذیرش پژوهشی **BLOCKED** است: دادهٔ واقعی دارای provenance و گیت‌های آماری معتبر در دسترس نیستند. اختیار عملیاتی **NONE** است.
- `main` دست‌نخورده است؛ هیچ اتصال بروکر، خواندن حساب، DEMO/LIVE یا سفارش انجام نشده است.

# FINAL_DELIVERY_REPORT — Master Execution Mission

## حکم نهایی (دقیقاً یکی از دو واژهٔ مجاز)

# `DELIVERY BLOCKED`

دلیل یگانهٔ مهندسی: **گیت A12 (بازرسی مستقل شخص ثالث) برآورده نشده** — در این محیط بازرس جداگانه در دسترس نبود و عامل سازنده نمی‌تواند بازرس نهایی خودش باشد. محتوی مهندسی کامل و با تست اثبات شده است؛ با تعیین بازرس مستقل و اجرای چک‌لیست پایین، بدون بازکاری کدی قابل صدور حکم تازه است.

- **A. ENGINEERING DELIVERY:** `DELIVERY BLOCKED` (فقط به‌علت A12)
- **B. RESEARCH / SCIENTIFIC ACCEPTANCE:** `BLOCKED` (بدون تغییر؛ `STATISTICAL_ACCEPTANCE = BLOCKED`)
- **C. OPERATIONAL AUTHORIZATION:** `NONE` — صادر نشد؛ هیچ DEMO/LIVE/اتصالی وجود ندارد.

## پاسخ ۲۱ سؤال (هر ادعا با شاهد)

**۱) وضعیت اولیه چه بود؟** HEAD شروع `1e19f1c` روی PR #45 (CLEAN/MERGEABLE به برنچ پایه‌اش)، PR #44 رأس `49a4624` با وجود CI سبز `BLOCKED` به main، main روی `c667cdb`، ۳۸ PR باز/۸۹ شاخه. درخت: ۱۷۴ تست، پوشش ۸۴٫۷۹٪، پایتون CI روی 3.10/3.12 برخلاف قرارداد 3.11، رانر ML-012 غایب، مرزهای ورودی پر از پذیرش NaN. شاهد: `BASELINE_AUDIT.md` + `BASELINE_STATE.json`.

**۲) چند نقص یافت شد؟** ۲۲ ورودی ثبت (MF-01..MF-22): ۱۹ نقص کد واقعی (۵ High، ۹ Medium، ۵ Low با احتساب MF-19..22)، ۱ بلاکر بیرونی داده (MF-16)، ۱ شکاف مدرکی IDهای ML (MF-17)، ۱ وضعیت اطلاعاتی Guardian/Brain2 (MF-18). شاهد: `FINDINGS_REGISTER.md`.

**۳) چند نقص اصلاح شد؟** هر ۱۹ نقص کد (۱۰۰٪): MF-01..MF-15 + MF-19..MF-22. شاهد: کامیت‌های `ff45cf8`, `ff08e06`, `3e61be7`, `ad867d4`, `e17f2eb`, `5827e88` و ۶۰ تست جدید.

**۴) چند نقص «مستقلانه تأیید» شد؟** شخص ثالث: **۰** (بازرس جدا نبود). Self-audit خصمانهٔ دو دوره: هر ۱۹ اصلاح دوباره پروب شد و ۴ نقص تازه (MF-19..22) یافت و بسته شد. این دو عدد عمداً جدا نگه داشته شده‌اند تا خودتأییدی رخ ندهد. شاهد: `INDEPENDENT_AUDIT_REPORT.md`.

**۵) چه قابلیت‌هایی کامل شد؟** (الف) fail-closed کامل در مرزهای schema/validation/strategies/backtest/stream/costs/fracdiff/meta-labeling/feedback/regime-tree/UI؛ (ب) ورودی واقعی CLI (گارد `__main__` + کنسول اسکریپت)؛ (ج) رانر آزمایش ML-012؛ (د) هم‌ترازی قرارداد Python/CI؛ (ه) pathهای drift؛ (و) اسناد اجرا-محور هم‌تراز. شاهد: `ENGINEERING_COMPLETION_REPORT.md`.

**۶) کدام بخش‌های ML کامل شد؟** کل زنجیرهٔ آزمایش: ingestion امن (schema)، validation کشنده، فیچر علّی (FFD/MA/ATR)، لیبل triple-barrier، split زمانی با purge، استانداردسازی train-only، آموزش لجستیک قطعی، متریک کامل (AUC/Brier/calibration/…)، خروجی JSON+manifest هش‌دار، بازتولید بایتی، گارد پیش‌بینی. شاهد: `ML_COMPLETION_REPORT.md`.
**۷) کدام مدل‌ها واقعاً آموزش/ارزیابی شدند؟** فقط یک کلاس مدل (رگرسیون لجستیک متا-لیبلر، ۴ فیچر) روی فیكسچر مصنوعی ۵۰۰ کندلی — چند پیکربندی در تست‌ها/اسموک. نمونهٔ ثبت‌شده: ‏test ‏n=60، accuracy ‏0.383، F1 ‏0.178، ROC-AUC ‏0.338، Brier ‏0.285 (سیگنالی نیست؛ داده random-walk مصنوعی است و نتیجهٔ منفی صادقانه گزارش شد). هیچ مدل دادهٔ واقعی آموزش ندیده است.

**۸) چه تست‌هایی اجرا شد و نتیجهٔ دقیق؟** روی SHA کد `5827e88`: ‏`python -m pytest` → **234 passed** (fail 0/error 0) در Python 3.11.2/pytest 8.3.4؛ ‏`scripts/quality.py` → PASS، پوشش ۸۵٫۹۴٪. کنترل‌های اسکریپتی (hash-pins/error-ledger/encoding/hygiene/verify-transfer/parity/drift-منطق) همه PASS. شاهد اجرا: `TEST_RESULTS.md`.

**۹) وضعیت CI؟** روی HEAD اسناد `9aac61b`: ‏`test (3.11)` run **51831207295 PASS**، ‏`drift-check` run **51831207283 PASS** (درخت MF-15 باعث اجرای drift روی تغییر کد شد و با ادعای ۲۳۴ تست پاس شد).

**۱۰) نتیجهٔ نصب و smoke؟** venv تازه + ‏`pip install .` → OK؛ کنسول اسکریپت، ‏`python -m` ماژول‌ها، رانر ML، ‏`quick_run.py` و UI ‏(`GET /health` زنده) همه OK؛ خطاهای ورودی exit 2 تمیز. smoke ویندوزی NOT_RUN (محیط لینوکسی). شاهد: `INSTALLATION_AND_SMOKE_TEST.md`.

**۱۱) چه چیزهایی باقی ماند؟** (۱) بازرسی مستقل شخص ثالث (A12)؛ (۲) دادهٔ واقعی دارای provenance (MF-16)؛ (۳) انتقال Guardian (O4)؛ (۴) تصمیم‌های O1/O2/O3/O5/O6؛ (۵) باقی‌ماندهٔ تاریخی F-04 (tamper هم‌زمان) تا O1/O2. هیچ نقص کد بازی در این درخت نمانده است.

**۱۲) کدام‌ها در انتظار تصمیم مالک‌اند؟** O1 (re-pin گیت‌ها، پیش‌نویس DEC-2026-033)، O2 (re-pin پرereg، DEC-2026-034)، O3 (پذیرش آماری)، O4 (انتقال Guardian)، O5 (فضای جست‌وجوی آینده)، O6 (بازنویسی تاریخچه). جزئیات گزینه/عواقب: `BLOCKERS_AND_OWNER_DECISIONS.md` + `OWNER_DECISION_DRAFTS.md` قبلی. هیچ‌کدام به‌نیابت تصمیم گرفته نشدند.

**۱۳) محدودیت داده/سرویس بیرونی چیست؟** شبکه/سرویس لازم نیست (stdlib-only). دادهٔ واقعی بازار در مخزن نیست؛ بدون تحویل فایل provenance‌دار از سوی مالک، هر ادعای real-data (از جمله اعتبارسنجی ML روی بازار) BLOCKED است. تایم‌زون UNVERIFIED.

**۱۴) تأیید بازرس مستقل وجود دارد؟** نه — صریحاً: انجام نشده چون در محیط ممکن نبود. چک‌لیست بستن گیت برای بازرس آینده: روی HEAD نهایی سوئیت + ‏`sha256sum -c` + تکرار پروب‌های `INDEPENDENT_AUDIT_REPORT.md` + بازبینی diff ‏`1e19f1c..HEAD`.

**۱۵) تحویل مهندسی؟** `DELIVERY BLOCKED` — منحصراً به‌علت سؤال ۱۴. همهٔ گیت‌های دیگر (A1-A11, A13, A14) پاس‌اند. (`ACCEPTANCE_MATRIX.md`)

**۱۶) پذیرش پژوهشی/علمی؟** `BLOCKED` — DSR مردود (0.0071<0.95)، PBO تحت M=1 نامعتبر، N=23/M=1، پرereg پس از اجرا؛ DEC-2026-031/032 دست‌نخورده.

**۱۷) مجوز عملیاتی؟** `NONE`. اجرای واقعی/نمایشی وجود ندارد و مجاز هم نشد؛ اختیار اجرای ML برابر NONE است.

**۱۸) SHA نهایی؟** کد و تست‌ها: `5827e88f73bf3bfb8f689a634d43e25e74eb6b64`. اسناد شواهد: `9aac61b24d9cdcc3e9147346100105b814d51dab` (CI سبز روی همین). این گزارش و مانیفست در کامیت بعدی (فقط اسناد) قرار می‌گیرند و HEAD نهایی همان کامیت است — هیچ تغییر کدی پس از `5827e88` نیست.

**۱۹) PR/شاخهٔ نهایی؟** PR #45 روی `arena/10bc6d84-ketabkhane-ai-xauusd` → پایهٔ `arena/32cb9841-ketabkhane-ai-xauusd` @`49a4624`؛ وضعیت MERGEABLE/CLEAN؛ روی main هیچ تغییر مستقیمی نیست و merge انجام نشد. PR #44 همچنان `BLOCKED` به main (علت پنهان GitHub).

**۲۰) محل دقیق شواهد؟** پوشهٔ `ایجنت/xauusd-guardian/evidence/final-delivery-20261225/` (۱۷ مصنوع استاندارد) + کامیت‌های فهرست‌شده در سؤال ۳ + کامنت تحویل روی PR #45. مانیفست هش: `ARTIFACT_MANIFEST.sha256` (با ‏`sha256sum -c` قابل بازبینی).

**۲۱) چه چیزی انجام نشد و هرگز ادعا نمی‌شود؟** merge به main؛ تغییر هر DEC/پین/پرereg/آستانه؛ اتصال بروکر یا معامله؛ ادعای عملکرد ML روی بازار واقعی؛ ادعای Phase 5/6 Guardian در main؛ سبزشدن تست با حذف assertion. تایم‌زون و دادهٔ واقعی همچنان UNVERIFIED/BLOCKED اعلام می‌شوند.

## بازبینی نهایی ممیزی (قبل از تحویل)
- هر ۱۹ اصلاح MF با تست رگرسیون و اجرای کامل سوئیت (۲۳۴) تأیید شد؛ فازی ۲۰۰ جهش + پروب‌های UI/CLI/probeهای خصمانه بدون یافتهٔ باز جدید (به‌جز MF-22 که در همان دور بسته شد).
- مانیفست با ‏`sha256sum -c` روی فایل‌های کامیت‌شده بازبینی می‌شود (در کامنت PR تأیید می‌گردد).
- هیچ عبارت مبهمی («تقریباً کامل» و مانند آن) در احکام این گزارش به‌کار نرفته است.
