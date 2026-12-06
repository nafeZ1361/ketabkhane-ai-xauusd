# P0-1 — قطار ادغام: ارزیابی آمادگی — ۲۰۲۶-۱۲-۰۶

## وضعیت
BLOCKED — هیچ مجوز ادغامی داده نشده و شاخه روی GitHub نیست؛ فقط ارزیابی و ترتیب پیشنهادی ثبت شد.

## یک‌خطی
هر ۹ PR زنجیره CI سبز دارند، اما ترتیب پیشنهادی کاملاً خطی نیست و سه PR هنوز Inspector/CI قابل‌اثبات ندارند؛ ادغام بدون مجوز مالک انجام نشد.

## شواهد
- Snapshot: `هدف پروزه/pr-status-20261206.json` (۲۸ PR، ۲۰۲۶-۱۲-۰۶).
- Ancestry محلی (پس از deepen): F4 (`c2bf2d4`) ancestor-of closure (`1e0c761`) = **True**؛ F5 (`43a3211`) ancestor-of closure = **False**؛ closure → #19 = **True**؛ closure → #18 = **True**؛ #19 → #17 = **False**؛ #17 → #18 → #23 → #24 → #25 = **True**.

## جدول آمادگی

| PR | شاخه | head | Draft | CI | تصمیم/Inspector | ادغام |
|---:|---|---|:--:|---|---|---|
| 10 | f4-worker | `c2bf2d455d` | بله | 6/6 | — | BLOCKED |
| 15 | final-closure | `1e0c761e41` | بله | 5/5 | D-045 (روی `f098952`) | BLOCKED |
| 16 | phase6-backtest-plan | `dffddbab95` | بله | 6/6 | D-046 | BLOCKED |
| 19 | phase6-backtest | `cebb6e7566` | بله | 6/6 | D-047 (روی `1f9db03`) | BLOCKED |
| 17 | phase7-monitoring | `66509a1861` | بله | 5/5 | D-049 | BLOCKED |
| 18 | phase8-integration | `517e644e43` | بله | 8/8 | D-052 | BLOCKED |
| 23 | phase9-audit | `9eadf40780` | بله | 4/4 | D-053 | BLOCKED |
| 24 | phase10-remediation | `83509a0a01` | بله | 8/8 | D-054 | BLOCKED |
| 25 | phase11-readiness | `de756d3b8a` | بله | 5/5 | D-056 | BLOCKED |

## یافته‌های ترتیب

1. **#15 جای #11–#14 را می‌گیرد، ولی نه کامل.** F4 ancestor of #15 است؛ F5 ancestor نیست (احتمال rebase یا تاریخچهٔ shallow). پیش از ادغام باید `compare` گیت‌هاب روی `43a3211...1e0c761` بررسی شود.
2. **#19 و #17 موازی‌اند.** #19 فرزند closure است و #17 فرزند plan؛ هیچ‌کدام ancestor دیگری نیست. ادغام #19 سپس #17 یک merge موازی است، نه fast-forward.
3. **#14 (F8) در فهرست نیست.** اگر #15 شامل F8 نباشد، پذیرش F8 روی `f098952` بدون PR ادغام‌شدنی می‌ماند؛ باید تعیین تکلیف شود.
4. **#12 (F6) هیچ CI ندارد** و در قطار نیست؛ زنجیره بدون F6 ناقص است.
5. **پذیرش‌ها روی SHA قدیمی‌اند** (C3/C4)؛ ادغام head فعلی، پذیرش D-045/D-047 را به آن head تعمیم نمی‌دهد.

## ترتیب پیشنهادی (مشروط به تأیید مالک و merge simulation)

```text
#10 (F4) → #15 (closure) → #16 (plan) → #19 (backtest) → #17 (monitoring)
→ #18 (integration) → #23 (audit) → #24 (remediation) → #25 (readiness)
```
- قبل از هر ادغام: `mergeable` گیت‌هاب، CI روی head، و Inspector همان PR.
- #12 و #14 خارج از قطار می‌مانند تا CI/Inspector بگیرند.
- هیچ merge، rebase یا force-push انجام نشد.

## چه چیزی NOT VERIFIED
- `mergeable` واقعی GitHub بررسی نشد (نیازمند API با توکن/merge simulation).
- Inspector هر PR مستقل بازخوانی نشد؛ فقط ادعای body/تصمیم ثبت است.
- ancestry برای F5→closure به‌دلیل shallow clone قطعی نیست.

## قدم بعدی
1. مالک مجوز ادغام و ترتیب نهایی را بدهد.
2. GitHub merge simulation برای ۹ PR اجرا شود.
3. C2–C4 pin شود؛ سپس #14/#12 تعیین تکلیف شوند.
