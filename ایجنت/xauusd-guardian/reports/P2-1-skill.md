# P2-1 — Guardian-Auditor Skill — ۲۰۲۶-۱۲-۰۶

## وضعیت
PASS — ۱۰/۱۰ وظیفهٔ طلایی سبز.

## یک‌خطی
مهارت `guardian-auditor` با شش اسکریپت و ۱۰ وظیفهٔ طلایی تکمیل شد و همهٔ وظایف روی همین مخزن PASS شدند.

## شواهد
- `skills/guardian-auditor/SKILL.md` (frontmatter معتبر)
- اسکریپت‌ها: `status_table.py`, `verify_evidence.py`, `ci_check.py`, `doc_lint.py`, `backtest_smoke.py`, `leakage_probe.py`
- `evals/golden_tasks.yaml` + `evals/run_golden.py`
- اجرا: `python skills/guardian-auditor/evals/run_golden.py` → **10/10 PASS**
- بودجهٔ توکن: SKILL ≤۱۵۰ خط، AGENTS=۱۰۴ خط، گزارش‌ها ≤۱۵۰ خط.

## چه شد
- `status_table.py`: جدول PR از JSON.
- `ci_check.py`: check-runs همان SHA با gh (read-only).
- `doc_lint.py`: UTF-8، هدر، لینک نسبی.
- `backtest_smoke.py`: بک‌تست مصنوعی و اثبات deterministic بودن.
- `leakage_probe.py`: تشخیص future-peek با همبستگی.
- `run_golden.py`: اجرای ۱۰ وظیفه و ثبت PASS/FAIL.

## چه چیزی NOT VERIFIED
- اسکریپت‌ها تست واحد اختصاصی ندارند؛ فقط golden tasks.
- `ci_check.py` به احراز هویت gh وابسته است و در golden فقط `--help` تست شد.
- هیچ بازرسی مستقل بیرونی انجام نشده.

## قدم بعدی
1. افزودن تست واحد برای هر اسکریپت (اختیاری).
2. استفاده از مهارت در نشست‌های بعدی به‌جای خواندن کل مستندات.
