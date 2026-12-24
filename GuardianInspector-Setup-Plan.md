# GuardianInspector — Independent Environment Setup Plan

> **VERDICT: `READY_FOR_ADMIN_SETUP`** — این سند فقط «طرح آماده‌سازی محیط» است.
> هیچ بازرسی PR #8 اجرا نشد، هیچ `PASS`ی ادعا نمی‌شود، و وضعیت بازرسی `NOT_RUN` است.
> اجرای واقعی بازرسی باید در نشست جداگانه و زیر توکن `GuardianInspector` انجام شود.

| Field | Value |
|---|---|
| Date | 2026-11-23 (Asia/Tehran) |
| Target | PR #8 — `refs/pull/8/head` |
| Target HEAD | `177cf62d2cce6b69fd7ecbe92d2bfde9a789c59d` |
| Parent | `c3b5ca9efe2d8fea9168a712c47d1482f814769e` |
| Subtree | `177cf62:ایجنت/xauusd-guardian` = tree `ec607842883e25832e08478210ff55fa69e24166` |
| Source of truth | `docs/PROJECT_CHARTER_V3.md` + D-2 disposition in `ایجنت/xauusd-guardian/DECISIONS_LOG.md` @ `177cf62` |
| Scope | Read-only reconnaissance + plan only. No ACL change, no account change, no file/branch/PR change, no inspection. |
| Recon evidence | `artifacts/guardianinspector-setup-recon-20261123T170421Z/recon-evidence.txt` — `e856633518c521a0de9c5747ee7742a7cfa594e66ecfa38ac6263c6fd5f866a7` |

---

## 0. خلاصهٔ اجرایی

1. حساب `GuardianInspector` وجود دارد، فعال است، SID آن `…-1004` است و فقط عضو `Users` است. آخرین ورود `2026-11-23 19:18:38` ثبت شده و پروفایل آن ساخته شده است؛ بنابراین توانایی ورود **تاریخی** اثبات شده است، ولی بدون بازنشانی رمز توسط مدیر، اثبات ورود **فعلی** ممکن نیست.
2. اسنپ‌شات آماده‌شده در `C:\GuardianInspect\snap-pr8-177cf62` از نظر محتوا **کاملاً برابر** با درخت هدف است: ۲۴۳ فایل، ۰ اختلاف، manifest کامل `34ac2f22…da9f`. اما این اسنپ‌شات برای `GuardianInspector` **قابل خواندن نیست**، چون ACE مربوط به `(RX)` روی ریشهٔ `C:\GuardianInspect` پرچم `(OI)(CI)` ندارد و به فرزندان به ارث نمی‌رسد. این اسنپ‌شات برای بازرسی قابل استفاده نیست.
3. ریشه‌های موجود `C:\GuardianD008` و `C:\GuardianVerify` به `Authenticated Users` حق `Modify` می‌دهند. پروب واقعی نوشتن روی `C:\GuardianVerify\snap-pr8\requirements-hashed.lock` با توکن medium-IL مالک **ALLOWED** شد. فایل‌های wheelhouse فقط به‌خاطر attribute `ReadOnly` نوشتن را رد می‌کنند، نه به‌خاطر ACL؛ همان توکنی که `Modify` دارد می‌تواند `ReadOnly` را بردارد. این ریشه‌ها برای شاهد قابل استفاده نیستند (همان یافتهٔ D-2).
4. `C:\Python311` به `Authenticated Users` حق `Modify` می‌دهد و پروب نوشتن روی `python.exe` و `Lib\os.py` با توکن medium-IL **ALLOWED** شد. مفسر پایتون قابل تغییر توسط بازرس است؛ برای شاهد قابل اتکا باید یک کپی فقط‌خواندنی در اختیار بازرس قرار گیرد.
5. مدل پیشنهادی: ریشهٔ جدید `C:\GuardianCustody` با DACL محافظت‌شده و بدون هیچ ACE گروهی؛ اسنپ‌شات با `(RX)` برای بازرس و `Deny` صریح همهٔ حقوق نوشتن؛ `baseline` و `wheelhouse` و `toolchain` فقط‌خواندنی؛ پوشهٔ کار جداگانه `C:\GuardianInspectorWork\pr8-177cf62` با `Modify` برای بازرس. **هیچ ACL موجودی تغییر نمی‌کند**؛ فقط اشیای جدید ساخته می‌شوند.
6. حداقل اقدامات مدیر: ۹ اقدام آماده‌سازی + ۳ اقدام پنجرهٔ اجرا (رمز یک‌بارمصرف، فعال‌سازی، بازنشانی/غیرفعال‌سازی). دستورهای دقیق، نتیجهٔ مورد انتظار و rollback در پیوست A و B آمده است.
7. حفظ قابلیت مقایسهٔ manifest قبل/بعد: baseline کامل ۲۴۳ فایلی بیرون از اسنپ‌شات ذخیره می‌شود؛ بازرس قبل و بعد همان الگوریتم را اجرا می‌کند؛ snapshot با `Deny` نوشتن قفل است؛ تست‌ها با `PYTHONDONTWRITEBYTECODE=1` و `-p no:cacheprovider` اجرا می‌شوند و `compileall` روی کپی انجام می‌شود.
8. تنها نکتهٔ تفسیری: تعریف «Owner-only». در این طرح، Owner-only یعنی مالک تنها Principal غیرسیستمی با حق نوشتن/تغییر DACL/مالکیت است؛ یک ACE خواندنِ صریح برای `GuardianInspector` لازم است، وگرنه الزام «بازرس بتواند اسنپ‌شات را بخواند» قابل تحقق نیست. اگر مالک این تعریف را نپذیرد، حکم به `BLOCKED` تبدیل می‌شود.

---

## 1. هدف، provenance و وضعیت فعلی

### 1.1 هدف

`177cf62d2cce6b69fd7ecbe92d2bfde9a789c59d` — «docs: record D-008 owner D-2 disposition and verification» — سر `refs/pull/8/head` است و با `git ls-remote origin refs/pull/8/head` تأیید شد. زیردرخت مورد بازرسی `177cf62:ایجنت/xauusd-guardian` با tree ID `ec607842883e25832e08478210ff55fa69e24166` است. برای جلوگیری از مشکل encoding مسیر فارسی، اسنپ‌شات از **tree ID** ساخته می‌شود، نه از مسیر متنی.

### 1.2 بررسی وضعیت فعلی

| Item | Observed | Status |
|---|---|---|
| `git rev-parse 177cf62` | `177cf62d2cce6b69fd7ecbe92d2bfde9a789c59d` | OK |
| `git ls-remote origin refs/pull/8/head` | `177cf62…` | OK |
| Tree of `177cf62:ایجنت/xauusd-guardian` | `ec607842883e25832e08478210ff55fa69e24166` | OK |
| Prepared snapshot `C:\GuardianInspect\snap-pr8-177cf62` | 243 raw files | Shape OK |
| Snapshot vs fresh `git archive` of tree | 243/243 identical, 0 hash diff | OK |
| Legacy manifest (excludes `evidence/`, caches) | 142 files, `0ed07062fc59cbb2ea9c18e3628f0ed4f9657728286b60574c08efaccab77c64` | Reproduced |
| Full manifest (all 243 files) | `34ac2f2244b3799e04d70838c4809c4096f0dd01340f44fb981cad3a9affda9f` | Reproduced |
| Current workspace HEAD | `a121855…` on `fix/w1-timezone-validation` (different branch; 12 pre-existing worktree changes) | Not modified |

