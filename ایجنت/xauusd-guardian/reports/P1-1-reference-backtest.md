# P1-1 — بک‌تست مرجع — ۲۰۲۶-۱۲-۰۶

## وضعیت
BLOCKED (PBO) — اجرای مرجع انجام شد، اما PBO محاسبه نشد و هیچ ادعای سودآوری مجاز نیست.

## یک‌خطی
روی ۱۸ سال M1، استراتژی EMA 20/50 M5 با ۱۲٬۷۸۷ معامله اجرا شد؛ انتظار ریاضی مثبت اما از نظر آماری نامعین و PBO نامحاسبه است.

## شواهد
- Dataset: ۳٬۲۳۸٬۳۰۸ کندل M1، SHA-256 `e87db8f4268de3cb9d423e5d43a74c7ca548a3d56db5b15f167eafd9625f79f4` (owner-provided، ۲۰۰۸-۰۳-۱۱ → ۲۰۲۶-۱۲-۰۴).
- DB پژوهشی: M1=۳٬۲۳۸٬۳۰۸، M5=۶۵۱٬۲۴۵ (`data/research/xauusd_research.sqlite3`).
- Run: `reports/backtest-ref-20261206/report.json` — content SHA `38a9cb2c1089ca6084e4eb4dd4c090a40c467da27e6ce905470ffef30b4bd640`.
- Stats: `reports/backtest-ref-20261206/stats.json` (seed 42).
- Costs: spread از ستون per-bar، slippage=۲ point، commission=۰ (UNKNOWN، فرض مستند).

## نتایج (price units، یک واحد انتزاعی)

| معیار | مقدار |
|---|---|
| معاملات | ۱۲٬۷۸۷ |
| Win rate | ۲۶٫۵۷٪ |
| Profit factor | ۱٫۰۳۷ |
| انتظار ریاضی/معامله | ۰٫۱۱۵۶ |
| انحراف معیار | ۱۵٫۲۲ |
| Sharpe هر معامله | ۰٫۰۰۷۶ |
| Skew / Kurtosis | ۸٫۴۴ / ۱۶۳ |
| حداکثر افت | ۲٬۵۲۵٫۵ |
| PSR (DSR با ۱ آزمون) | ۰٫۸۱ |
| Bootstrap 95% CI میانگین | [−۰٫۱۴۳، ۰٫۳۸۵] |
| PBO | **NOT COMPUTED** |

## چه شد
- دیتاست مالک با `scripts/import_owner_dataset.py` وارد شد (۰ ردیف خراب، ۰ نقض OHLC).
- M5 با `resample_m1_to_m5` ساخته و بک‌تست قطعی اجرا شد.
- `scripts/backtest_stats.py` ساخته شد: PSR/DSR، skew/kurtosis و bootstrap CI.

## چه چیزی NOT VERIFIED
- **PBO:** موتور فقط یک پیکربندی ثابت EMA 20/50 دارد؛ CSCV نیازمند ≥۲ پیکربندی پیش‌ثبت‌شده است و ساخت پس‌ازواقعی گرید، سوگیری انتخاب ایجاد می‌کند.
- **OOS:** اجرا روی کل نمونه است، نه walk-forward؛ DSR بالا in-sample است و به‌تنهایی معتبر نیست.
- **Commission:** UNKNOWN و صفر فرض شده؛ هیچ منبع رسمی در دست نیست.
- **واحد:** P&L در price units و بدون lot/equity است؛ ادعای دلاری یا R مجاز نیست.

## قدم بعدی
1. تصمیم مالک دربارهٔ commission و تأیید slippage.
2. تعریف پیش‌ثبت‌شدهٔ گرید پارامتر (≥۸ پیکربندی) برای CSCV/PBO.
3. اجرای walk-forward با OOS دست‌نخورده و سپس حکم EDGE/NO_EDGE/INCONCLUSIVE.
