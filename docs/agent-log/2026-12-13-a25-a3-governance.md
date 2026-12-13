# ۲۰۲۶-۱۲-۱۳ — لایهٔ آماری A2.5، تکمیل A3 (گزارش + پیش‌ثبت)، حاکمیت و CI

- ROLE: Developer · ACTOR: Arena agent (حساب nafeZ1361)
- SCOPE: اولویت‌های اعلام‌شدهٔ مالک: (۱) merge پریس #38، (۲) A2.5 → A3 → LESSON → بج‌های CI، (۳) PR بدون انتظار + خلاصه. خارج از دامنه: تغییر charter، نصب هر dependency جدید، اجرای گرید روی دادهٔ مصنوعی (توهم‌زاست).
- BASE: HEAD `65c9269` · worktree در پایان کار: همهٔ تغییرات کامیت‌شده در ۳ کامیت زیر
- TESTS: `pytest` ریشه → **150 passed**؛ `pytest` ایجنت → **379 passed**؛ `scripts/check_doc_drift.py` → exit 0؛ `scripts/check_encoding.py` → 0 mojibake؛ `scripts/quality.py` → `QUALITY_GATE: PASS` (95.78%)؛ `compileall` → OK
- VERDICT: PASS
- LESSON: هر اجرای suite پیش از این ۱۰ سطر به `docs/evidence/a4_ledger.jsonl` می‌نوشت و شواهد committed را آلوده می‌کرد (دو بار رخ داد). ریشه: `generate_and_evaluate` مسیر ledger را پارامتر نداشت و به `validation.ledger.PATH` (همان فایل شواهد) می‌نوشت. اقدام پیشگیرانه: پارامتر `ledger_path` + تست‌ها روی tmp. قاعدهٔ جدید: هر API که در مسیر `evidence/` می‌نویسد باید مسیر را صریحاً دریافت کند.
- EVIDENCE: `docs/evidence/a3_grid_report.md`، `validation/gates.sha256` (`4d268cf5…`)، `validation/prereg/a3_grid_rerun.md`
- REMAINING: merge پریس جدید پس از تنظیم bypass توسط مالک (پایین)؛ `ISSUE-2026-0017` (داده).

---

## ۱. پریس #38 — merge

- PR #38 (بازیابی پروژهٔ تودهٔ `ایجنت/xauusd-guardian` + رفع کامل بازبینی W1) ساخته و CI آن **کاملاً سبز** شد (test py3.10/3.12 + drift-check + guardian-ci ویندوز) و با مجوز مالک merge شد — **اما با دیوار ruleset**: «تأیید توسط کسی غیر از آخرین pusher» + مخزن تک‌نفره بدون bypass. توکن اتصال GitHub در این سند `administration` ندارد (403). **اقدام لازم مالک (۳۰ ثانیه):** Settings → Rules → `protect-main` → Edit → Bypass list → افزودن `Repository role: Admin` با `bypass_mode: Pull requests` → Save. (پس از آن همهٔ mergeها با اختیار اعطایی انجام می‌شود؛ حذف شاخه و force-push همچنان ممنوع می‌ماند.)

## ۲. A2.5 — لایهٔ اعتبارسنجی آماری (DEC-2026-033)

- ساخته شد: `validation/stats.py` — **فقط کتابخانهٔ استاندارد**:
  - `psr` / `dsr` / `expected_max_sharpe` (Bailey & López de Prado 2014؛ Φ و Φ⁻¹ داخلی با دقت 1e-9)؛
  - `pbo_cscv` (Bailey et al. 2017: بلوک‌های C(S,S/2)، rank میانگین‌شده، λ≤0) با جمع‌بندی per-block برای سرعت خالص پایتون؛
  - `moving_block_bootstrap_ci` (بلوک ۶۰، alpha 0.05 مطابق `config/gates.yaml`) + `intervals_overlap` برای قاعدهٔ قفل‌شدهٔ DEC-2026-027؛
  - پارسر محدودِ `config/gates.yaml` + `gates_report` با معنای fail-closed: دو وضعیتِ آستانه‌ای با رد شدنِ آستانه خودکار فعال می‌شوند؛ `DEFERRED*` هرگز.
