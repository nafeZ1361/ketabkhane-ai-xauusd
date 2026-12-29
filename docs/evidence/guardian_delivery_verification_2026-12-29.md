# بازبینی مستقل گزارش «مرحله دوم» — 2026-12-29

## محدوده و قواعد اجرا
- شاخهٔ کاری این session: `arena/8af582f3-ketabkhane-ai-xauusd` (از `main@c667cdb`). هیچ سوئیچ، merge، push یا تغییری روی شاخهٔ دیگری انجام نشد.
- شاخهٔ تحویل `delivery/guardian-audit-20261229` فقط **خوانده** شد (`git show`/`git archive` روی HEAD `ed7f876…`).
- Guardian source کامل فقط روی شاخهٔ تحویل است؛ `main` و این شاخه فقط `ایجنت/xauusd-guardian/PHASE6_PLAN.md` دارند.
- تست‌ها روی اسنپ‌شات‌های استخراج‌شده در `/tmp` اجرا شد؛ مخزن کاری تغییر نکرد.

## نتیجهٔ ادعاهای گزارش

| شناسه | ادعا | نتیجهٔ بازبینی | شاهد |
|---|---|---|---|
| F-01 | Handoff قدیمی Phase 3 را نشان می‌داد | **تأیید** (اصلاح‌شده در delivery) | `HANDOFF/00_READ_ME_FIRST.md` خط ۳۱ |
| F-02 | `inspector_pass()` همیشه False است | **تأیید** | `scripts/phase12_gate.py` خط ۲۱۸–۲۳۰ |
| F-03 | `PROJECT_STATE` از ۲۰۲۶-۱۲-۱۲ به‌روز نشده | **تأیید** | `PROJECT_STATE.md` خط ۳ |
| F-04 | اسناد ریشه مربوط به پروژهٔ قدیمی‌اند | **تأیید** | `docs/AI_HANDOFF.md`، `AI_MEMORY/*` در `main` |
| F-05 | PRهای پراکنده | **تأیید** با اصلاح (بخش «اصلاحات گزارش») | `gh pr view` |
| F-06 | CI سند ≠ تأیید release | **تأیید** | بخش CI زیر |
| F-07..F-09 | کمبودهای محصول/ML/Brain2 | **پذیرفته‌شده از گزارش** (در این بازبینی تکرار نشد) | — |
| F-10 | تناقض symbol policy | **تأیید**: `configs/config.toml` → `symbol_policy = "xauusd_identity_v3"` | خط ۹ |
| F-11 | هش سوابق | **اصلاح** (بخش زیر) | `git ls-tree` |

## یافتهٔ جدید G-01 (بحرانی برای CI غیرویندوزی، متوسط برای تحویل)
- **علامت:** روی Linux (Python 3.11.2 / pytest 9.2.0) جمع‌آوری تست‌ها با `2 errors during collection` متوقف می‌شود: `tests/unit/test_firewall_worker.py` و `tests/unit/test_worker_supervisor.py`.
- **ریشه:** `src/guardian/firewall/launcher.py` نام‌های `PROCESS_INFORMATION`، `wait_process`، `exit_code`، `terminate_process`، `close_process_handles` را از `worker_security` وارد می‌کند، ولی شاخهٔ `os.name != "nt"` در `worker_security.py` فقط سه تابع stub دارد.
- **شواهد:** `test_launcher_rejects_non_windows` عمداً انتظار دارد launcher روی غیرویندوز import شود و `WorkerLaunchError` بدهد؛ پس رفتار مورد انتظار قابل import بودن است.
- **اصلاح پیشنهادی (اعمال نشده روی شاخهٔ تحویل):** `docs/evidence/proposals/guardian_G01_non_windows_stub.patch` (SHA-256 `8e7477b4ba3dadd5fb31b82c496230c1c7d853106f8d66b830c7012bdaaf8b18`). اعمال با `patch -p1` در ریشهٔ `ایجنت/xauusd-guardian/`. stubها fail-closed هستند (`WorkerSecurityError`).
- **نتیجه روی اسنپ‌شات تحویل خالص (`ed7f876`) + پچ:**
  - قبل از پچ: collection error (exit ≠ 0).
  - بعد از پچ: **1254 collected، 1252 passed، 2 skipped** (هر دو skip از قبل Windows-only و با دلیل ثبت‌شده‌اند: `test_firewall_worker.py:52`، `test_monitoring.py:254`). `patch -p1 --dry-run` موفق.
