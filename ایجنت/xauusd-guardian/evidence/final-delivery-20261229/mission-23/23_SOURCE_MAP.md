# 23_SOURCE_MAP — نقشهٔ منابع متعارف پروژه

## شناسنامه

| مورد | مقدار |
|---|---|
| مأموریت | ۲۳ — CANONICAL SOURCE RECONSTRUCTION AND INTEGRATION READINESS |
| مخزن | `nafeZ1361/ketabkhane-ai-xauusd` |
| شاخهٔ اجرا (تحویل شواهد) | `arena/6b394740-ketabkhane-ai-xauusd` |
| تاریخ | 2026-12-29 |
| محیط | Linux / Python 3.11.2 / بدون `pytest` |
| `EXECUTION_AUTHORIZATION` | `NONE` |
| شاخه/PR ساخته‌شده در این مأموریت | **۰** (ساخت شاخه در این نشست مجاز نیست؛ §۶ برنامه) |

## روش (همه اجرا شده)

1. `git fetch --unshallow --filter=blob:none origin '+refs/heads/*:refs/full/*'` → تاریخچهٔ کامل، **۹۱** شاخه.
2. شمارش درخت هر شاخه (`git ls-tree -r --name-only`) برای موجودی اجزا.
3. محاسبهٔ `merge-base`، `rev-list --left-right --count` و `--is-ancestor` برای شبکهٔ تبار.
4. اجرای واقعی سوئیت‌ها در **worktree موقت git** برای هر snapshot (نه `git archive`؛ دلیل در `23_TEST_EVIDENCE.md` §۳).
5. ادغام آزمایشی واقعی در worktree جدا (detached، بدون شاخه، بدون push) — `verification/TRIAL_MERGE.log`.
6. نقشهٔ سه‌طرفهٔ ۸۲۰ مسیر نسبت به `merge-base` → `23_MERGE_MAP.csv`.

---

## ۱) یافتهٔ ساختاری کلیدی: فاصلهٔ `main` با مبدأ مشترک، فقط یک کامیت است

- `merge-base` بین `main` و **همهٔ** شاخه‌های Guardian = `1dad958`.
- `main` (`c667cdb`) نسبت به `1dad958` فقط **یک** کامیت جلوتر است و محتوای آن دقیقاً یک فایل است:
  `A  ایجنت/xauusd-guardian/PHASE6_PLAN.md`.
- شاخه‌های Guardian از همان `1dad958` بین **۱۰۵۲ تا ۱۰۹۰** کامیت جلوترند.
- شاخه‌های Research همه از `c667cdb` منشعب شده‌اند (۰ عقب، ۳ تا ۴۵ جلو).

**پیامد:** هیچ «تاریخچهٔ موازی بی‌ربط» وجود ندارد؛ ادغام Guardian و Research یک merge معمولی با مبدأ مشترک است، نه ساخت پروژه از صفر.

## ۲) گراف تبار

### ۲.۱ خط Guardian (یک زنجیره + دو سر هم‌نیا)

```
1dad958 (مبدأ مشترک با main)
  └─ … 1052+ commits
      └─ 6ff17b4  work/guardian-indicator-port-phase11-accepted-20261210   2026-12-12 23:57
          └─ c43d2c7  fix/guardian-f01-f06-remediation-20261215            2026-12-17 00:32
              ├─ 71b032d  work/phase12-trusted-attestation-20261217        2026-12-17 01:02   (سر A)
              └─ 19a19fd  fix/guardian-f5-clear-state-failclosed-20261217   2026-12-17 13:01   (سر B)
```

- `work/guardian-phase5-final-closure-20261129` (`1e0c761`) **جد** خط است (ancestor of `19a19fd`).
- سر A و سر B **خواهر** هستند (هیچ‌کدام ancestor دیگری نیست).

### ۲.۲ خط Research

```
c667cdb (main)
  ├─ 903ec73  arena/32cb9841 (PR44)   38 commits   → ancestor of INTEG
  │     └─ 49a4624 … → 5d8060b  arena/10bc6d84 (PR45)   45 commits   ← خط A (شامل ML-012)
  ├─ 093f7a0  arena/5ff2f2d8 (PR46)   3 commits   ← خط B (squash)
  │     └─ (cherry-pick) → 7c4e7b8  integration/pr44-pr46-delivery-20261227   42 commits
  └─ dd44d0e  codex/guardian-ml-education-20261211   1 commit (فقط ML-012 روی main)
```

- `7c4e7b8` **دقیقاً همان SHA** شاخهٔ `integration/mission23-canonical-source-map-20261229` است (alias، بدون کار مستقل).
- PR44 و PR46 **هم‌نیا** هستند (هیچ‌کدام ancestor دیگری نیست) → دو اصلاح موازی برای همان پایه.
- PR45 روی PR44@`49a4624` سوار شده، نه روی سر فعلی PR44 (`903ec73`) → PR45 سر PR44 را ندارد.

## ۳) موجودی اجزا (شمارش واقعی درخت)