- `slope` جانبی CSCV **عمداً حذف شد** (ارتباط ساختاری معکوس IS/OOS در اسپلیت‌های مکمل → عدد گمراه‌کننده؛ بدون مرجع قفل‌شده گزارش نمی‌شود).
- ۳۰ آزمون `AT-STAT-07` (`tests/test_at_stats.py`) — از جمله golden value فرمول PSR با بازمحاسبهٔ مستقل، مثال‌های کارشدهٔ E[max]، خاصیتِ «DSR با زیاد شدن N کم می‌شود»، PBO دقیق در حالت سلطه (0.0) و C(8,4)=70، بوت‌استرپ قطعی با seed.
- اصلاح `scripts/hash_gates.py`: هنوز stub قدیمی (`validation/gates.yaml`) را هش می‌کرد → به `config/gates.yaml`؛ پین بازمحاسبه: `config_hash = 4d268cf57f24f3cf615407ca226a5637c563fe98d978889a2a58849f06e28761`.
- باگ‌های یافت‌شده در حین تست‌گذاری خودِ کد: (۱) `psr` میانگین را به‌جای SR برمی‌گرداند؛ (۲) پارسر `version: 1` سطح‌بالا را رد می‌کرد؛ (۳) SR صفر-ولانسیل برای بلوک‌های روندِ ثابت → ±inf (درست) برای انتخاب CSCV. همه اصلاح و تست شدند.

## ۳. A3 — گزارش و پیش‌ثبت (بدون داده‌سازی مصنوعی)

- **گزارش** `docs/evidence/a3_grid_report.md`: جدول کامل ۲۳ ترکیب از شواهد موجود، آمار DSR=0.0071 (FAIL) و PBO=0.7286 (غیرفعال، M=1)، سه انحراف ثبت‌شده (پیش‌ثبتِ پس‌از-اجرا، نبود breakout، M=1)، چک‌لیست معیارهای خروج A3_SCOPE.
- **پیش‌ثبت قفل‌شده** `validation/prereg/a3_grid_rerun.md`: ۱۹ ترکیب MA + ۹ ترکیب Donchian breakout (خانوادهٔ دوم)، انضباط OOS با `walk_forward(train=24000, test=12000, step=12000, purge=500, embargo=240)`، الزام ذخیرهٔ سری بازدهی T×N برای PBO، ممنوعیت تغییر پس از نتیجه. **اجرا ممنوع تا هش داده ثبت شود.**
- **مانع واقعی**: دادهٔ بازار (`sample_300k.tsv` / `XAUUSD_M1_*.csv`) در هیچ‌کجای سیستم نیست → `ISSUE-2026-0017` (BLOCKED). دادهٔ مصنوعی شاهدِ بازار نیست؛ تولید نشد.

## ۴. LESSON در agent-log + بج‌های CI

- `docs/agent-log/README.md` (+ آینهٔ بایت‌به‌بایت `ایجنت/agent-log/README.md`): سطر «درس از خطا» در جدول الزامات، خط `LESSON:` در الگو، و قاعدهٔ سختِ «هر BLOCK بدون LESSON ثبت نمی‌شود».
- README ریشه: سه بج CI (test-gate، drift-guardian، guardian-ci).

## ۵. باگ شواهد (کشف‌شده در همین جلسه)

- هر اجرای suite ده سطر به `a4_ledger.jsonl` می‌نوشت → بازنویسیِ خودکارِ شواهد committed. اصلاح: `generate_and_evaluate(..., ledger_path=...)` + تست‌ها روی tmp؛ پس از اصلاح، اجرای کامل suite شواهد را دست نزد (تأییدشده با `git diff` خالی).

## فهرست فایل‌های تغییریافته (این جلسه)

| فایل | تغییر |
|---|---|
| `validation/stats.py` | جدید — لایهٔ آماری A2.5 |
| `tests/test_at_stats.py` | جدید — ۳۰ تست AT-STAT-07 |
| `scripts/hash_gates.py` | اشاره به `config/gates.yaml` |
| `validation/gates.sha256` | پین جدید `4d268cf5…` |
| `src/xauusd_research/strategy_generator.py` | پارامتر `ledger_path` |
| `tests/test_a4_pipeline.py` | ledger موقت در تست‌ها |
| `docs/evidence/a3_grid_report.md` | جدید — گزارش A3 |
| `validation/prereg/a3_grid_rerun.md` | جدید — پیش‌ثبت قفل‌شده |
| `docs/OPEN_ISSUES.md` | `ISSUE-2026-0017` |
| `docs/DECISION_LOG.md` | `DEC-2026-033` |
| `docs/CURRENT_STATE.md` / `AI_MEMORY/01_STATE.md` | شمارش ۱۵۰ + بولت‌های امروز |
| `docs/agent-log/README.md` + `ایجنت/agent-log/README.md` | LESSON |
| `README.md` | بج‌های CI |
