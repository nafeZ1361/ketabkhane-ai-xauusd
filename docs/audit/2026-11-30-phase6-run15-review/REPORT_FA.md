# گزارش بررسی اجرای Guardian Phase 6 Independent Inspector — ران #15

**تاریخ بررسی:** 2026-11-30 (UTC)
**مخزن:** `nafeZ1361/ketabkhane-ai-xauusd`
**PR:** #20 — «Phase 6: add pinned read-only Inspector harness» (Draft، باز، ادغام‌نشده)
**شاخه PR #20:** `work/guardian-phase6-inspector-20261130`
**Commit هدف بازرسی:** `cebb6e7566287c7371329d26e7475e3cc0c84239`
**نتیجه فنی:** **PASS** (۹ از ۹ بررسی)
**وضعیت استقلال:** **اثبات‌نشده** — فقط اجرای خودکار جداگانه روی runner

---

## ۱. لینک مستقیم ران

https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46497506747

## ۲. شناسه واقعی و وضعیت Jobها

| مورد | مقدار |
|---|---|
| Run number | **#15** |
| Run ID | **`46497506747`** |
| رویداد | `push` روی `work/guardian-phase6-inspector-20261130` |
| SHA اجرا | `906f30d0103821992441d8e28083b5658882b817` (شاخه harness) |
| وضعیت | `completed` / `success` |
| شروع → پایان | `19:38:50Z` → `19:41:40Z` (حدود ۳ دقیقه) |
| Job | `Read-only frozen-snapshot inspection` — id `142126915548` — **success** |

تمام استپ‌ها موفق بودند:

1. Set up job
2. Checkout pinned Inspector harness
3. Validate preregistered target SHA
4. Checkout frozen target into isolated directory
5. Set up Python 3.11.8
6. Create hash-locked isolated test environment (شامل `pip install --require-hashes` و `pip check`)
7. Verify exact target and run Inspector
8. Upload immutable Inspector evidence

> **نکته مهم:** هیچ استپی حساب کاربری جداگانه نمی‌سازد و هیچ اجرایی با `Start-Process -Credential` یا توکن محدودشده (restricted token) انجام نمی‌شود. کل بازرسی با همان حساب runner انجام شده است.

## ۳. Artifactها

| مورد | مقدار |
|---|---|
| نام | `guardian-phase6-independent-inspector` |
| Artifact ID | **`15415436498`** |
| حجم | ۶۱٬۰۷۱ بایت |
| ساخته‌شده | `2026-11-30T19:41:35Z` |
| انقضا | خیر (۹۰ روز) |
| دانلود | `https://api.github.com/repos/nafeZ1361/ketabkhane-ai-xauusd/actions/artifacts/15415436498/zip` |
| تعداد فایل | ۱۵ |

محتوا: `report.json`، `manifest-before/after.json`، `focused-backtest.{xml,log}`، `full-suite.{xml,log}`، سه جفت `M4/M5/M9.{xml,log}`، `compileall.log`، `evidence-index.json`.

## ۴. Verdict گزارش نهایی

از `report.json`:

```
verdict        : PASS
checks_passed  : 9 / 9
target_sha     : cebb6e7566287c7371329d26e7475e3cc0c84239 (actual == expected)
tracked_files  : 455
```

نُه بررسی پذیرش: تطابق SHA هدف، وجود manifest، برابری manifest قبل/بعد، پاکی worktree قبل، پاکی worktree بعد، تست متمرکز، تست کامل، `compileall`، و سه mutation. **هیچ‌کدام از این نُه مورد، بررسی هویت یا بررسی archive نیست.**

## ۵. تأیید نتایج تست و Mutation

| بررسی | نتیجه |
|---|---|
| تست متمرکز `tests/unit/test_backtest.py` | **۲۱ تست**، failures 0، errors 0، skipped 0، exit 0 |
| مجموعه کامل | **۵۷۰ تست**، failures 0، errors 0، skipped 0، exit 0 |
| `compileall -q src scripts tests` | exit **0** |
| M4 — stop-first collision | exit 1، **killed_by_single_test = true** |
| M5 — long gap stop at open | exit 1، **killed_by_single_test = true** |
| M9 — opposite-signal exit | exit 1، **killed_by_single_test = true** |

شکست‌ها واقعی و از نوع assertion روی همان فیلد مورد انتظار بودند:

```
M4: AssertionError: assert 'TAKE_PROFIT' == 'STOP_LOSS'
M5: assert trade.exit_mid_price == "3990.0"
M9: AssertionError: assert 'TAKE_PROFIT' == 'OPPOSITE_SIGNAL'
```

هر سه mutant در workspace یک‌بارمصرف اجرا شده‌اند (`mutation_workspace_disposable: true`).

## ۶. Manifest و Git Archive

| مورد | قبل | بعد |
|---|---|---|
| Manifest (canonical JSON hash) | `9263b53e5cd5bcbed9b24a8a52d0de8366167b07f989f0f3008d4a1b4da10461` | همان مقدار |
| فایل `manifest-*.json` | `3fe97b32112bdbbaf9e3c4e8a5811d3071ab5d642bf0aafbe73a32aadc4fab91` | همان مقدار |
| Git archive | `eea489248f01dd92e5bbce510269d33465b2f74f6c3b9a4c99d357715b82f9da` | **ثبت نشده** |

