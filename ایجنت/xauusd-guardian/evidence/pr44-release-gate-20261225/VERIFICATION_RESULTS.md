# VERIFICATION RESULTS — PR #44 Mission 2

## شناسنامه و محیط

| مورد | مقدار |
|---|---|
| SHA پایگاه (PR44 HEAD) | `b52126ab81247a24fbb0ac7c26a0ca36d716bdf4` |
| SHA اصلاحات فنی (تست نهایی) | `684cd4402f218e93c002af6ecd1cebdf58c8fe64` |
| Python محلی | 3.11.2 (venv موقت `/tmp/venv-pr44` خارج از مخزن) |
| pytest | ‏`8.3.4` (دقیقاً پین CI) — فقط در venv موقت نصب شد؛ وابستگی مخزن تغییر نکرد (`dependencies = []`) |
| GitHub CI روی `b52126a` | `drift-check` PASS (run ‏`51825042331`)، `test (3.10)` و `test (3.12)` PASS (run ‏`51825042341`) |
| SHA فنی Mission 3 | `8ca7ce49125cdbedf9a8ac1f6bb4224a63141034` |
| GitHub CI روی Mission 3 | test ‏3.10/3.12 ‏PASS (run ‏`51828976951`)، drift-check ‏PASS (run ‏`51828976969`)؛ PR #45 ‏MERGEABLE/CLEAN |
| تاریخ اجرا | 2026-12-25 |

هر فرمانی که پایین آمده روی SHA ذکرشده اجرا شده و کد خروجش همان موقع ثبت شده است.

## نتایج روی پایگاه `b52126a…` (قبل از اصلاحات این تحویل)

| فرمان | خروجی کلیدی | خروج |
|---|---|---|
| `pytest --co -q` (جمع ستونی) | ‏`total_collected= 165` (برابر ادعای اسناد ۱۶۵) | 0 |
| `pytest -q` | ‏165 passed | 0 |
| `scripts/quality.py` | ‎84.79%‎، آستانه ‎80%‎، ‏`tests: 165, failures: 0` → `QUALITY_GATE: PASS` | 0 |
| `scripts/check_hash_pins.py` | ‏3 BLOCKED، ‏2 پین ناهمخوان، ‏0 VERIFIED → PASS نسبت به known-state ثبت‌شده | 0 |
| `scripts/hash_provenance.py` | ‏`26413711… -> (validation/gates.yaml, d9d7914 CRLF)`؛ ‏`0bfb71eb… -> (gap_sensitivity.md, 6760549 CRLF)` | 0 |
| `scripts/check_error_ledger.py` | ‏`PASS (17 records, 10 fixed, 7 open)` | 0 |
| `scripts/check_encoding.py` / `check_repo_hygiene.py` / `verify_transfer.py` | ‏mojibake ‎0‎؛ ‏169 tracked ‎0‎ تخلف؛ ‎14‎ فایل ‎0‎ شکست | 0 |
| `check_parity.py --csv tests/fixtures/synthetic_500.csv` | ‏`PARITY PASS` (18=18 معامله) | 0 |

## نتایج روی `684cd44…` (بعد از اصلاحات؛ درخت کاری تمیز = همین SHA)

| فرمان | خروجی کلیدی | خروج |
|---|---|---|
| `pytest --co -q` | ‏`total_collected= 170` | 0 |
| `pytest -q` | ‏170 passed (شامل ‎19‎ تست `test_hash_pins.py` و ‎7‎ تست `test_error_ledger.py`) | 0 |
| `scripts/quality.py` | ‎84.79%‎، ‏`tests: 170, failures: 0, errors: 0` → `QUALITY_GATE: PASS`؛ `docs/evidence/coverage.md` بازتولید شد | 0 |
| `scripts/check_hash_pins.py` | ‏`matches=n/a(no-pin)` برای ورودی بدون پین؛ ‏2 ‏`matches=NO`؛ PASS نسبت به known-state | 0 |
| `scripts/hash_gates.py` (پیش‌فرض) | ‏`config_hash 4d268cf5… canonical config/gates.yaml` + ‏`WARNING pin file holds 26413711… != canonical … (ERR-0011)`؛ هیچ فایلی نوشته نشد | 0 |
| `decision_exists` | ‏`DEC-2026-026 → False`؛ ‏`DEC-2026-031 → True` | — |
| `scripts/check_error_ledger.py` | ‏`PASS (18 records, 11 fixed, 7 open)` (ERR-0018 افزوده-tool) | 0 |
| encoding / hygiene / transfer / parity | عین پایگاه (همه سبز) | 0 |
| اعتبارسنجی YAML هر دو workflow (pyyaml فقط در venv موقت) | ‏هر دو `YAML OK` | 0 |

