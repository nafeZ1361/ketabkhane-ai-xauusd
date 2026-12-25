## به‌روزرسانی مرجع ML پس از hardening (2026-12-25)

مرجع کد: `8d87637da85862f23f3f002782e4c8ce4693bbad`. این بخش، ادعاهای وضعیت فعلی در ادامهٔ سند را تکمیل و هر عدد قدیمی را supersede می‌کند.

- ML-012 اکنون ورودی falsey نامعتبر را رد می‌کند؛ فقط `None` به معنی استفاده از تنظیمات پیش‌فرض است.
- انتشار result/model/manifest در یک پوشهٔ staging انجام و کل پوشه با یک rename اتمیک منتشر می‌شود؛ خروجی غیرخالی overwrite نمی‌شود. تست fault-injection شکست انتشار و حفظ پوشهٔ قبلی را پوشش می‌دهد.
- `load_model` و `predict_model` اضافه شده‌اند: schema و feature order بررسی می‌شود، SHA-256 مدل بازبینی می‌شود، scaler آموزش فقط روی train اعمال می‌شود و ردیف‌های غیرمتناهی/بدشکل رد می‌شوند. خروجی فقط احتمال است و `execution_authority: NONE` باقی می‌ماند.
- تست‌های `test_ml012_runner.py`: **۲۲ تست**؛ شامل falsey config، بارگذاری/پیش‌بینی، تشخیص دستکاری مدل، ردیف نامعتبر و انتشار اتمیک.
- Regime engine در warmup ناکافی دیگر به‌صورت پیش‌فرض `ALLOW_RANGE` نمی‌دهد؛ دادهٔ ناکافی به `CASH_LOCKOUT` منتهی می‌شود. محاسبهٔ volatility ratio از True Range با لحاظ gap استفاده می‌کند.
- RegimeDecisionEngine یک **طبقه‌بند قاعده‌محور با آستانه‌های ثابت** است، نه مدل ML آموزش‌دیده و آستانه‌ها empirically calibrated نیستند. FeedbackLoop نیز heuristic diagnostics/adaptation است، نه retraining یا online learning.
- نتیجهٔ CI روی Python 3.11.18: 243 passed، 1 skipped؛ quality gate: 244 tests، صفر failure/error، coverage 85.43%. تغییر UI اخیر کد ML را تغییر نداد.

**حد ML:** این اصلاحات ML-012 را از نظر مهندسی محکم‌تر می‌کند، اما تکمیل کل ML یا پذیرش علمی نیست. فقط Logistic Regression با چهار feature روی fixture مصنوعی وجود دارد؛ دادهٔ واقعی provenance‌دار، هزینه/اسپرد/اسلیپیج در labelها، ارزیابی OOS معتبر و اثبات generalization موجود نیست. نگاشت شناسه‌های ML-007/009/010/011 همچنان UNVERIFIED است. هیچ خروجی ML سیگنال قابل معامله نیست.

# ML_COMPLETION_REPORT — ML-012 و موجودی ML

## حکم کلی ML
پایپ‌لاین ML (داده → فیچر علّی → لیبل triple-barrier → split زمانی purge‌شده → مدل → متریک → JSON+manifest) **به‌صورت کامل و قابل بازتولید اجرا و اثبات شد** — اما فقط روی دادهٔ مصنوعی داخل مخزن. هیچ مدل «آموزش‌دیده روی دادهٔ واقعی» وجود ندارد و هیچ ادعای عملکردی مطرح نیست. دادهٔ واقعی (`sample_300k.tsv` و sqlite اصلاح‌شده) در هیچ شاخه‌ای نیست (MF-16، `BLOCKED_EXTERNAL_DEPENDENCY`).

## ML-012 (MF-13): از نقص ثبت‌شده تا تحویل اثبات‌شده
پلن PR43 §8 سه نقص را ثبت کرده بود. در هیچ شاخه‌ای رانری وجود نداشت؛ رانر در مسیر استاندارد موجود ساخته شد: `src/xauusd_research/ml_engine/runner.py`.

| نقص پلن | اصلاح با طراحی | تست (`tests/test_ml012_runner.py`، ۱۶ تست) | شاهد اجرا |
|---|---|---|---|
| configuration-key error | اسکیمای کلید بسته (`_CONFIG_SCHEMA`)؛ اعتبارسنجی کامل **قبل** از خواندن داده؛ کلید ناشناخته/غلط‌املایی با نام خودش reject می‌شود | `test_unknown_key_rejected_and_named` | — |
| string/numeric comparison | مقادیر عددی کانفیگ باید number واقعی باشند: `str` صریحاً reject، `bool` reject، NaN/Inf reject، float برای کلید int reject؛ مقایسه‌ها فقط روی عدد معتبر | `test_string_number_rejected`, `test_bool_rejected`, `test_nan_rejected`, `test_float_for_int_key_rejected`, `test_string_number_in_config_file_rejected` | — |
| missing final JSON/manifest | خروجی همیشگی: `ml012_result.json` + `ml012_model.json` (JSON سخت‌گیر) + `ml012_manifest.json` (SHA-256 ورودی/خروجی/کانفیگ)؛ overwrite ممنوع؛ شکست = هیچ خروجی قابل ادعا | `test_full_run_writes_verifiable_evidence`, `test_overwrite_refused`, `test_rerun_is_byte_identical` | اجرای زنده پایین |