| مرجع | SHA | research src py | research test py | guardian src py | guardian test py | کل فایل |
|---|---|---|---|---|---|---|
| `main` | `c667cdb` | 23 | 20 | 0 | 0 | 146 |
| PR44 | `903ec73` | 23 | 30 | 0 | 0 | 177 |
| PR45 | `5d8060b` | **24** | **32** | 0 | 0 | 199 |
| PR46 | `093f7a0` | 24 | 26 | 0 | 0 | 225 |
| INTEG | `7c4e7b8` | 24 | 36 | 0 | 0 | 185 |
| ML-012 (main+1) | `dd44d0e` | 24 | 21 | 0 | 0 | — |
| Guardian f01-f06 | `c43d2c7` | 23 | 20 | 57 | 77 | — |
| **Guardian f5** | **`19a19fd`** | 23 | 20 | **57** | **77** | 484 |
| Guardian trusted | `71b032d` | 23 | 20 | 57 | 78 | 484 |
| Guardian phase5-closure | `1e0c761` | 23 | 20 | 34 | 40 | — |
| PR43 (انتقال) | `d338d4b` | 23 | 21 | 25 | 34 | 290 |
| PR41 (infra) | `34c87fc` | 23 | — | **0** | 0 | — |

**نتیجه:** هیچ شاخه‌ای هر دو دامنه را ندارد. Guardian و Research روی دو درخت جدا رشد کرده‌اند و تنها نقطهٔ اشتراک، `1dad958` است.

## ۴) سه واریانت Guardian — مسئلهٔ «نسخهٔ معتبر» واقعی است

| واریانت | SHA | src py | ویژگی | وضعیت |
|---|---|---|---|---|
| f5-clear-state | `19a19fd` | 57 | تازه‌ترین (2026-12-17 13:01)؛ +۱۹ کامیت روی f01-f06؛ شامل `firewall/kill_switch.py`، `firewall/ipc.py`، `firewall/policy.py`، `firewall/risk.py`، `firewall/supervisor.py`، `firewall/worker*.py`، `audit/trail.py`، `contracts/firewall.py`، `domain/backtest*.py`، ۱۰ اندیکاتور | **پیشنهاد به‌عنوان مبنای Guardian** |
| trusted-attestation | `71b032d` | 57 | +۲ کامیت؛ قرارداد `phase12_attestation_contract.py`؛ **پیاده‌سازی متفاوت `kill_switch.py`** | تصمیم مالک (O-1) |
| PR43 transfer | `d338d4b` | 25 | «انتقال کاهش‌یافته» + ۱۱ اصلاح `R43-03..R43-11` | نیازمند آشتی (O-2) |

### ۴.۱ سر A و سر B: تفاوت واقعی

`git diff 19a19fd 71b032d` → **۸ فایل**، `258 insertions(+), 849 deletions(-)`؛ مهم‌ترین‌ها:

```
M  ایجنت/xauusd-guardian/src/guardian/firewall/kill_switch.py        (243 خط تغییر)
M  ایجنت/xauusd-guardian/tests/unit/test_firewall_kill_switch.py      (205 خط تغییر)
A  ایجنت/xauusd-guardian/scripts/phase12_attestation_contract.py
A  ایجنت/xauusd-guardian/tests/test_phase12_attestation_contract.py
D  docs/validation/F5_FAILCLOSED_REGRESSION_REMEDIATION_20261217.md
D  docs/validation/F5_MASTER_EXECUTION_MISSION_20261217.md
```

یعنی **دو پیاده‌سازی متفاوت از kill-switch** روی دو سر خواهر وجود دارد. انتخاب بین آن‌ها یک تصمیم امنیتی/حاکمیتی است، نه انتخاب فنی خودکار.

### ۴.۲ PR43 یکتا نیست، اما بی‌اثر هم نیست

- ۲۵ ماژول PR43 **همه** در f5 حاضرند (PR43-only = ۰).
- ۱۵ ماژول بایت‌یکسان با f5، **۱۰ ماژول متفاوت**:

```
adapters/mt5_readonly.py              116 +/- 2
application/market_data_service.py     22 +/- 5
application/signal_service.py          38 +/- 75
config/settings.py                      5 +/- 10
contracts/market.py                    37 +/- 5
domain/risk/montecarlo.py               4 +/- 21
domain/risk/sizing.py                  24 +/- 3
domain/strategy/ema_cross.py           40 +/- 7
observability/logging_setup.py         49 +/- 23
storage/market_store.py                36 +/- 85
```

- شاهد اینکه اصلاحات R43 در f5 **کامل نیستند** (پروب کلیدواژه):

| فایل | نشانگر | PR43 | f5 |
|---|---|---|---|
| `application/signal_service.py` | `signal_run|invalidate` | ۱۸ | ۳ |
| `config/settings.py` | `isfinite|isnan|max_lot|timeframe` | ۱ | ۰ |
| `domain/risk/montecarlo.py` | `break_even|zero` | ۱۴ | ۱۲ |
| `storage/market_store.py` | `dedup|batch` | ۱۲ | ۱۲ |
| `domain/risk/sizing.py` | `max_lot|lot_step` | ۲۱ | ۲۱ |