فهرست فایل‌های تغییرکرده در `684cd44…` نسبت به `b52126a…` (۱۰ فایل):
`.github/workflows/ci.yml`، `.github/workflows/gov-drift.yml`، `AI_MEMORY/01_STATE.md`،
`docs/AI_HANDOFF.md`، `docs/CURRENT_STATE.md`، `docs/errors.jsonl` (+۱ رکورد ERR-0018)،
`docs/evidence/coverage.md` (بازتولید ابزار)، `scripts/check_hash_pins.py`،
`scripts/hash_gates.py`، `tests/test_hash_pins.py`. **هیچ پین/سایدکار/DEC/بلابی عوض نشد.**

## آزمایش‌های منفی CLI (کپی موقت در `/tmp`، با `--root`)

دستور: `python3 scripts/check_hash_pins.py --root <copy>` روی کپی فایل‌های تحت کنترل.

### قبل از اصلاح (S روی `b52126a`)

| سناریو | نتیجه | خروج |
|---|---|---|
| S0 کپی سالم | PASS known-state + (نقص F-05: ‏`matches=yes` برای بدون‌پین) | 0 |
| S1 پین گیت‌ها خراب شد (`111…`) | ‏FAIL: `pin changed since registration (now 1111111111111111, registered 26413711fe144ca3)` | 1 |
| S2 ‏canonical دست‌کاری شد | ‏FAIL: `canonical changed since registration (now 61dd4ada…, registered 4d268cf5…)` | 1 |
| S3 سایدکار prereg حذف شد | ‏FAIL: `expected file missing` + `pin file missing` (+ نقص F-05: ‏`matches=yes`) | 1 |
| S4 ‏prereg با CRLF بازنویسی شد | ‏FAIL: `contains CR bytes` + `changed since registration` (هش CRLF در یادداشت ‎matches=yes‎ نشان داده شد ولی گیت FAIL داد) | 1 |
| S5 مانیفست+canonical با هم دست‌کاری شدند | ‏PASS (خروج ۰) — یافتهٔ باقیماندهٔ F-04 | 0 |

### بعد از اصلاح (R روی `684cd44`)

| سناریو | نتیجه | خروج |
|---|---|---|
| R0 کپی سالم | ‏PASS با `matches=n/a(no-pin)` و دو `matches=NO` | 0 |
| R1 پین خراب | ‏FAIL `pin changed since registration` | 1 |
| R2 سایدکار حذف | ‏FAIL با `matches=MISSING` (دیگر `yes` کاذب نیست) | 1 |
| R3 مانیفست+canonical با هم | ‏PASS — خروج ۰ (F-04 همچنان باز؛ لنگر در O1/O2) | 0 |

## بازمحاسبهٔ مستقل هش‌ها (Git blob خام)

اسکریپت مستقل (خارج از ابزارهای مخزن) روی blobهای ‏`11745bd, d9d7914, 217facf, 1dad958, 6760549`
و HEAD اجرا شد؛ همهٔ ارقام جدول بخش ۲ `FINAL_RELEASE_AUDIT.md` بازتولید شدند، از جمله:

```text
11745bd validation/gates.yaml      raw=b1ef4e34…f1db2  crlf=4e8172c8…
d9d7914 validation/gates.yaml      raw=98fb556b…fd57   crlf=26413711…a264  == پین فعلی
217facf validation+config gates    raw=4d268cf5…2861  crlf=bd99e2c0…
1dad958 validation/gates.yaml      raw=bd0ea0c5…de3e   (stub DEPRECATED)
6760549+HEAD gap_sensitivity.md    raw=68b25651…43bd   crlf=0bfb71eb…f77    == سایدکار فعلی
```

## ادغام ممیزی موازی (`49a4624…`)

- کامیت موازی روی شاخهٔ هدف (2026-12-25 ‏17:56Z) با حکم یکسان `BLOCKED_PENDING_OWNER_DECISION`
  و نگاشت فرنزیک یکسان (`HASH_PROVENANCE.json` آن با بازمحاسبهٔ مستقل این سند مطابق است) ادغام شد.
- آزمایش‌های منفی آن ممیزی (کپی git-archive: افزودن ۱ بایت به canonical → خروج ۱؛ صفرکردن
  سایدکار → خروج ۱) با S1/S2 این سند هم‌جهت است.
- تغییر `scripts/hash_provenance.py` در آن کامیت (`capture_output=True` برای پروب `cat-file -e`)
  پذیرفته شد؛ خروجی ابزار پس از ادغام عیناً همان دو نگاشت را می‌دهد (بازاجرا: خروج ۰).