### مشخصات پایپ‌لاین
- **فیچرها (علّی، فقط گذشته):** fracdiff(FFD) ‏`close`، فاصلهٔ MA سریع/کند نسبت به close، مومنتوم ATR-نرمال‌شده، نسبت رنج اخیر به ATR. فیچر غیرمتناهی → خطای صریح (نه skip بی‌صدا).
- **لیبل:** triple-barrier موجود (`meta_labeling`) با اجرای next-bar و فرض محافظه‌کارانهٔ stop-first.
- **Split:** زمانی ۶۰/۲۰/۲۰ روی رویدادها + **purge**: رویداد train که پنجرهٔ لیبلش به بازهٔ val می‌رسد (و val→test) حذف می‌شود؛ شمارش purge در خروجی ثبت می‌شود.
- **مدل:** رگرسیون لجستیک (گرادیان کاهشی full-batch، قطعی و بدون RNG — seed فقط ثبت می‌شود) با استانداردسازیِ فقط-train. `std=0` → خطا.
- **متریک‌ها:** accuracy/precision/recall/F1/confusion/ROC-AUC (رتبه‌ای با tie handling)/Brier/calibration پنج‌بینه، برای train/val/test. split تک‌کلاسه → fail-closed (متریک ساختگی تولید نمی‌شود).
- **بازتولیدپذیری:** بدون timestamp در خروجی؛ دو اجرای متوالی روی فیكسچر → هر سه فایل **بایت‌به‌بایت یکسان** (تست + اجرای دستی). `model_version` = هش کاننیکال وزن‌ها.
- **اختیار اجرا:** همهٔ خروجی‌ها `execution_authority: NONE`؛ `predict` فقط احتمال در [0,1] برمی‌گرداند و ورودی نامعتبر را reject می‌کند.

### اجرای واقعی (فیكسچر `tests/fixtures/synthetic_500.csv`، sha256=`962b2726…736`)
کانفیگ plumbing (`max_holding_bars=20, pt=100, sl=80`):
`test n=60, accuracy=0.383, F1=0.178, ROC-AUC=0.338, Brier=0.285`؛ purge=۱ رویداد؛ splitها: train‏180/82+, val‏59/23+, test‏60/33+.
با کانفیگ پیش‌فرض هم اجرا موفق بود (`test n=60, accuracy=0.483, F1=0.0, AUC=0.323`).
**تفسیر صادقانه:** داده مصنوعی (random walk) سیگنال یادگرفتنی ندارد؛ AUC زیر ۰٫۵ یعنی هیچ تعمیمی — این نتیجهٔ منفی دقیقاً همان چیزی است که رانر باید بی‌کم‌وکاست گزارش کند. هیچ ادعای بهبودی نسبت به قبل مطرح نیست چون «قبل»ای وجود نداشت.

## ML-007/009/010/011 (MF-17)
هیچ مدرک هم‌شناسه‌ای (سند/تست/کامیت) در هیچ شاخه‌ای یافت نشد — فقط یک خط در پلن PR43 («previously reported with focused tests passing; revalidate exact source SHA»). ماژول‌های ML موجود در این درخت (`fracdiff`, `meta_labeling`, `regime_tree`, `feedback_loop`) و تست‌هایشان (`test_ml_integration`, `test_ml_feedback`, `test_meta_labeling`, `test_feedback_denominator`, `test_institutional`, + تست‌های جدید `test_ml012_runner`) در SHA دقیق این مأموریت **سبز و revalidate** شدند؛ نگاشت ID→ماژول **UNVERIFIED** می‌ماند و ساخته نمی‌شود. طبق دستور مأموریت، ML-001/002/003/006 بدون نقص اثبات‌شده بازسازی نشدند.

## کنترل‌های مالی-داده‌ای اعمال‌شده
ترتیب زمانی و عدم تکرار/خروج از ترتیب توسط validator کاننیکال (fatal)؛ OHLC consistency؛ قیمت مثبت متناهی؛ حجم منفی fatal؛ تایم‌زون طبق سیاست `eu-dst` با تبدیل صریح به UTC (وضعیت UNVERIFIED بودن سیاست دست‌نخورده)؛ leakage: فیچر علّی + purge + استانداردسازی.train-only؛ look-ahead در لیبل با قاعدهٔ next-bar. مواردی که دادهٔ واقعی می‌طلبند (spread واقعی، micro-structure، survivorship) به‌علت غیاب داده صریحاً در `limitations` خروجی رانر ثبت شده‌اند.