- **محدودیت:** این نتیجه روی Linux است؛ تأیید CI ویندوزی شاخهٔ تحویل باید پس از اعمال پچ دوباره اجرا شود.

## PR #40 (F5 kill switch) — بازبینی
- head: `b7672d9f2148a5e0173838343ab27968e5f5760e`، Draft، merge `CLEAN`، checks SUCCESS (5/5).
- delta کد F5 با تحویل: `kill_switch.py` (یک خط منطق)، `test_firewall_kill_switch.py` (+۱ تست)، `DECISIONS_LOG.md` (+D-060). سه فایل مستندات دیگر (`README`، `HANDOFF`، گزارش) در PR #40 وجود ندارند و تفاوت آن‌ها صرفاً نسخهٔ قدیمی است.
- **تأیید عملکرد:** تست جدید `test_missing_marker_after_clear_fails_closed_in_fresh_store` روی کد تحویل **FAIL** و با تغییر PR #40 **PASS** می‌شود. مجموعهٔ کامل روی head PR #40 (با ۲ ماژول Windows-only که G-01 را دارند) سبز است.
- **نتیجه:** منطق fail-closed درست است. ادغام همچنان نیازمند بازبینی مستقل است (طبق خود DECISIONS_LOG).

## CI و هش‌ها
- run `52572056200` روی `400d79b` **completed/success** است. گزارش آن را «در حال اجرا» نوشته بود؛ این ادعا اکنون منسوخ است.
- run `52572565507` روی HEAD `ed7f876` **completed/success** است. گزارش آن را «تأیید نشده» نوشته بود؛ این هم منسوخ است.
- هش گزارش `reports/…` و لاگ مشترک: `git` blob ID هر دو مسیر `docs/agent-log/…` و `ایجنت/agent-log/…` یکسان `4c374be58e4ac61888b280efa28ee06ca8ea3f80` است (تطابق تأیید شد).
- **ادعای ناسازگار:** گزارش آن را «SHA-256 = `4c374be…`» و در جای دیگر «blob SHA-256 = `94bdaebe…`» نوشته است. `4c374be…` یک git blob ID به طول ۴۰ (SHA-1) است؛ `94bdae…` با هیچ‌کدام از `sha1sum` (`a362331a…`) یا `sha256sum` (`838d05f1…`) برابر نیست و **بازتولیدپذیر نیست**.

## تاریخچه و ancestry
- `git merge-base origin/main origin/delivery/guardian-audit-20261229` **خالی** است: دو شاخه هیچ commit مشترکی ندارند.
- `main` یک commit دارد (`c667cdb`)؛ `delivery` ریشهٔ جداگانه `de4e450` («Initial commit»، ۲۰۲۶-۱۰-۱۵) و ۱۱۳۲ commit دارد.
- ادعای گزارش «delivery ahead 1093, behind 1» **با شمارش محلی تکرارپذیر نیست** (محلی: ۱۱۳۲ و ۱). مقایسهٔ GitHub با تاریخچهٔ نامرتبط معنای «diverged» ندارد؛ این باید با تصمیم مالک درباره مرجع کانونی حل شود.
- وجود `integration/mission23-unified-20261229` و `integration/mission23-build-20261229` در remote تأیید شد.

## اصلاحات گزارش (تصحیح‌های بازبینی)
1. CI دو run بالا منسوخ‌اند (هر دو success).
2. ادعای «۱۰۹۳ commit» و «هش ۹۴bdae…» بازتولیدپذیر نیستند.
3. «ancestry diverged» برای main↔delivery درست نیست: تاریخچه‌ها **نامرتبط** (no merge base).
4. PR #40: «۳ فایل» فقط کد/تست/لاگ F5 است؛ در کل ۶ فایل تفاوت دارد.
5. PR #43 (897 فایل/69 commit)، #44 (62 فایل/38 commit)، #45 (58 فایل، DIRTY)، #46 (111 فایل، Draft) تأیید شدند (با `gh pr view`).