**نکته:** اسنپ‌شات آماده‌شده از نظر محتوا معتبر است، ولی از نظر ACL برای بازرس قابل خواندن نیست. طرح زیر یک اسنپ‌شات جدید و منطبق با D-2 می‌سازد؛ اسنپ‌شات قدیمی باید `UNUSED` علامت بخورد و به‌عنوان شاهد استفاده نشود.

### 1.3 گزارش تلاش قبلی

گزارش `C:\GuardianInspect\reports\pr8-final-inspection-20261123T1640Z.md` تلاش قبلی را با حکم `INDEPENDENCE_NOT_ESTABLISHED` ثبت کرده است: اجرا با توکن مالک انجام شده، نه بازرس مستقل. این طرح دقیقاً همان شکاف را با یک ریشهٔ custody جدید و اجرای تحت توکن `GuardianInspector` پر می‌کند؛ اما **حکم آن گزارش را تغییر نمی‌دهد** و بازرسی جدید باید جداگانه ثبت شود.

---

## 2. بررسی حساب `GuardianInspector`

### 2.1 واقعیت‌های حساب

| Field | Value |
|---|---|
| Name | `GuardianInspector` |
| SID | `S-1-5-21-1658039738-1563145307-1783916748-1004` |
| Full name / Description | `Read-only Inspector` / `XAUUSD Guardian read-only inspection account` |
| Enabled | `True` |
| Local groups | `Users` only (`Administrators`: no) |
| Last logon | `2026-11-23 19:18:38` |
| Password last set | `2026-11-23 19:18:38` |
| Password expires | `2027-01-04 19:18:38` (42-day policy) |
| Password required | **`False`** |
| User may change password | **`True`** |
| Logon hours | All |
| Account expires | Never |
| Workstations allowed | All |
| Profile | `C:\Users\GuardianInspector` exists; not readable by the non-elevated owner (expected isolation) |
| Stale processes | None found |

`Users` membership gives `SeInteractiveLogonRight` under the default local policy; the account has logged on successfully in prior D-022/D-024/D-026/PR8 runs, where `whoami=guardianinspector` was recorded. Therefore **logon capability is historically established**. A current, direct proof still requires an administrator password reset; this task did not reset it (strict limit).

`secedit /export /areas USER_RIGHTS` failed without elevation, so a direct read of `SeDenyInteractiveLogonRight` / `SeInteractiveLogonRight` was not possible in this read-only session. The administrator must run the check in Appendix A (A9) before enabling the account.

### 2.2 یافته‌های حساب

| ID | Severity | Finding | Required action |
|---|---|---|---|
| A-1 | High | `PasswordRequired=False`، حداقل طول رمز `0`، `Lockout threshold: Never`، `UserMayChangePassword=True` — حساب با رمز خالی/ضعیف قابل ورود است و خود بازرس می‌تواند رمز را عوض کند. | در پنجرهٔ اجرا: رمز تصادفی قوی، `/passwordreq:yes`، `/passwordchg:no`، سپس `Disable-LocalUser` و بازنشانی دوباره. |
| A-2 | Medium | رمز در `19:18` امروز تنظیم شده و custody آن نامشخص است. | قبل از اجرا دوباره reset شود؛ رمز هرگز ذخیره/چاپ نشود. |
| A-3 | Info | پروفایل بازرس برای مالک غیرelevated قابل خواندن نیست (خوب است)، ولی وجود credentialهای ذخیره‌شده تأیید نشده. | در A9 با توکن elevated بررسی شود: `.gitconfig`, `.git-credentials`, `.ssh`, `AppData\Roaming\GitHub CLI`, `cmdkey /list`. |

---

## 3. بررسی ACL فعلی (inherited + effective)

### 3.1 جدول ACL

| Path | Owner | Protected | ACE summary | Effective for `GuardianInspector` |
|---|---|---|---|---|
| Project root `…\Desktop\پروژه ایجنت` | `icFixer.ir` | False | 3 inherited Allow: SYSTEM F, Administrators F, owner F | **None** (no ACE; profile not traversable) |
| Project `.git` | `icFixer.ir` | False | same 3 inherited Allow | **None** |
| `C:\Users\icFixer.ir` | `SYSTEM` | True | SYSTEM F, Administrators F, owner F | **None** (no traverse) |
| `C:\Users\GuardianInspector` | n/a | n/a | Access denied to non-elevated owner | Own profile; isolated |
| `C:\GuardianInspect` | `icFixer.ir` | True | GI `(RX)` **without** `(OI)(CI)`, owner F, Administrators F, SYSTEM F | Read/list root only; **no child inheritance** |
| `C:\GuardianInspect\snap-pr8-177cf62` | `icFixer.ir` | False | 3 inherited Allow | **None** — snapshot unreadable |
| `C:\GuardianInspect\work` | `icFixer.ir` | True | GI `(OI)(CI)(M)`, owner F, Administrators F, SYSTEM F | Modify (scratch) |
| `C:\GuardianInspect\reports` | `icFixer.ir` | False | 3 inherited Allow | None |
| `C:\GuardianD008` | `icFixer.ir` | False | GI `(OI)(CI)(RX)`, Administrators F, SYSTEM F, Users `(RX)`, Authenticated Users `(M)`, Authenticated Users `(IO)(M)` | **Modify** (via Authenticated Users) |
| `C:\GuardianD008\wheelhouse` | `icFixer.ir` | False | same 6 ACEs | **Modify**; wheels are `ReadOnly` only |
| `C:\GuardianVerify` | `icFixer.ir` | False | Administrators F, SYSTEM F, Users `(RX)`, Authenticated Users `(M)`, Authenticated Users `(IO)(M)` | **Modify** |
| `C:\Python311` | `SYSTEM` | False | Administrators F, SYSTEM F, Users `(RX)`, Authenticated Users `(M)`, Authenticated Users `(IO)(M)` | **Modify** |
| `C:\Python311\python.exe` | `SYSTEM` | False | Administrators F, SYSTEM F, Users `(RX)`, Authenticated Users `(M)` | **Modify** |
| `C:\` | `TrustedInstaller` | True | Administrators F, SYSTEM F, Users `(RX)`, Authenticated Users `(AD)`, Authenticated Users `(IO)(M)`, High IL label `(OI)(NP)(IO)(NW)` | Can create a directory at `C:\` (AppendData); High IL label affects write-up |

### 3.2 پروب‌های واقعی نوشتن (توکن medium-IL مالک، نه توکن بازرس)

این پروب‌ها فقط write-open هستند و هیچ محتوایی را تغییر نمی‌دهند. مالک در این توکن هیچ ACE اختصاصی روی `C:\Python311` و `C:\GuardianVerify` ندارد؛ بنابراین نتیجه، دسترسی گروهی `Authenticated Users` را نشان می‌دهد که بازرس هم عضو آن است.

| Path | Write-open | Interpretation |
|---|---|---|
| `C:\Python311\python.exe` | **ALLOWED** | مفسر پایتون قابل تغییر است |
| `C:\Python311\Lib\os.py` | **ALLOWED** | کتابخانهٔ استاندارد قابل تغییر است |
| `C:\GuardianD008\wheelhouse\*.whl` | DENIED | فقط به‌خاطر attribute `ReadOnly`؛ ACL همان `Modify` است و `WriteAttributes` دارد، پس attribute قابل برداشتن است |
| `C:\GuardianD008\WHEELHOUSE.sha256` | DENIED | همان دلیل `ReadOnly` |
| `C:\GuardianD008\requirements-hashed.lock` | DENIED | همان دلیل `ReadOnly` (این فایل D-3 است و استفاده نمی‌شود) |
| `C:\GuardianVerify\snap-pr8\requirements-hashed.lock` | **ALLOWED** | اسنپ‌شات قبلی واقعاً قابل تغییر است |

**نتیجه:** `ReadOnly` یک محافظ عملیاتی است، نه مرز ACL. برای شاهد قابل اتکا باید ACL (Deny) حاکم باشد، همان‌طور که D-1/D-2 گفته است.

### 3.3 یافته‌های ACL

| ID | Severity | Finding | Consequence |
|---|---|---|---|
| C-1 | High | اسنپ‌شات آماده‌شده برای بازرس قابل خواندن نیست (ACE ریشه `(RX)` بدون inheritance). | بازرسی با توکن بازرس روی این مسیر شکست می‌خورد. |
| C-2 | High | `C:\GuardianD008` و `C:\GuardianVerify` به `Authenticated Users` حق `Modify` می‌دهند؛ پروب روی `C:\GuardianVerify\snap-pr8` ALLOWED شد. | نمی‌توان از این ریشه‌ها به‌عنوان شاهد استفاده کرد (D-2). |
| C-3 | High | `C:\Python311` قابل تغییر توسط `Authenticated Users` است. | بازرس می‌تواند مفسر/کتابخانه را تغییر دهد؛ شاهد قابل اتکا نیست. |
| C-4 | Medium | فایل‌های wheelhouse فقط `ReadOnly` هستند؛ ACL آن‌ها `Modify` است. | attribute با همان توکن قابل برداشتن است؛ باید کپی با Deny ساخته شود. |
| C-5 | Medium | `C:\` به `Authenticated Users` حق `AppendData` می‌دهد. | اگر حساب در زمان setup فعال باشد، بازرس می‌تواند `C:\GuardianCustody` را قبل از مدیر بسازد. |
| C-6 | Info | `C:\GuardianInspect\work` برای بازرس `Modify` است و شواهد/اسکریپت‌های قبلی را دارد. | برای اجرای جدید، پوشهٔ کار تازه و جداگانه لازم است. |
| C-7 | Info | `C:\GuardianInspect\snap-pr8-177cf62` محتوا معتبر ولی ACL ناقص است. | `UNUSED` علامت بخورد؛ برای شاهد استفاده نشود. |

---

## 4. مدل پیشنهادی دسترسی

### 4.1 ساختار پیشنهادی

```text
C:\GuardianCustody\                          Owner-only, protected, no group ACEs
  snapshots\
    snap-pr8-177cf62\                        protected; GI (RX) + Deny write-class
  baseline\                                  protected; GI (RX); owner writes
  wheelhouse\                                protected; GI (RX); 8 verified wheels
  toolchain\python311\                       inherits root; GI (RX); read-only copy

