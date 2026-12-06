# P2-2 — LightGBM Baseline — SKIPPED — ۲۰۲۶-۱۲-۰۶

## وضعیت
SKIPPED — آموزش LightGBM اجرا نشد؛ طراحی و معیار بازگشت ثبت شده است.

## ۱) چرا Skip شد
- Block 2b verdict = **INCONCLUSIVE**: PBO=۰٫۶۱۴ (>۰٫۵) و CI خارج‌نمونه شامل صفر.
- قاعدهٔ ۸: بدون لبهٔ تأییدشده، آموزش ML مجاز نیست.
- مرجع: `reports/P1-1-reference-backtest.md` و `reports/B2b-grid-pbo.md`.

## ۲) برای رفع Block چه لازم است
- گرید پیش‌ثبت‌شدهٔ بزرگ‌تر (≥۸ پیکربندی) که **قبل** از اجرا نوشته شود.
- PBO < 0.5 روی گرید گسترده.
- Walk-forward OOS با CI که صفر را شامل نشود.
- commission/spread/slippage مستند از بروکر (نه فرض صفر).
- فقط پس از این چهار شرط، آموزش LightGBM مجاز است.

## ۳) طراحی (بدون اجرا)
- Data: purged walk-forward + embargo؛ M15 یا M5.
- Labels: triple-barrier، horizon=۲۰ کندل، barrier=۲×ATR.
- Weights: uniqueness-based.
- Model: LightGBM با `num_leaves ≤ 31`، `max_depth ≤ 5`، `early_stopping=50`.
- Metrics: DSR، PBO، bootstrap CI، Brier در برابر baseline بی‌شرط.
- Location: `research/lightgbm_baseline/` — فقط design، هیچ کدی اجرا نشد.

## ۴) درس‌ها
- چهار پیکربندی EMA برای PBO < 0.5 کافی نیست.
- خانواده‌های استراتژی متنوع لازم است، نه فقط EMA cross.
- commission ناشناخته و فرض صفر، شاهد ضعیفی است.

## ۵) معیار بازگشت
- مالک گرید گستردهٔ پیش‌ثبت‌شده و هزینه‌های بروکر را بدهد.
- PBO < 0.5 روی گرید گسترده تأیید شود.
- OOS CI صفر را شامل نشود.
- آن‌گاه Block 6 فعال می‌شود.
