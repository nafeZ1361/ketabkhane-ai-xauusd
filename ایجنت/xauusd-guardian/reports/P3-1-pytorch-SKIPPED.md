# P3-1 — PyTorch Small + ONNX — SKIPPED — ۲۰۲۶-۱۲-۰۶

## وضعیت
SKIPPED — هیچ آموزش PyTorch اجرا نشد؛ طراحی و معیار بازگشت ثبت شده است.

## ۱) چرا Skip شد
- Block 6 (LightGBM) Skip شد؛ شرط `EDGE_CONFIRMED` محقق نشد.
- PyTorch فقط در صورت EDGE_CONFIRMED یا plateau مجاز است.
- هیچ‌کدام برقرار نیست.

## ۲) برای رفع Block چه لازم است
- Block 6 اجرا و `EDGE_CONFIRMED` تأیید شود.
- یا plateau واقعی LightGBM (بدون بهبود با trees/features بیشتر) نشان داده شود.
- سپس PyTorch کوچک (≤۱۰۰ هزار پارامتر، CPU) مجاز است.

## ۳) طراحی (بدون اجرا)
- معماری: TCN یا MLP کوچک (≤۱۰۰K پارامتر).
- آموزش: CPU only، venv جدا، `research/pytorch_small/`.
- خروجی: ONNX برای inference.
- معیارها: همان Block 6 (DSR، PBO، Brier).

## ۴) معیار بازگشت
- Block 6 = EDGE_CONFIRMED.
- یا plateau LightGBM + تأیید مالک.
- تا آن زمان هیچ وابستگی PyTorch به `src/guardian/` اضافه نمی‌شود.