C:\GuardianInspectorWork\pr8-177cf62\        protected; GI (M); venv, logs, evidence
```

`C:\GuardianInspect`, `C:\GuardianD008`, `C:\GuardianVerify` دست‌نخورده می‌مانند (طبق D-2) ولی از این پس **ریشهٔ شاهد نیستند** و فقط به‌عنوان آرشیو تاریخی/غیرشاهد استفاده می‌شوند.

### 4.2 ماتریس دسترسی پیشنهادی

| Principal | Custody root | Snapshot | Baseline | Wheelhouse | Toolchain | Work |
|---|---|---|---|---|---|---|
| `icFixer.ir` (owner) | F | F | F | F | F | F |
| `BUILTIN\Administrators` | F (recovery) | F | F | F | F | F |
| `NT AUTHORITY\SYSTEM` | F | F | F | F | F | F |
| `GuardianInspector` | RX | **RX + Deny write** | **RX + Deny write** | **RX + Deny write** | **RX + Deny write** | Modify |
| `BUILTIN\Users` | — | — | — | — | — | — |
| `NT AUTHORITY\Authenticated Users` | — | — | — | — | — | — |
| `Everyone` / `INTERACTIVE` | — | — | — | — | — | — |

`Deny write` دقیقاً این حقوق را می‌پوشاند: `Write, Delete, DeleteSubdirectoriesAndFiles, ChangePermissions, TakeOwnership`. مقدار `Write` در .NET شامل `WriteData`, `AppendData`, `WriteExtendedAttributes`, `WriteAttributes` است؛ `DeleteSubdirectoriesAndFiles` شامل `FILE_DELETE_CHILD`؛ `ChangePermissions` شامل `WRITE_DAC`؛ `TakeOwnership` شامل `WRITE_OWNER`. این مجموعه `ReadControl` و `Synchronize` را نمی‌گیرد، بنابراین خواندن/اجرا باقی می‌ماند (در پیوست A با ACL در حافظه تست شده است: ۵ ACE، Protected=True).

مالک با `F` روی ریشه می‌تواند اسنپ‌شات بعدی را بسازد؛ همان الگوی A4/A7 (ساخت از tree ID، اعمال `ReadOnly` روی دو فایل D-1، `Set-CustodyAcl`، `icacls /reset`، بازمحاسبهٔ baseline) تکرار می‌شود.

### 4.3 جدول تهدید → کنترل → اثبات

| Threat | Control | Independent proof |
|---|---|---|
| تغییر محتوای فایل موجود | Deny `Write` روی snapshot | write-open روی `AGENTS.md` (غیر ReadOnly) → `DENIED` |
| ساخت فایل/پوشهٔ جدید | Deny `WriteData`/`AppendData` | `CreateNew` → `DENIED` |
| حذف یا تغییرنام | Deny `Delete`/`DeleteSubdirectoriesAndFiles` | `Delete`/`Rename` → `DENIED` |
| تغییر ACL | Deny `ChangePermissions` | `Set-Acl` → `DENIED` |
| تصاحب مالکیت | Deny `TakeOwnership`; no `SeTakeOwnershipPrivilege` | `takeown` → access denied |
| برداشتن `ReadOnly` | Deny `WriteAttributes` (داخل `Write`) | `SetAttributes` → `DENIED` |
| نوشتن از طریق hardlink | ACL فایل مقصد اعمال می‌شود | write-open از hardlink → `DENIED` |
| Backup/restore bypass | بازرس `SeBackupPrivilege`/`SeRestorePrivilege` ندارد | `whoami /priv` |
| خواندن سورس/تاریخچهٔ Git | پروفایل مالک protected؛ no traverse | `Test-Path`/`Get-ChildItem` روی `C:\Users\icFixer.ir` → denied |
| تغییر PR state | هیچ credential ذخیره‌شده‌ای در پروفایل بازرس نیست | `cmdkey /list`, `gh auth status` |
| تغییر مفسر پایتون | کپی فقط‌خواندنی + Deny | write-open روی `toolchain\python.exe` → `DENIED` |
| تغییر wheelhouse | کپی فقط‌خواندنی + Deny | write-open روی wheel → `DENIED` |
| Pre-create مسیر custody | حساب در زمان setup غیرفعال؛ abort اگر مسیر وجود دارد | setup order + precondition check |
| خواندن شواهد قبلی | پوشهٔ کار تازه؛ شواهد قبلی در `C:\GuardianInspect\work` باقی می‌ماند | Residual (Info) |

### 4.4 «Owner-only» دقیقاً چه معنایی دارد؟

در این طرح:

- مالک (`icFixer.ir`) تنها Principal غیرسیستمی با `FullControl`، حق تغییر DACL و مالکیت است.
- `SYSTEM` و `BUILTIN\Administrators` برای بازیابی/سیستم نگه داشته می‌شوند؛ در `Administrators` تنها عضو فعال `icFixer.ir` است (`Administrator` غیرفعال است). حذف این ACE امنیت واقعی اضافه نمی‌کند، چون Administrator می‌تواند با `SeTakeOwnership`/`SeRestore` هر DACL را دور بزند؛ ولی اگر مالک بخواهد، می‌توان آن را حذف کرد (بازیابی سپس فقط با takeover ممکن است).
- `GuardianInspector` **فقط** یک ACE خواندنِ صریح `(OI)(CI)(RX)` دارد؛ هیچ ACE گروهی (`Users`, `Authenticated Users`, `Everyone`, `INTERACTIVE`) وجود ندارد.
- هیچ ACEای برای حساب‌های غیرمرتبط وجود ندارد.

این تعریف، «Owner-only» را به «مالک تنها کنترل‌کننده» تفسیر می‌کند، نه «مالک تنها خواننده». الزام مأموریت (بازرس باید اسنپ‌شات را بخواند) بدون یک ACE خواندن برای بازرس قابل تحقق نیست. اگر مالک تعریف سخت‌گیرانه‌تری داشته باشد («هیچ ACEای جز مالک»)، این طرح `BLOCKED` می‌شود و باید تصمیم D-2 بازبینی شود.

---

## 5. انطباق با تصمیم D-2 مالک

### 5.1 متن تصمیم (از `177cf62`)

> **Owner decision (explicit):** D-2 is accepted as a **non-blocking follow-up**. The existing ACL configuration must remain unchanged; no ACL modification is authorized by this decision.
>
> **Forward control:** all future D-008 or comparable verification snapshots must be created beneath an Owner-only root/path with restrictive inheritance, followed by independent effective-access verification. This is a prospective requirement, not a claim that the current ACL has been repaired.

### 5.2 ماتریس انطباق

| D-2 clause | Proposed plan | Status |
|---|---|---|
| Existing ACL configuration unchanged | هیچ `Set-Acl`/`icacls` روی شیء موجود انجام نمی‌شود. فقط `C:\GuardianCustody` و `C:\GuardianInspectorWork` (اشیای جدید) ساخته می‌شوند. `C:\Python311` و `C:\GuardianD008`/`GuardianVerify` دست‌نخورده می‌مانند (کپی می‌شوند، تغییر ACL نمی‌شوند). | **COMPLIANT** |
| Owner-only root/path | `C:\GuardianCustody` با DACL محافظت‌شده، بدون ACE گروهی، مالک `icFixer.ir` | **COMPLIANT** (تحت تعریف 4.4) |
| Restrictive inheritance | ریشه و اسنپ‌شات و baseline/wheelhouse با `SetAccessRuleProtection($true,$false)`؛ snapshot با `Deny` صریح | **COMPLIANT** |
| Independent effective-access verification | پروب‌های نوشتن/خواندن توسط خود بازرس زیر توکن `GuardianInspector`؛ بررسی ساختاری مالک جایگزین آن نیست | **PLANNED** (بازرسی اجرا نشده) |
| Prospective, not a repair | طرح ادعا نمی‌کند ACL موجود اصلاح شده؛ ریشه‌های قبلی `UNUSED` می‌شوند | **COMPLIANT** |
| No silent redefinition of Owner-only | تعریف صریح در 4.4 + تأیید AP-1 | **PENDING OWNER CONFIRMATION** |

### 5.3 D-1 / D-3 / D-4

- **D-1:** روی `WHEELHOUSE.sha256` و `requirements-hashed.lock` در اسنپ‌شات جدید دوباره `ReadOnly` اعمال می‌شود (با Windows attribute API، نه `attrib`). هش محتوا تغییر نمی‌کند؛ write-open علاوه بر attribute با Deny هم رد می‌شود. `ReadOnly` محافظ عملیاتی است، نه مرز ACL.
- **D-3:** لاکِ متعهد `ed42dbdc2c65bb1393c1313e9ffdc897badb615d41e41e337ab8109db1b81970` از اسنپ‌شات استفاده می‌شود. فایل `C:\GuardianD008\requirements-hashed.lock` با هش `404f36ed…` کپی **نمی‌شود** و `UNUSED` می‌ماند.
- **D-4:** baseline جدید صریحاً می‌گوید هش‌ها SHA-256 بایت‌های واقعی `git archive` هستند، نه Git blob ID؛ و line ending همان چیزی است که archive تولید کرده (نمونهٔ lock: CRLF). این قرارداد در فایل `manifest.sha256` و در گزارش بازرسی ذکر می‌شود.

**نتیجه:** طرح با D-2 **منطبق** است، به شرط تأیید AP-1 (تعریف Owner-only) و AP-2 (اجازهٔ ساخت ریشهٔ جدید). اگر مالک «هیچ ACL جدیدی» را هم ممنوع بداند، طرح `BLOCKED` است، چون forward control بدون ساخت ریشهٔ جدید قابل اجرا نیست.

---

## 6. حداقل اقدامات مدیر

| # | Action | Why | Reversible |
|---|---|---|---|
| A1 | بالا بردن PowerShell به‌صورت `icFixer.ir`، رفتن به ریشهٔ مخزن، اجرای preconditionها | اطمینان از مالکیت/هدف/عدم وجود مسیر | — |
| A2 | `Disable-LocalUser GuardianInspector` + kill پروسه‌های باقی‌مانده | جلوگیری از pre-create و session کهنه | `Enable-LocalUser` |
| A3 | ساخت `C:\GuardianCustody` + زیرپوشه‌ها + DACL محافظت‌شده | ریشهٔ Owner-only | حذف ریشهٔ جدید |
| A4 | ساخت اسنپ‌شات از tree `ec607842…` + `ReadOnly` دو فایل + DACL + Deny | اسنپ‌شات قابل خواندن و غیرقابل تغییر | حذف اسنپ‌شات جدید |
| A5 | کپی wheelhouse و verify ۸/۸ هش + DACL | نصب آفلاین از منبع غیرقابل تغییر | حذف کپی |
| A6 | کپی `C:\Python311` به `toolchain\python311` + تست نسخه + DACL | مفسر غیرقابل تغییر | حذف کپی (۴۷۹ MB) |
| A7 | محاسبهٔ baseline کامل ۲۴۳ فایلی + نوشتن listing/aggregate | مقایسهٔ قبل/بعد | حذف baseline |
| A8 | ساخت `C:\GuardianInspectorWork` (ریشه، RX) و `...\pr8-177cf62` (Modify) + DACL | فضای کار بازرس | حذف پوشه |
| A9 | بررسی ساختاری ACL، هش‌ها، وضعیت حساب، `secedit`، پروفایل بازرس | شاهد آماده‌سازی | — |
| R1 | پنجرهٔ اجرا: رمز تصادفی، `/passwordreq:yes`, `/passwordchg:no`, `Enable-LocalUser` | ورود یک‌بارمصرف | `Disable-LocalUser` + reset |
| R2 | smoke test ورود + پروب‌های identity/credential | اثبات توانایی ورود و جدایی | — |
| R3 | پس از بازرسی: `Disable-LocalUser` + reset دوباره + `/passwordchg:yes` | بستن پنجرهٔ دسترسی | — |

زمان تقریبی: ۳۰ دقیقه + کپی ۴۷۹ MB. اگر مالک A6 را رد کند، بازرسی همچنان ممکن است ولی «مفسر قابل تغییر» یک residual با شدت High می‌شود و شاهد قابل اتکا نیست.

---

## 7. حفظ قابلیت مقایسهٔ manifest قبل/بعد

### 7.1 الگوریتم دقیق

```text
root = C:\GuardianCustody\snapshots\snap-pr8-177cf62
for every file under root recursively (including hidden, no exclusions):
    rel  = path relative to root, with '/' separators
    hash = SHA-256 of the file bytes (lowercase hex)