- **Manifest: کاملاً یکسان.** هر دو فایل بایت‌به‌بایت برابرند و هش محاسبه‌شده را بازتولید کردم (`9263b53e…`)؛ ۴۵۵ فایل tracked.
- **Archive: فقط یک‌بار محاسبه شده** (قبل از تست‌ها). هش گزارش‌شده را محلی دو بار از همان commit ساختم و هر دو بار دقیقاً `eea489248f01dd92e5bbce510269d33465b2f74f6c3b9a4c99d357715b82f9da` شد (۳٬۵۵۳٬۲۸۰ بایت). پس archive تابع قطعی همان commit است و عملاً تغییرناپذیر — اما «قبل/بعد» به‌صورت صریح در شواهد ثبت نشده و جزء checks نیست.

## ۷. آیا استقلال واقعاً اثبات شده است؟

**نه. فقط اجرای جداگانه روی GitHub Actions انجام شده است.** شواهد:

| موضوع | مشاهده |
|---|---|
| هویت اجراکننده | خود گزارش: `"independence": "SEPARATE_HOSTED_AUTOMATION_EXECUTION_PRINCIPAL"` و `"execution_principal": "GitHub-hosted Actions runner; workflow-scoped GITHUB_TOKEN is read-only (contents:read, actions:read)"` |
| actor | `nafeZ1361` — همان مالکی که harness را نوشته و push کرده است |
| حساب جداگانه | هیچ `New-LocalUser`، هیچ `-Credential`، هیچ restricted token، هیچ بررسی `whoami/SID` در workflow یا harness وجود ندارد |
| برچسب `independence_gate` | رشته **ثابت** `"AUTOMATION_IDENTITY_ESTABLISHED"` است که بدون هیچ شرطی در مسیر موفقیت نوشته می‌شود و در `checks` هم نیست |

آنچه واقعاً به‌دست آمده و ارزشمند است: ماشین تازه، checkout فقط‌خواندنیِ همان commit (`persist-credentials: false`)، توکن محدود به `contents:read`، harness پین‌شده در commit جداگانه، و شواهد مهروموم‌شده با فهرست هش. این‌ها «جدایی محیط» را می‌سازند، اما **«هویت مستقلِ تأییدشده»** را نه. harness نیز در همان مخزن و تحت کنترل همان مالک است؛ «pinned» یعنی commit مشخص، نه مستقل.

## ۸. نقص‌ها و اصلاح لازم

| # | نقص | شدت | اصلاح |
|---|---|---|---|
| ۱ | `independence_gate` یک رشته ثابت است و می‌تواند با «استقلال تأییدشده» اشتباه گرفته شود | متوسط | یا بررسی واقعی هویت اضافه شود (`whoami`, SID، و در صورت امکان claim امضاشده OIDC runner) و در `checks` بیاید، یا فیلد به `automation_execution_gate` تغییر نام دهد و `identity_verified: false` ثبت شود |
| ۲ | `archive_sha256` فقط یک‌بار محاسبه می‌شود و در checks نیست | کم | افزودن `archive_sha256_after` و گنجاندن برابری آن در checks |
| ۳ | SHA هدف در workflow سخت‌کد شده و هر commit جدید نیازمند ویرایش workflow است | کم (طراحی) | ثبت به‌عنوان پیش‌شرط؛ یا ورودی `target_sha` با ثبت هش harness و بازبینی مستقل |
| ۴ | هش فایل harness در گزارش نیست (فقط `workflow_sha`) | کم | افزودن `harness_sha256` و مقایسه با مقدار preregistered در مخزن هدف |

## ۹. وضعیت PR و محدودیت‌ها

- PR #20: **OPEN، Draft، `mergedAt: null`** — ادغام نشد.
- هیچ تغییر کدی در این بررسی انجام نشد؛ فقط خواندن و دانلود شواهد.
- هیچ دسترسی به MT5، broker، حساب، سفارش یا LIVE/DEMO انجام نشد.

## ۱۰. جدول هش شواهد (Artifact)

| فایل | SHA-256 |
|---|---|
| `report.json` | `a24b1089a26c3cc592a1192c8cb446d475ba8b041d9e2e30a1dee5742420386f` |
| `manifest-before.json` | `3fe97b32112bdbbaf9e3c4e8a5811d3071ab5d642bf0aafbe73a32aadc4fab91` |
| `manifest-after.json` | `3fe97b32112bdbbaf9e3c4e8a5811d3071ab5d642bf0aafbe73a32aadc4fab91` |
| `focused-backtest.xml` | `fa0ab2fc67453769b2f6c8fa71beaab1f7e1b6a9a315c394441911fc6384810c` |
| `full-suite.xml` | `8c380c2cb1a3063da5060e43789444636a0b288c91de45cd5dead3c2f5e8db6a` |
| `M4_STOP_FIRST_COLLISION.xml` | `894223ba2dd9fdef112ae304550b314dcc35eb30038184444c3e1c809960fd0c` |
| `M5_LONG_GAP_STOP_AT_OPEN.xml` | `7beb24ab49498b5a44ed8e9bf4336b5ff1883d736489ccfd81662a17beca2f2f` |
| `M9_OPPOSITE_SIGNAL_EXIT.xml` | `3864ef97d1e5776d8c1b4e4be7f659fa2fe44d2af9471c25493f307830fe236b` |
| `evidence-index.json` | `cd73cb97cba23ea4ac02d99da13f0abbc0d34ca69347ca7290962ba7cd553023` |
| `compileall.log` (خالی) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

فهرست شواهد داخلی (`evidence-index.json`) شامل ۱۴ فایل است و هر ۱۴ هش بازتولید و تأیید شد.