- یافته‌های یکتای آن ممیزی پس از راستی‌آزمایی مستقل (شمارش `is_retroactive`، شمارش خانواده‌ها،
  غیبت فایل داده) به‌صورت F-17…F-22 وارد `FINDINGS_REGISTER.md` شدند. شناسه‌های F آن سند با
  شناسه‌های دفتر یافته‌ها یکی نیستند؛ نگاشت در خود ردیف‌ها ذکر شده است.

## محدودیت‌های این راستی‌آزمایی

- اجرای محلی روی Python 3.11.2 بود؛ ماتریس CI روی 3.10/3.12 روی `b52126a` زنده سبز است و
  روی `684cd44` پس از push توسط GitHub بازاجرا می‌شود (نتیجه‌اش در PR تحویل ثبت می‌شود).
- هیچ فرمان شبکه‌ای/بروکری اجرا نشد؛ هیچ فایل مخزنی به‌جز ۱۰ فایل بالا تغییر نکرد؛
  نصب‌ها فقط در venv موقت خارج از مخزن بودند.
- سناریوهای S5/R3 نشان می‌دهند کنترل داخلی به‌تنهایی در برابر دست‌کاری هم‌زمان
  مانیفست+مرجع مصون نیست (F-04)؛ این محدودیت پنهان نشد و به تصمیم مالک سپرده شد.

## نتایج Mission 3 (روی `8ca7ce4…` و درخت یکپارچه)

| بررسی | روش/فرمان | نتیجه | خروج |
|---|---|---|---|
| وضعیت زندهٔ GitHub | `gh pr view 44/45`، ‏`gh pr checks`، ‏GraphQL ‏reviewThreads، ‏ruleset ‏main | PR44 ‏head ‏`49a4624…` ‏MERGEABLE/BLOCKED + چک‌های سبز؛ PR45 ‏head ‏`8ca7ce4…`، base دقیقاً ‏`49a4624…`، ‏CLEAN؛ صفر review thread؛ ruleset ‏main = ‏deletion + non_fast_forward | — |
| نگهبان تاریخی PR #45 | مقایسهٔ blob شش فایل حساس در base/head + ‏diff ‏`errors.jsonl` | هر ۶ blob یکسان؛ دفتر فقط ‎+ERR-0018‎ | 0 |
| بازشماری F-17/F-19/F-18 | شمارش `a3_experiments.jsonl` و `git ls-files data/` | ‏23/23 ‏false؛ ‏ma‏=۱۹ + ‏ma_filtered‏=۴؛ ‏data فقط `.gitkeep` | 0 |
| آینه‌های agent-log (اسنپ‌شات گاردین) | SHA-256 بلاب هر دو پیشوند روی ‏`1e0c761…` | ۶/۶ فایل، ۰ اختلاف | 0 |
| استخراج O5 | خواندن `strategy_generator.py:12-20`، ‏`strategies.signals`، رکوردهای A3 | ‏SPACE‏=۷ خانواده/۲۴ تاپل؛ قابل اجرا=‏`ma` only؛ N=23، ‏M واقعی=۱ | 0 |
| تست‌های بلاب جدید | `pytest tests/test_git_blob_hashes.py -q` | ۴ passed (روی CI شالو، تست d9d7914 ‏skip) | 0 |
| سوئیت کامل | `pytest -q` + ‏`--co` | ‏**174 collected / 174 passed** | 0 |
| گیت کیفیت | `scripts/quality.py` | ‏`tests: 174, failures: 0`؛ پوشش ‏84.79%‎؛ ‏`coverage.md` بازتولید شد | 0 |
| کنترل‌های CI محلی | ‏hash-pins، ‏error-ledger (۱۸ رکورد)، ‏encoding، ‏hygiene، ‏parity، ‏transfer | همه PASS | 0 |
| CI GitHub روی `8ca7ce4…` | ‏run ‏`51828976951` ‏(test 3.10/3.12) + ‏`51828976969` ‏(drift) | هر سه PASS؛ PR #45 ‏MERGEABLE/CLEAN | 0 |
| مانیفست مصنوع‌ها | بازتولید روی ۸ فایل پوشه + `sha256sum -c` | همه OK | 0 |

اعداد ۱۷۴ و ۸۴٫۷۹٪ از خروجی `pytest --co` و `scripts/quality.py` روی `8ca7ce4…` گرفته شده‌اند
(قانون ۸)؛ ادعاهای اسناد زنده در همان کامیت به ۱۷۴ به‌روز شدند. CI روی کامیت اسناد پایانی
نیز پس از push در PR #45 اجرا می‌شود و نتیجه‌اش در کامنت PR ثبت است.