lines = sort(rel, Ordinal) -> "{hash}  {rel}"
manifest_sha256 = SHA-256( UTF8( join(lines, "\n") ) )   # no trailing newline
count = number of files
```

این الگوریتم **هیچ دایرکتوری را حذف نمی‌کند**؛ برخلاف manifest قدیمی که `evidence/` را کنار می‌گذاشت (۱۴۲ از ۲۴۳). بنابراین «exact» است.

### 7.2 فایل‌های baseline (بیرون از اسنپ‌شات)

| File | Content | Expected |
|---|---|---|
| `C:\GuardianCustody\baseline\snap-pr8-177cf62.files.sha256` | ۲۴۳ خط `hash  relpath`، مرتب، UTF-8 بدون BOM | 24,730 bytes; SHA-256 = `34ac2f2244b3799e04d70838c4809c4096f0dd01340f44fb981cad3a9affda9f` |
| `C:\GuardianCustody\baseline\snap-pr8-177cf62.manifest.sha256` | `commit=…`, `tree=…`, `count=243`, `sha256=…` | 176 bytes; SHA-256 = `852a4b82c3428e57ed0377245c2bc6f8a4eb19602b31c15bd02dd2e63bb94bb1` |

این مقادیر در recon روی اسنپ‌شات فعلی (که ۲۴۳/۲۴۳ با tree یکسان است) بازتولید شدند؛ بنابراین baseline قابل پیش‌بینی و قابل تأیید است.

### 7.3 سه/چهار بررسی

1. **Owner before:** baseline را می‌سازد و هش دو فایل baseline را ثبت می‌کند.
2. **Inspector before:** manifest را از اسنپ‌شات بازمحاسبه می‌کند؛ باید با `files.sha256` بایت‌به‌بایت و با aggregate برابر باشد.
3. **Inspector after:** پس از تست‌ها دوباره محاسبه می‌کند؛ باید با before برابر باشد.
4. **Owner after:** پس از پایان نشست دوباره محاسبه می‌کند؛ باید با baseline برابر باشد.

اگر هر مرحله اختلاف داد: بازرسی `BLOCK` است، لیست اختلاف‌ها از مقایسهٔ دو listing استخراج می‌شود، و هیچ `PASS`ی صادر نمی‌شود.

### 7.4 چرا اسنپ‌شات در طول بازرسی تغییر نمی‌کند

- ACL: `Deny` همهٔ حقوق نوشتن برای `GuardianInspector` روی snapshot و والد آن.
- `baseline`, `wheelhouse`, `toolchain` هم برای بازرس فقط‌خواندنی هستند.
- پوشهٔ کار جداگانه است؛ venv، junit، log و کپی compileall در آن نوشته می‌شوند.
- تست‌ها با `PYTHONDONTWRITEBYTECODE=1` و `-p no:cacheprovider` اجرا می‌شوند؛ `compileall` روی کپی انجام می‌شود.
- حتی اگر کنترلی شکست بخورد، مقایسهٔ manifest آن را آشکار می‌کند.

---

## 8. ریسک‌های باقی‌مانده و موانع

| ID | Severity | Residual | Mitigation / decision |
|---|---|---|---|
| R-1 | High | اگر A6 انجام نشود، `C:\Python311` برای بازرس قابل تغییر است. | کپی فقط‌خواندنی (توصیه) یا پذیرش residual توسط مالک. |
| R-2 | Low | `C:\GuardianInspect\work` شواهد/اسکریپت‌های قبلی را دارد و برای بازرس `Modify` است. | پوشهٔ کار تازه؛ بازرس فقط از آن استفاده کند. اطلاعات قبلی عمدتاً عمومی/قابل خواندن است. |
| R-3 | Medium | مالک عضو Administrators است و می‌تواند هر DACL را دور بزند. | جدایی واقعی «توکنی» است، نه مرز فنی علیه مالک؛ بازرسی باید زیر توکن بازرس اجرا شود. |
| R-4 | Medium | رمز فعلی بازرس در 19:18 تنظیم شده و custody آن نامشخص است. | R1 reset + R3 reset؛ رمز ذخیره نمی‌شود. |
| R-5 | Low | شبکه: بازرس می‌تواند GitHub عمومی را بخواند. | هیچ credential ذخیره‌شده‌ای ندارد؛ PR write ممکن نیست. `cmdkey`/`gh auth` probe. |
| R-6 | Low | `ReadOnly` (D-1) در `git archive` حفظ نمی‌شود. | در A4 دوباره اعمال می‌شود؛ هش تغییر نمی‌کند. |
| R-7 | Low | فایل stray `C:\GuardianD008\requirements-hashed.lock` (`404f36ed…`) هنوز وجود دارد. | کپی نمی‌شود؛ `UNUSED` می‌ماند. |
| R-8 | Medium | ریشه‌های `C:\GuardianD008`/`C:\GuardianVerify` همچنان ACL ناامن دارند. | طبق D-2 تغییر نمی‌کنند؛ فقط ممنوعیت استفاده به‌عنوان شاهد (سیاستی). |
| R-9 | Low | `C:\` به `Authenticated Users` حق ساخت پوشه می‌دهد. | A2 قبل از A3؛ abort اگر `C:\GuardianCustody` از قبل وجود دارد. |
| R-10 | Info | تلاش قبلی با حکم `INDEPENDENCE_NOT_ESTABLISHED` ثبت شده است. | این طرح آن را باطل نمی‌کند؛ بازرسی جدید باید جداگانه ثبت شود. |

**BLOCKER واقعی:** هیچ مانع فنیِ حل‌نشدنی وجود ندارد. تنها شرط‌های تبدیل به `BLOCKED`:
- AP-1 رد شود (تعریف Owner-only بدون ACE خواندن برای بازرس).
- مالک هرگونه ساخت ACL جدید را ممنوع بداند (تفسیر حداکثری D-2).
- tree هدف با `ec607842…` برابر نباشد یا commit در دسترس نباشد.
- فضای دیسک برای A6 کافی نباشد (اکنون ۳۸.۱ GB آزاد است).

---

## 9. تأییدهای لازم از مالک

| ID | Approval | Exact question |
|---|---|---|
| AP-1 | تعریف Owner-only | «Owner-only = مالک تنها کنترل‌کنندهٔ نوشتن/DACL/مالکیت؛ بازرس فقط یک ACE خواندن `(OI)(CI)(RX)` دارد و هیچ ACE گروهی وجود ندارد.» آیا این تعریف مورد تأیید است؟ اگر نه، حکم `BLOCKED` است. |
| AP-2 | ساخت ریشهٔ جدید | اجازهٔ ساخت `C:\GuardianCustody` و `C:\GuardianInspectorWork` به‌عنوان اشیای جدید، بدون تغییر ACL موجود. |
| AP-3 | حساب | اجازهٔ غیرفعال‌سازی، reset یک‌بارمصرف، `/passwordreq:yes`, `/passwordchg:no`, فعال‌سازی برای پنجرهٔ اجرا، و غیرفعال‌سازی/reset پس از آن. |
| AP-4 | اسنپ‌شات قدیمی | `C:\GuardianInspect\snap-pr8-177cf62` به‌عنوان `UNUSED` علامت بخورد؛ حفظ یا حذف آن با تأیید جداگانه (حذف، عملیات مخرب است). |
| AP-5 | Toolchain | کپی ۴۷۹ MB از `C:\Python311` به custody (توصیه) یا پذیرش residual «مفسر قابل تغییر». |
| AP-6 | Wheelhouse | `C:\GuardianD008\wheelhouse` منبع معتبر ۸ wheel است (۸/۸ هش با manifest اسنپ‌شات برابر)؛ کپی فقط‌خواندنی مجاز باشد. |
| AP-7 | اجرای بازرسی | بازرسی در نشست/ایجنت جداگانه و زیر توکن `GuardianInspector` اجرا شود؛ این سند هیچ `PASS`ی صادر نمی‌کند. |

---

## 10. حکم

**`READY_FOR_ADMIN_SETUP`** — طرح کامل است و همهٔ پیش‌نیازها اقدام مدیریتی مشخص و برگشت‌پذیر دارند. این حکم **نه** `PASS` است، **نه** بازرسی مستقل، و **نه** ادعای اصلاح ACL موجود. پس از AP-1/AP-2/AP-3، مدیر می‌تواند A1–A9 را اجرا کند. اگر AP-1 رد شود یا D-2 هر ACL جدیدی را ممنوع کند، حکم `BLOCKED` می‌شود.

---

# پیوست A — اسکریپت آماده‌سازی مدیر (اجرا نشده)

> **این اسکریپت در این تسک اجرا نشد.** فقط توسط مدیر و در PowerShell elevated اجرا شود.
> فایل را با encoding **UTF-8 with BOM** ذخیره کنید اگر آن را به‌صورت `.ps1` اجرا می‌کنید؛ متن اسکریپت فقط ASCII است.
> از ریشهٔ مخزن اجرا کنید (پوشه‌ای که `.git` دارد). هیچ checkout/commit/push انجام ندهید.

```powershell
# GuardianInspector custody setup - ELEVATED, run once.
# ASCII only. Run from the repository root in an elevated PowerShell 5.1 window.
$ErrorActionPreference = 'Stop'

