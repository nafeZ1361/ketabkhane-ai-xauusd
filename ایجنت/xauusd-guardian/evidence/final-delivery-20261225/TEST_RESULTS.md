## به‌روزرسانی مرجع نهایی پس از اصلاحات ML و اجرای CI (2026-12-25)

این بخش مرجع جاری است و اعداد اجرای تاریخی پایین‌تر را برای وضعیت HEAD فعلی supersede می‌کند.

- SHA کد: `4a4bb2f27779c4797ae23b8eac0590ed5c2bdf3b`
- Linux / Python 3.11.18: `249 passed, 1 skipped, 0 failed`؛ run `51839189057` PASS.
- Windows / Python 3.11.9: `248 passed, 2 skipped, 0 failed`؛ job `160265745407` PASS.
- `scripts/quality.py`: **250 tests collected**, 0 failure، 0 error؛ پوشش **87.99%**؛ `QUALITY_GATE: PASS`. UI server coverage: 127/260 (48.85%), up from 58/260 (22.31%); ERR-0016 remains OPEN below 50%.
- `drift-check` run `51839189046` PASS؛ docs claim و pytest collection هر دو 250 هستند.
- Encoding، repository hygiene، legacy transfer، batch/stream parity، error ledger و hash-pin gates همگی در همان اجرای CI موفق شدند.
- یک تست در pytest با وضعیت skipped گزارش شد؛ شمارش کیفیت 250 مورد را پوشش می‌دهد. این skip را به‌عنوان PASS مستقل یا اجرای Windows تلقی نکنید.
- Windows hosted runner با Python 3.11.9 PASS است؛ اجرای محلی Windows 10 Pro 19045 با `C:\Python311\python.exe` همچنان NOT_RUN است.

# TEST_RESULTS — شواهد اجرای تست (Master Execution Mission)

همهٔ اعداد از خروجی واقعی ابزار در این نشست. اجرای مرجع روی SHA کد `5827e88f73bf3bfb8f689a634d43e25e74eb6b64` (پس از آن فقط اسناد شواهد اضافه شده‌اند؛ مجموعهٔ تست عوض نشده — اجرای تأییدی نهایی روی HEAD پایانی در `FINAL_DELIVERY_REPORT.md` ثبت می‌شود).

## اجرای مرجع (ثبت‌شده)

| مورد | مقدار دقیق |
|---|---|
| زمان (UTC) | ‏2026-12-25T18:42:12Z ← 18:42:43Z |
| دستور | `/tmp/venv-pr44/bin/python -m pytest` (از ریشهٔ مخزن؛ `pytest.ini` مسیر `src` را می‌دهد) |
| محیط | Linux sandbox، Python 3.11.2، pytest 8.3.4 (تنها وابستگی تستی، مطابق CI) |
| نتیجه | **`234 passed in 10.82s`**، exit 0، ‏fail=0، error=0، skip=0 (هیچ skipای در خروجی ثبت نشده و هیچ تست جدیدی skip نشده) |
| quality gate | `python scripts/quality.py` → `tests: 234, failures: 0, errors: 0`، پوشش خطی کل بسته **85.94%** (آستانه 80%)، `QUALITY_GATE: PASS` |

توزیع رشد تست در این مأموریت: ‏۱۷۴ (شروع) → ۲۰۷ (hardening) → ۲۰۸ (+CLI entry) → ۲۱۲ (+UI) → ۲۲۸ (+ML-012 شانزده‌تایی) → ۲۳۲ (+audit r1 چهارتایی) → **۲۳۴** (+audit r2 دوتایی).

## پوشش دسته‌ای (فایل‌های افزوده‌شده در این مأموریت و سوئیت قبلی)
- `tests/test_failclosed_hardening.py` — ۳۹ تست: مرزهای NaN/Inf/نوع/خالی/حجم منفی/پروفایل/استریم/UV خروجی UI‌محور ML.
- `tests/test_ml012_runner.py` — ۱۶ تست: سه نقص ML-012 + purge + reproducibility بایتی + overwrite-refusal + fail-closed تک‌کلاسه/ناکافی.
- `tests/test_cli.py` — ۷ تست (شامل subprocess واقعی ‏`python -m xauusd_research.cli`).
- `tests/test_ui_hardening.py` — قبلی + ۴ تست type-strictness روی HTTP واقعی.
- بقیهٔ سوئیت قبلی (schema/timezone/validation/hash-pins/git-blob/parity/backtest/stream/strategies/costs/meta/feedback/regime-tree/indicators/ui/splits/error-ledger/encoding…) بدون حذف assertion اجرا شدند. تنها تغییر رفتار تست قدیمی: `test_stream.test_empty_stream` به قرارداد fail-closed جدید تبدیل شد (MF-08) چون خودش رفتار معیوب را encode کرده بود — حذف یا skip نشد.

## تست‌های منفی/مرزی کلیدی (اثبات ردکردن ورودی نامعتبر)
قرارداد CSV با NaN/Inf، بایت غیر UTF-8 (و فازی ۲۰۰ جهش: فقط ۱ بارگذاری بی‌ضرر، ۷۲ ‏`SchemaError`، ۱۲۷ تبدیل‌شده به `SchemaError` پس از اصلاح)، پروفایل با NaN/رشته/bool/`lot_step<=0`/`lots>max_lot`، ایندکس منفی متا-لیبلینگ، `fast>=slow`، بک‌تست خالی، فیچر NaN در رژيم‌تری (→`CASH_LOCKOUT`)، کانفیگ رانر با کلید غلط/رشته/NaN، split تک‌کلاسه، دستکاری پین‌ها (Mission 2/3: exit 1 در همهٔ حالت‌ها جز باقی‌ماندهٔ مستند F-04).

## کنترل‌های اسکریپتی روی همان SHA (همه exit 0)
`check_hash_pins` PASS · `check_error_ledger` PASS · `check_encoding` PASS · `check_repo_hygiene` PASS · `verify_transfer` PASS · `check_parity --csv tests/fixtures/synthetic_500.csv` PASS (batch/stream ۱۸ معامله، متریک و معاملات یکسان) · منطق gov-drift محلی: **PASS** (۲۳۴ در ادعاهای اسناد حاضر است).

## موارد NOT_RUN (صادقانه)
- تست روی Windows/Python311 واقعی (`C:\Python311\python.exe`): این سندباکس لینوکسی است → **NOT_RUN**؛ شواهد معادل: Python 3.11.2 لینوکسی + CI ‏3.11.
- سناریوهای Guardian-اختصاصی (marker/ledger/state): کد Guardian در این درخت نیست → **NOT_RUN** (رجوع به `GUARDIAN_SECURITY_REPORT.md`).
- هیچ نتیجه‌ای «با حذف assertion/کم‌کردن پوشش/skip توجیه‌ناپذیر» سبز نشده است؛ پوشش ۸۴٫۷۹٪→۸۵٫۹۴٪ افزایشی است.