## یادداشت اصلاح‌شده روی شاخهٔ فعلی
- `OPEN_ISSUES` ISSUE-2026-0020 (قبلاً) گفته بود کد Guardian در مخزن نیست. این فقط برای **این شاخه/main** درست است؛ کد کامل روی شاخهٔ تحویل است. این مورد اصلاح شد.

## آنچه هنوز تأیید نشده
- اجرای CI ویندوزی روی HEAD پس از اعمال پچ G-01.
- Inspector مستقل برای PR #40 و برای هر تحویل (در کد مانع `INSPECTOR_PASS_MISSING` است).
- اعتبارسنجی علمی استراتژی، داده، و اتصال بروکر: **NOT_VERIFIED / BLOCKED**.

## حکم
`PARTIAL / DELIVERY_NOT_ACCEPTED` — گزارش «مرحله دوم» در بیشتر موارد دقیق است، اما چند ادعای CI و هش منسوخ یا نادرست بود و G-01 جدید است. هیچ وضعیت معاملاتی تأیید نمی‌شود؛ `EXECUTION_AUTHORITY = NONE`.

---

## اصلاح نتیجهٔ PR #40 (بازبینی تکمیلی 2026-12-29)
نتیجهٔ بخش «PR #40» بالاتر **بیش‌ازحد کلی** بود. آن بررسی فقط حالت «marker گم‌شده» را پوشش داد. حالت «شکست کامل ذخیره‌سازی پس از CLEAR» بازتولید و تأیید شد:

- شاهد: `docs/evidence/proposals/f5_total_failure_repro.py` و خروجی `…output.txt` (روی head `b7672d9f`).
- مراحل: پس از recover، هر دو فایل CLEAR هستند → `activate()` با شکست marker و fallback مستقیم → `KillSwitchError` → store فعلی ACTIVE (latched) → store تازه از دیسک **CLEAR** و `is_active=False`.
- ریشه: `activate()` در حالت شکست کامل فایل CLEAR قبلی را دست‌نخورده می‌گذارد. latch فقط در حافظهٔ همان store است و بین فرایندها منتقل نمی‌شود.
- تست موجود (`test_total_activation_storage_failure_latches_current_store_active`) قبل از شبیه‌سازی شکست، marker را **حذف** می‌کند؛ بنابراین این سناریو را پوشش نمی‌دهد.
- وضعیت: **CONFIRMED**. این مورد ISSUE-2026-0024 است.

## مرز اعتماد `integration.py` (ISSUE-2026-0025)
- `run_integration` فقط نوع، فیلدها و generation یک `KillSwitchState` ورودی را بررسی می‌کند (`integration.py` خطوط ~321–340).
- هیچ فراخوانی به `KillSwitchStore` ندارد. تست `test_integration.py` خط ~144 یک `clear_state` را دستی می‌سازد.
- نتیجه: هنوز اثبات نشده که وضعیت پایدار مرجع واحد مصرف‌کنندگان است. **CONFIRMED (از روی کد).**

## بازبینی ادعاهای تکمیلی کاربر
- commit `b553e45` روی شاخهٔ فعلی است (`merge-base --is-ancestor` = yes). شاخه اکنون **۲ commit** جلوتر از `main` است (`b553e45` و `e9e50ba`).
- شمارش محلی `HEAD..origin/delivery` برابر **۱۱۳۲** است، نه ۱۰۹۴. ریشهٔ دو شاخه متفاوت است و merge-base وجود ندارد.
- PR #41: Draft، ۲ فایل، BLOCKED. هنوز بازرسی نشده.
- **تصحیح خودم:** در جریان قبلی قبول کردم که تست A4 با fixture ۵۰۰ ردیفی جایگزین شد؛ این باعث شد مسیر ۲۰هزار کندلی تست اصلی حذف شود. پوشش ۹۵٫۷۷٪ فقط بستهٔ `src/xauusd_research` را می‌سنجد، نه `validation/` یا `scripts/`.