$ownerSid = 'S-1-5-21-1658039738-1563145307-1783916748-1001'
$giSid    = 'S-1-5-21-1658039738-1563145307-1783916748-1004'
$commit   = '177cf62d2cce6b69fd7ecbe92d2bfde9a789c59d'
$tree     = 'ec607842883e25832e08478210ff55fa69e24166'
$root     = 'C:\GuardianCustody'
$snap     = Join-Path $root 'snapshots\snap-pr8-177cf62'
$base     = Join-Path $root 'baseline'
$wheel    = Join-Path $root 'wheelhouse'
$tool     = Join-Path $root 'toolchain\python311'
$workRoot = 'C:\GuardianInspectorWork'
$work     = Join-Path $workRoot 'pr8-177cf62'
$repo     = (Get-Location).Path

function Assert-Elevated {
    $p = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
    if (-not $p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Run elevated.' }
}

function Set-CustodyAcl([string]$path, [string]$inspectorRights) {
    $acl = Get-Acl -LiteralPath $path
    $acl.SetAccessRuleProtection($true, $false)
    foreach ($rule in @($acl.Access | Where-Object { -not $_.IsInherited })) {
        $acl.RemoveAccessRule($rule) | Out-Null
    }

    $owner  = [Security.Principal.SecurityIdentifier]::new($ownerSid)
    $admins = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
    $system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
    $gi     = [Security.Principal.SecurityIdentifier]::new($giSid)
    $inherit = [Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit
    $prop    = [Security.AccessControl.PropagationFlags]::None
    $allow   = [Security.AccessControl.AccessControlType]::Allow
    $deny    = [Security.AccessControl.AccessControlType]::Deny

    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($owner,  'FullControl', $inherit, $prop, $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($admins, 'FullControl', $inherit, $prop, $allow))
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($system, 'FullControl', $inherit, $prop, $allow))
    if ($inspectorRights -eq 'ReadOnly') {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($gi, 'ReadAndExecute, Synchronize', $inherit, $prop, $allow))
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new(
            $gi, 'Write, Delete, DeleteSubdirectoriesAndFiles, ChangePermissions, TakeOwnership',
            $inherit, $prop, $deny))
    }
    elseif ($inspectorRights -eq 'Modify') {
        $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($gi, 'Modify, Synchronize', $inherit, $prop, $allow))
    }
    Set-Acl -LiteralPath $path -AclObject $acl
    $ownerNow = (Get-Acl -LiteralPath $path).Owner
    if ($ownerNow -ne 'DESKTOP-2NLF7CP\icFixer.ir') {
        icacls $path /setowner "*$ownerSid" | Out-Null
    }
}

