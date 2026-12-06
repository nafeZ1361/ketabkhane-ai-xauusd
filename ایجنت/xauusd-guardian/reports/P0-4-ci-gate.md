# P0-4 — اتصال verify_evidence به CI — ۲۰۲۶-۱۲-۰۶

## وضعیت
BLOCKED — افزودن مستقیم `--fail-on-legacy` هر اجرای CI را قرمز می‌کند؛ تا تعیین تکلیف شواهد، workflow تغییر نکرد.

## یک‌خطی
گیت پیشنهادی درست است، اما با ۱۸ رکورد legacy و ۱ mismatch فعلی، فعال‌سازی آن یعنی CI همیشه قرمز؛ ابتدا باید وضعیت شواهد تعیین تکلیف شود.

## شواهد
- اجرای فعلی: `python scripts/verify_evidence.py` → `total=25 ok=6 legacy_crlf=18 mismatch=1`، exit 1.
- `--fail-on-legacy` علاوه بر mismatch، ۱۸ رکورد legacy را هم شکست می‌دهد → ۱۹ خطا.
- هیچ فایل `evidence/` ویرایش نشد (قاعدهٔ ۵).
- workflowها دست‌نخورده‌اند؛ این گزارش فقط تحلیل است.

## چرا افزودن مستقیم ممنوع است
1. CI از اولین push قرمز می‌شود و سیگنال واقعی را از بین می‌برد.
2. رفع آن نیازمند بازانتشار ۱۸ sidecar (سند جدید، نه ویرایش) و تصمیم مالک دربارهٔ mismatch است.
3. گیت قرمز دائمی، تیم را به نادیده‌گرفتن CI عادت می‌دهد — همان anti-pattern که منشور منع کرده.

## گزینه‌ها

| گزینه | اثر | ریسک | توصیه |
|---|---|---|---|
| A. افزودن فوری با `--fail-on-legacy` | CI قرمز تا رفع شواهد | مسدودکردن همهٔ PRها | ❌ |
| B. اجرای report-only (`continue-on-error`) | دیده می‌شود، گیت نیست | گیت واقعی نیست | ⚠️ موقت |
| C. baseline allowlist (config) | فقط رکورد جدید می‌شکند | نیاز به کد + تست | ✅ میان‌مدت |
| D. بازانتشار ۱۸ sidecar + رفع mismatch، سپس A | گیت تمیز | تصمیم مالک | ✅ نهایی |

## طراحی پیشنهادی (اجرا نشده)

1. `configs/evidence-baseline.json`: فهرست SHA-256 رکوردهای legacy تأییدشده (۱۸ مورد) + hash فایل شاهد.
2. `verify_evidence.py`: گزینهٔ `--baseline PATH` که رکوردهای داخل baseline را `OK_BASELINED` گزارش کند و فقط رکورد جدید/تغییرکرده را fail دهد.
3. تست: baseline معتبر → exit 0؛ افزودن یک رکورد legacy جدید → exit 1.
4. سپس در `guardian-ci.yml`:
```yaml
      - name: Verify evidence records
        run: python scripts/verify_evidence.py --baseline configs/evidence-baseline.json --fail-on-legacy
```

## چه چیزی NOT VERIFIED
- اجرای CI روی GitHub انجام نشد (شاخه push نشده).
- هیچ workflowای تغییر نکرد؛ بنابراین رفتار CI فعلی دست‌نخورده است.
- baseline ساخته نشد؛ نیازمند تأیید مالک و تست است.

## قدم بعدی
1. مالک دربارهٔ بازانتشار ۱۸ sidecar و mismatch تصمیم بگیرد.
2. در صورت تأیید: پیاده‌سازی `--baseline` + تست + baseline هش‌شده.
3. سپس افزودن step به CI و اثبات قرمز‌شدن با یک رکورد legacy جدید در شاخهٔ تست.