**نتیجه:** اگر f5 را بی‌قید مبنا بگیریم، احتمال از دست رفتن بخشی از اصلاحات `R43-11`/`R43-05`/`R43-07` وجود دارد. آشتی این ۱۰ ماژول پیش‌نیاز پذیرش است (O-2).

## ۵) دو خط Research و یک «ادغام شکسته»

### ۵.۱ نتایج واقعی تست (worktree واقعی، بدون نصب وابستگی)

| مرجع | SHA | تست | نتیجه |
|---|---|---|---|
| PR44 | `903ec73` | ۱۹۸ | ✅ `OK` (exit 0) |
| **PR45** | **`5d8060b`** | **۲۵۵** | ✅ **`OK`** (exit 0) |
| PR46 | `093f7a0` | ۱۵۵ | ✅ `OK` (exit 0) |
| INTEG | `7c4e7b8` | ۲۳۳ | ❌ `FAILED (failures=3, errors=4)` |
| Guardian f5 (تست‌های research ریشه) | `19a19fd` | ۱۲۰ | ✅ `OK` (exit 0) |

### ۵.۲ نقص‌های واقعی INTEG (`7c4e7b8` = `integration/mission23-canonical-source-map-20261229`)

1. **fail-open در schema (شدت بالا)** — `test_non_finite_csv_numbers_are_rejected` شکست می‌خورد:
   `AssertionError: SchemaError not raised` برای `nan` و `inf`.
   آزمون تجربی مستقل (CSV با مقدار غیرمتناهی):

   | snapshot | `nan` | `inf` |
   |---|---|---|
   | PR44 | ACCEPTED | ACCEPTED |
   | **PR45** | **SchemaError** | **SchemaError** |
   | PR46 | SchemaError | SchemaError |
   | **INTEG** | **ACCEPTED** | **ACCEPTED** |
   | Guardian f5 | ACCEPTED | ACCEPTED |

2. **ناسازگاری API** — `tests/test_hash_gates.py` سه خطا: `TypeError: main() got an unexpected keyword argument 'root'`.
3. **ایمپورت شکسته** — `tests/test_quality_tool.py`: `ImportError: cannot import name 'quality_passed' from 'scripts.quality'`.

**تفسیر:** INTEG یک cherry-pick ناهمگون است (تست‌های خط PR46 روی کد خط PR44 بدون سازگارسازی). این شاخه **نباید** مبنای Mission 24 شود، هرچند نامش `mission23-canonical-source-map` است.

### ۵.۳ شکاف تست بین PR45 و INTEG

- INTEG-only: `test_hash_gates`, `test_integrity_regressions`, `test_leakage_and_research_regressions`, `test_ledger_integrity`, `test_quality_tool`, `test_ui_security` (۶ ماژول)
- PR45-only: `test_failclosed_hardening`, `test_ml012_runner` (۲ ماژول)

یعنی PR45 قوی‌ترین خط است اما ۶ ماژول تست ارزشمند INTEG را ندارد — کاندید «گردآوری» (curation) در Mission 24، نه ادغام شاخه.

## ۶) وضعیت ML-012

| مرجع | `src/xauusd_research/ml_engine/runner.py` | `tests/test_ml012_runner.py` |
|---|---|---|
| `main` | ❌ | ❌ |
| `dd44d0e` (main+1) | ✅ | — |
| **PR45 (`5d8060b`)** | ✅ | ✅ |
| PR44 / PR46 / INTEG | ❌ | ❌ |
| همهٔ شاخه‌های Guardian | ❌ | ❌ |

**نتیجه:** تنها خطی که رانر ML-012 و تست آن را با هم دارد، PR45 است.

## ۷) جمع‌بندی نسخه‌های معتبر

| دامنه | نسخهٔ معتبر پیشنهادی | دلیل |
|---|---|---|
| Research | **`5d8060b`** (`arena/10bc6d84`, PR45) | ۲۵۵ تست سبز، ۲۴ ماژول، رانر ML-012، schema fail-closed، `requires-python >=3.11,<3.12` |
| Guardian | **`19a19fd`** (`fix/guardian-f5-clear-state-failclosed-20261217`) | تازه‌ترین و کامل‌ترین سر خط Guardian (۵۷ ماژول src، ۷۷ ماژول تست، kill-switch سخت‌شده) — مشروط به تصمیم O-1 |
| ML-012 | همان PR45 | تنها حامل رانر + تست |
| **مبنای یکپارچهٔ واحد** | **هنوز وجود ندارد** | باید با merge ساخته شود (§`23_INTEGRATION_PLAN.md`)؛ SHA یکتا در این مأموریت ساخته نشد |

نسخه‌های **نامعتبر/خطرناک** برای مبنا: `7c4e7b8` (INTEG شکسته و alias `mission23-canonical-source-map`)، `d338d4b` (انتقال کاهش‌یافتهٔ ۲۵ ماژول)، `1e0c761` (نسخهٔ قدیمی‌تر Guardian).