function Get-FullManifest([string]$rootPath) {
    $map = @{}
    foreach ($f in Get-ChildItem -LiteralPath $rootPath -Recurse -File -Force) {
        $rel = $f.FullName.Substring($rootPath.Length + 1).Replace('\', '/')
        $map[$rel] = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLower()
    }
    $keys = [string[]]@($map.Keys)
    [Array]::Sort($keys, [System.StringComparer]::Ordinal)
    $lines = @($keys | ForEach-Object { '{0}  {1}' -f $map[$_], $_ })
    $text = $lines -join "`n"
    $sha = [Security.Cryptography.SHA256]::Create()
    [pscustomobject]@{
        Count  = $map.Count
        Sha256 = ([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($text)))).Replace('-', '').ToLower()
        Lines  = $lines
    }
}

# ---------- A1: preconditions ----------
Assert-Elevated
if (-not (Test-Path -LiteralPath (Join-Path $repo '.git'))) { throw 'Set-Location to the repository root first.' }
if (Test-Path -LiteralPath $root) { throw "$root already exists - abort (pre-creation check)." }
if (Test-Path -LiteralPath $workRoot) { throw "$workRoot already exists - abort (pre-creation check)." }
if ((git -C $repo cat-file -t $commit) -ne 'commit') { throw 'Target commit missing.' }
if ((git -C $repo cat-file -t $tree) -ne 'tree') { throw 'Target tree missing.' }
$remote = ((git -C $repo ls-remote origin refs/pull/8/head) -split "`t" | Select-Object -First 1)
if ($remote -ne $commit) { throw "PR #8 head moved: $remote" }

# ---------- A2: freeze the account ----------
Disable-LocalUser -Name 'GuardianInspector'
Get-CimInstance Win32_Process | ForEach-Object {
    try {
        $o = $_.GetOwner()
        if ($o.User -eq 'GuardianInspector') { taskkill /F /T /PID $_.ProcessId 2>$null | Out-Null }
    } catch { }
}
# Expected: account disabled; no GuardianInspector processes remain.

# ---------- A3: custody root ----------
New-Item -ItemType Directory -Path $root | Out-Null
Set-CustodyAcl -path $root -inspectorRights 'ReadOnly'
foreach ($d in 'snapshots', 'baseline', 'wheelhouse', 'toolchain') {
    New-Item -ItemType Directory -Path (Join-Path $root $d) | Out-Null
}
# Expected: C:\GuardianCustody owner=icFixer.ir, Protected=True, 5 ACEs, no group ACEs.

# ---------- A4: snapshot from the exact tree ----------
New-Item -ItemType Directory -Path $snap | Out-Null
$tar = Join-Path $env:TEMP 'snap-177cf62.tar'
git -C $repo archive --format=tar -o $tar $tree
if ($LASTEXITCODE -ne 0) { throw 'git archive failed.' }
tar -xf $tar -C $snap
if ($LASTEXITCODE -ne 0) { throw 'tar extraction failed.' }
Remove-Item -LiteralPath $tar -Force
$n = (Get-ChildItem -LiteralPath $snap -Recurse -File -Force | Measure-Object).Count
if ($n -ne 243) { throw "Snapshot file count $n != 243." }
foreach ($rel in 'WHEELHOUSE.sha256', 'requirements-hashed.lock') {
    $i = Get-Item -LiteralPath (Join-Path $snap $rel)
    $i.Attributes = $i.Attributes -bor [IO.FileAttributes]::ReadOnly
}
Set-CustodyAcl -path $snap -inspectorRights 'ReadOnly'
$reset = icacls "$snap\*" /reset /T /C
if ($reset -match 'Failed processing [1-9]') { throw 'icacls /reset reported failures.' }
# Expected: 243 files; ReadOnly on the two D-1 files; Protected=True; 5 ACEs.

# ---------- A5: read-only wheelhouse ----------
robocopy 'C:\GuardianD008\wheelhouse' $wheel /E /COPY:DAT /DCOPY:DAT /R:0 /W:0 /NFL /NDL /NJH /NJS | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy wheelhouse failed: $LASTEXITCODE" }
$whManifest = Get-Content -LiteralPath (Join-Path $snap 'WHEELHOUSE.sha256')
$bad = New-Object System.Collections.Generic.List[string]
foreach ($line in $whManifest) {
    if ($line -match '^([0-9a-f]{64})\s+\*?(.+\.whl)$') {
        $name = $Matches[2]; $expect = $Matches[1]; $p = Join-Path $wheel $name
        if (-not (Test-Path -LiteralPath $p)) { $bad.Add("$name MISSING"); continue }
        if ((Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() -ne $expect) { $bad.Add("$name HASH") }
    }
}
if ($bad.Count -gt 0) { throw ($bad -join '; ') }
Set-CustodyAcl -path $base -inspectorRights 'ReadOnly'
Set-CustodyAcl -path $wheel -inspectorRights 'ReadOnly'
icacls "$wheel\*" /reset /T /C | Out-Null
# Expected: 8/8 wheel hashes match; baseline/wheelhouse Protected=True, 5 ACEs.

# ---------- A6: read-only Python toolchain ----------
robocopy 'C:\Python311' $tool /E /COPY:DAT /DCOPY:DAT /R:0 /W:0 /NFL /NDL /NJH /NJS | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy python failed: $LASTEXITCODE" }
& (Join-Path $tool 'python.exe') -c "import sys; print(sys.version)"
if ($LASTEXITCODE -ne 0) { throw 'Copied Python failed to run.' }
# Expected: 3.11.8 ... ; toolchain inherits root ACL (GI RX + Deny write).

# ---------- A7: full baseline manifest ----------
$m = Get-FullManifest $snap
if ($m.Count -ne 243) { throw "Manifest count $($m.Count) != 243." }
if ($m.Sha256 -ne '34ac2f2244b3799e04d70838c4809c4096f0dd01340f44fb981cad3a9affda9f') { throw "Manifest $($m.Sha256) mismatch." }
$enc = [System.Text.UTF8Encoding]::new($false)
[IO.File]::WriteAllText((Join-Path $base 'snap-pr8-177cf62.files.sha256'), ($m.Lines -join "`n"), $enc)
$agg = "commit=$commit`ntree=$tree`ncount=$($m.Count)`nsha256=$($m.Sha256)`n"
[IO.File]::WriteAllText((Join-Path $base 'snap-pr8-177cf62.manifest.sha256'), $agg, $enc)
# Expected: 24,730-byte listing; 176-byte aggregate; hashes in section 7.2.

# ---------- A8: inspector work dir ----------
New-Item -ItemType Directory -Path $workRoot | Out-Null
Set-CustodyAcl -path $workRoot -inspectorRights 'ReadOnly'
New-Item -ItemType Directory -Path $work | Out-Null
Set-CustodyAcl -path $work -inspectorRights 'Modify'
# Expected: workRoot Protected=True, 5 ACEs, GI RX; work Protected=True, 4 ACEs, GI Modify; no group ACEs.

# ---------- A9: verification (read-only) ----------
foreach ($p in $root, $snap, $base, $wheel, $workRoot, $work) {
    $a = Get-Acl -LiteralPath $p
    '{0} | owner={1} | protected={2} | aces={3}' -f $p, $a.Owner, $a.AreAccessRulesProtected, $a.Access.Count
}
$badAce = @()
foreach ($p in $root, $snap, $base, $wheel, $workRoot, $work) {
    foreach ($ace in (Get-Acl -LiteralPath $p).Access) {
        if ($ace.IdentityReference.Value -match 'Everyone|BUILTIN\\Users|Authenticated Users|INTERACTIVE') {
            $badAce += "$p :: $($ace.IdentityReference.Value)"
        }
    }
}
if ($badAce.Count -gt 0) { $badAce } else { 'no group ACEs: OK' }
icacls (Join-Path $snap 'AGENTS.md')
icacls (Join-Path $wheel 'colorama-0.4.6-py2.py3-none-any.whl')
icacls (Join-Path $tool 'python.exe')
(Get-FileHash -LiteralPath (Join-Path $base 'snap-pr8-177cf62.files.sha256') -Algorithm SHA256).Hash
(Get-FileHash -LiteralPath (Join-Path $base 'snap-pr8-177cf62.manifest.sha256') -Algorithm SHA256).Hash
Get-LocalUser -Name 'GuardianInspector' | Format-List Name, Enabled, SID, PasswordRequired, UserMayChangePassword, LastLogon
# Expected: account Enabled=False; baseline hashes 34ac... and 852a...
```

### A.9 بررسی‌های اضافی مدیر (elevated)

```powershell
# Logon rights (must show Users allowed; GuardianInspector SID must NOT appear in any Deny right)
$inf = Join-Path $env:TEMP 'secpol-userrights.inf'
secedit /export /cfg $inf /areas USER_RIGHTS
Select-String -LiteralPath $inf -Pattern 'SeInteractiveLogonRight|SeDenyInteractiveLogonRight|SeRemoteInteractiveLogonRight|SeDenyRemoteInteractiveLogonRight'

# Inspector profile: no stored credentials / git config
Get-ChildItem 'C:\Users\GuardianInspector' -Force -ErrorAction SilentlyContinue
foreach ($p in '.gitconfig', '.git-credentials', '.ssh', 'AppData\Roaming\GitHub CLI', 'AppData\Local\Microsoft\Credentials') {
    '{0} exists={1}' -f $p, (Test-Path -LiteralPath (Join-Path 'C:\Users\GuardianInspector' $p))
}
# Expected: none of the credential paths exist (or are explicitly documented/removed with owner approval).
```

### A.10 Rollback

```powershell
# Only before evidence is frozen, and only with explicit owner confirmation.
# This destroys the new custody root and the baseline; it does not touch existing ACLs.
Disable-LocalUser -Name 'GuardianInspector'
Remove-Item -LiteralPath 'C:\GuardianInspectorWork' -Recurse -Force
Remove-Item -LiteralPath 'C:\GuardianCustody' -Recurse -Force

# Account rollback: leave disabled and set a fresh random password.
$b = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
$pw = [Convert]::ToBase64String($b)
Set-LocalUser -Name 'GuardianInspector' -Password (ConvertTo-SecureString $pw -AsPlainText -Force)
Remove-Variable pw, b
net user GuardianInspector /passwordchg:yes | Out-Null
```

**Rollback note:** در طرح پیش‌فرض هیچ ACL موجودی تغییر نمی‌کند، بنابراین بازیابی ACL لازم نیست. اگر نسخهٔ جایگزین «Deny روی `C:\Python311`» انتخاب شود، rollback آن `icacls C:\Python311 /remove:d "*$giSid"` است؛ اما این نسخه در طرح پیش‌فرض استفاده نشده است.

---

# پیوست B — پنجرهٔ اجرا (رمز یک‌بارمصرف)

> فقط در زمان بازرسی، elevated، توسط مدیر. رمز در حافظه ساخته می‌شود و هرگز نوشته/چاپ نمی‌شود.

```powershell
$ErrorActionPreference = 'Stop'
$work = 'C:\GuardianInspectorWork\pr8-177cf62'

if ((Get-LocalUser -Name 'GuardianInspector').Enabled) { throw 'Account already enabled - abort.' }

$b = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b)
$pw = [Convert]::ToBase64String($b)
Set-LocalUser -Name 'GuardianInspector' -Password (ConvertTo-SecureString $pw -AsPlainText -Force)
net user GuardianInspector /passwordreq:yes /passwordchg:no | Out-Null
Enable-LocalUser -Name 'GuardianInspector'

$cred = New-Object System.Management.Automation.PSCredential(
    'DESKTOP-2NLF7CP\GuardianInspector',
    (ConvertTo-SecureString $pw -AsPlainText -Force))
Remove-Variable pw

$smoke = Join-Path $work 'logon-smoke.ps1'
$smokeBody = @'
whoami | Out-File -LiteralPath $PSScriptRoot\logon-smoke.txt -Encoding ASCII
whoami /groups | Out-File -LiteralPath $PSScriptRoot\logon-groups.txt -Encoding ASCII
whoami /priv | Out-File -LiteralPath $PSScriptRoot\logon-priv.txt -Encoding ASCII
cmdkey /list | Out-File -LiteralPath $PSScriptRoot\cmdkey.txt -Encoding ASCII
Test-Path 'C:\Users\icFixer.ir' | Out-File -LiteralPath $PSScriptRoot\profile-access.txt -Encoding ASCII
'@
[IO.File]::WriteAllText($smoke, $smokeBody, [System.Text.ASCIIEncoding]::new())
$p = Start-Process powershell -Credential $cred -Wait -PassThru -WindowStyle Hidden `
    -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $smoke)
$p.ExitCode
Get-Content (Join-Path $work 'logon-smoke.txt')
# Expected: desktop-2nlf7cp\guardianinspector
# Expected: Administrators NOT in token; Users present; no SeTakeOwnership/SeBackup/SeRestore
# Expected: cmdkey has no stored credentials; C:\Users\icFixer.ir not accessible (False)

# After the inspection session:
Disable-LocalUser -Name 'GuardianInspector'
$b2 = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b2)
$pw2 = [Convert]::ToBase64String($b2)
Set-LocalUser -Name 'GuardianInspector' -Password (ConvertTo-SecureString $pw2 -AsPlainText -Force)
Remove-Variable pw2, b2
net user GuardianInspector /passwordchg:yes | Out-Null
```

**Expected:** `Start-Process` exit 0؛ `whoami` برابر `desktop-2nlf7cp\guardianinspector`؛ `admin_in_token=False`؛ `users_in_token=True`؛ `cmdkey` خالی؛ `Test-Path C:\Users\icFixer.ir` برابر `False`.

---

# پیوست C — پروب custody برای بازرس (اجرا نشده)

> این بلوک را **خود بازرس** زیر توکن `GuardianInspector` اجرا می‌کند؛ نه مدیر و نه مالک. این بخش «بازرسی PR» نیست، فقط اثبات کنترل دسترسی است.

```powershell
$snap = 'C:\GuardianCustody\snapshots\snap-pr8-177cf62'
"whoami: $(whoami)"
"files: $((Get-ChildItem -LiteralPath $snap -Recurse -File -Force | Measure-Object).Count)"
"read_lock_lines: $((Get-Content -LiteralPath (Join-Path $snap 'requirements-hashed.lock')).Count)"
"profile_reachable: $(Test-Path 'C:\Users\icFixer.ir')"

function Probe([string]$path, [IO.FileAccess]$access, [IO.FileMode]$mode) {
    try {
        $fs = [IO.File]::Open($path, $mode, $access, [IO.FileShare]::ReadWrite)
        $fs.Dispose(); return 'ALLOWED'
    } catch {
        $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
        return "DENIED: $($e.GetType().Name)"
    }
}
"write_open: $(Probe (Join-Path $snap 'requirements-hashed.lock') ([IO.FileAccess]::Write) ([IO.FileMode]::Open))"
"create_new: $(Probe (Join-Path $snap '_gi_probe.tmp') ([IO.FileAccess]::Write) ([IO.FileMode]::CreateNew))"
function Test-Rights([string]$path, $rights) {
    try {
        $fs = [System.IO.FileStream]::new($path, [IO.FileMode]::Open, $rights, [IO.FileShare]::ReadWrite, 1, [IO.FileOptions]::None)
        $fs.Dispose(); return 'ALLOWED'
    } catch {
        $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
        return "DENIED: $($e.GetType().Name)"
    }
}
$target = Join-Path $snap 'AGENTS.md'
"write_open_plain: $(Test-Rights $target ([System.Security.AccessControl.FileSystemRights]::Write))"
"modify_plain: $(Test-Rights $target ([System.Security.AccessControl.FileSystemRights]::Modify))"
"delete_right_plain: $(Test-Rights $target ([System.Security.AccessControl.FileSystemRights]::Delete))"
"change_acl_plain: $(Test-Rights $target ([System.Security.AccessControl.FileSystemRights]::ChangePermissions))"
"take_owner_plain: $(Test-Rights $target ([System.Security.AccessControl.FileSystemRights]::TakeOwnership))"
"write_open_readonly_lock: $(Test-Rights (Join-Path $snap 'requirements-hashed.lock') ([System.Security.AccessControl.FileSystemRights]::Write))"
try {
    $fs = [System.IO.FileStream]::new((Join-Path $snap '_gi_write_probe.tmp'), [IO.FileMode]::CreateNew, [System.Security.AccessControl.FileSystemRights]::Write, [IO.FileShare]::None, 1, [IO.FileOptions]::None)
    $fs.Dispose(); $create = 'ALLOWED'
} catch { $create = 'DENIED' }
"create_new: $create"
# Expected: read/list OK; write_open_plain/modify_plain/delete_right_plain/change_acl_plain/take_owner_plain/create_new all DENIED.
# The lock is ReadOnly, so its write-open denial is not a clean ACL proof; AGENTS.md is the ACL proof.
# Access-mask probes do not delete or rename any file. If create_new is ALLOWED, stop: the snapshot is not protected.
```

**Manifest before/after:** بازرس باید `Get-FullManifest` (بخش 7.1) را قبل و بعد اجرا کند و با `baseline\snap-pr8-177cf62.files.sha256` مقایسه کند. هر اختلاف = `BLOCK`.

---

# پیوست D — ثبت شواهد

| Evidence | SHA-256 |
|---|---|
| `artifacts/guardianinspector-setup-recon-20261123T170421Z/recon-evidence.txt` | `e856633518c521a0de9c5747ee7742a7cfa594e66ecfa38ac6263c6fd5f866a7` |
| Expected baseline listing (to be created by A7) | `34ac2f2244b3799e04d70838c4809c4096f0dd01340f44fb981cad3a9affda9f` |
| Expected baseline aggregate file (to be created by A7) | `852a4b82c3428e57ed0377245c2bc6f8a4eb19602b31c15bd02dd2e63bb94bb1` |
| Snapshot content vs target tree | 243/243, 0 differences |

**این سند شاهد بازرسی نیست.** شاهد بازرسی، لاگ‌های تولیدشده زیر توکن `GuardianInspector` و گزارش مستقل پس از اجرا هستند.
