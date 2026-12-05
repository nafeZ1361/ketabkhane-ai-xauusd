# AUDIT-04 — تطبیق محتوایی منابع و شواهد فازها

تاریخ بررسی: 2026-12-05  
مبنای درخت: PR #34، شاخه `docs/guardian-master-charter-20261205`، HEAD بررسی‌شده برای تطبیق محتوایی پیش از این به‌روزرسانی: `a8294e8832d1111ed047b0b2c12908d5f694bdae`. تغییرات مستنداتی این دور در commitهای بعدی PR #34 ثبت شده‌اند؛ هر نتیجه CI باید روی HEAD نهایی همان commit بررسی شود.

## دامنه و روش

- مسیرهای canonical در درخت Git بازخوانی شدند؛ برای هر فایل، Git blob SHA ثبت شده است.
- تصمیم‌های `DECISIONS_LOG.md`، وضعیت `PROJECT_STATE.md`، planها و گزارش‌های Inspector با هم تطبیق داده شدند.
- Git blob SHA شناسه محتوای فایل در درخت است و با commit SHA یا SHA-256 فایل اجرایی/گزارش اشتباه گرفته نمی‌شود.
- نتیجه CI یا ثبت تصمیم مالک، جایگزین بازرسی مستقل نیست. این گزارش نیز Inspector مستقل محسوب نمی‌شود.

## فازهای 0، 0.5، 1 و 4b

| فاز | وضعیت ثبت‌شده | مدارک موجود در snapshot | نتیجه تطبیق / شکاف |
|---|---|---|---|
| 0 — Reconnaissance | `PROJECT_STATE.md`: DONE، تاریخ 2026-11-03، `READY_WITH_BLOCKERS` | runbook در منشور PR #34؛ گزارش `reports/AUDIT-PHASE1-FINAL.md`، blob `81f192f0579d6a49dae6e60f89675aaec1421e39`؛ `GUARDIAN_TARGET_GAP_AUDIT_20261203.md` در inventory | فایل مستقل Phase 0 plan یا acceptance در tree پیدا نشد. گزارش Phase 1 به‌تنهایی پذیرش Phase 0 را اثبات نمی‌کند. `READY_WITH_BLOCKERS` را نباید به PASS کامل تبدیل کرد. |
| 0.5 — Reconciliation | `PROJECT_STATE.md`: DONE؛ چهار blocker نقشه‌برداری شده‌اند | inventory به `PHASE_0_5_RESOLUTION.md` در workspace root ارجاع می‌دهد | فایل با این مسیر در tree شاخه PR #34، شاخه پژوهشی و شاخه تاریخی `work/guardian-phase5-entry-20261123` پیدا نشد. جست‌وجوی Git commit history برای مسیرهای root و Guardian نیز صفر commit برگرداند؛ بنابراین این فایل در تاریخچه قابل بازیابی Git ثبت نشده است. `PROJECT_STATE.md` تاریخی در همان شاخه چهار blocker دیگر را با شناسه‌های B1–B4 فهرست می‌کند (venv، symbol resolution، terminal path/APPDATA، FOK/stop distance)، اما هیچ مدرکی این چهار مورد را صریحاً همان چهار blocker فاز 0.5 معرفی نمی‌کند؛ آن‌ها را با هم یکی نمی‌گیریم. ادعای DONE صرفاً از state نقل شده و artifact مستقل برای بازبینی باقی نمانده است. بازیابی اصل فایل از workspace یا ارائه منبع اصلی مالک لازم است. |
| 1 — Foundation | `D-055`: ACCEPTED با تأیید صریح مالک در 2026-12-02 | `reports/AUDIT-PHASE1-FINAL.md`, blob `81f192f0579d6a49dae6e60f89675aaec1421e39`; `reports/AUDIT-PHASE1-F7F8.md`, blob `70fc5b17f924381f7b10b6f850c234d80346f772`; `reports/AUDIT-PHASE1-REMEDIATION.md`, blob `8483d9cab8782f06bb2b37c82d145f77917fb152`; `reports/AUDIT-PHASE1-D003.md`, blob `7b716099909d2e6ec08090650953d4e27919ec5d` | گزارش F7/F8 هفت کنترل PASS، 93 تست و بدون MUST-FIX را ثبت می‌کند؛ D-055 پذیرش مالک را ثبت می‌کند. فایل مستقل Phase 1 plan پیدا نشد. گزارش قدیمی FINAL هدفی با `master @ 82ab8b5 + working tree` دارد، نه یک snapshot کامل و immutable؛ بنابراین نباید آن را به‌عنوان exact frozen commit مستقل معرفی کرد. |
| 4b — Monte Carlo | `D-027`: ACCEPTED پس از S11 مستقل PASS در 2026-11-21 | `MONTE_CARLO.md`, current blob `54d1e15b1739ba4ccd2a6bf647cc2f7eba8e825e` (status header reconciled); prior blob `6b8ef73b8cdefcbedd3193ffccd78cee2f0974aa`; D-027 در `DECISIONS_LOG.md`; گزارش S11 در `docs/agent-log/2026-11-21-s11-inspection.md` و mirror فارسی؛ publication commit `8a33cdd867d4073a9ee1b280759fc1153abdaa0b` | D-027 هدف بازرسی `701a4ddbee1d410d6accbec483e0096670c1f443`، snapshot SHA-256 `0eadf45eb82b0b27a62657a03836da5344ccdd6d33561b981d00eeff67e12192`، verdict PASS، evidence SHA-256 `7735b6a565f50cf7284b229f6a7075348754906e58c99098417112244c5d8c28` و JUnit SHA-256 `91bb5ab6d256ea786f56c1c45e303a09823a0baa0118543c50110fdf8617986a` را ثبت می‌کند. در این دور، سربرگ `MONTE_CARLO.md` با ارجاع به D-027 و هش‌های شواهد اصلاح شد؛ متن قدیمی دیگر وضعیت جاری را نشان نمی‌دهد. |

## Phase 5 — نگاشت F1 تا F8

تمام planهای زیر از همان snapshot شاخه PR #34 خوانده شده‌اند. blob SHA هر plan جدا از exact target commit و workflow acceptance است.

| Gate | Plan و Git blob SHA | تصمیم / exact inspected target | بازرسی مستقل و نتیجه | وضعیت تطبیق |
|---|---|---|---|---|
| F1 | `PHASE5_F1_GITHUB_INSPECTOR_PLAN.md` — `e3691ad028779d0d4a7fd4507601cf60efa5fc0b` | D-034؛ target `1cee6409d6bdf0355e80e7e93ba83e3d49efd1e5` | run `45893671363`; Freeze و Inspector موفق؛ 66 focused، 443 full، compileall 0؛ artifact `15152603251`، ZIP SHA-256 `4a821504395909a2d77db8943d347d3bed05d8a12f36efaff73f0648325322b4` | ACCEPTED 10/10. محدودیت D-033 حفظ شود: CI Inspector مستقل از اجرای توسعه‌دهنده است، نه بازبین انسانی خارجی یا اثبات ACL محلی رایانه مالک. |
| F2 | `PHASE5_F2_POLICY_PLAN.md` — `2263ab2b2b3e05e0370bed39f9792b3e04eb7eb6` | D-037؛ target `a85bfc13ebb99ed034113540c7936ab57725341a` | run `45896771516`; Inspector job `140172600121`; 28 focused، 471 full؛ black-box 15/15؛ artifact `15154865015`، ZIP SHA-256 `fc7cf9a5273bcfbfc3e3b2c69d5eda59e9aa64d74a507857d2964d879f5bf0c8` | ACCEPTED 12/12. D-035/D-036 implementation records تاریخی‌اند و با D-037 پذیرش نهایی جایگزین شده‌اند. |
| F3 | `PHASE5_F3_RISK_PLAN.md` — `300784f9e572eb001519910fed0194287d54afc5` | D-039؛ target `3f02fc28cc8dfb3685d75e037588493cbbf998c6` | run `45898985819`; Inspector job `140179938236`; 35 focused، 506 full؛ black-box 10/10؛ artifact `15154967843`، ZIP SHA-256 `00183d71ab05132de38cc4e5d93b95b1d0326bcafb59ad19234d41f8583c8f9c` | ACCEPTED 12/12. اعتبار ورودی equity و RiskSpec اثبات نشده؛ A-04 و اجازه اجرا ایجاد نشده‌اند. |
| F4 | `PHASE5_F4_WORKER_PLAN.md` — current blob `2f5377932546b09b3081c759fd5b627cd68b4fc5` (status header reconciled); prior blob `69871728915c91142288e15a76552287ce30787f` | D-041؛ target `4e43e360351b5886720825234941cb454d6374ff` | run `46058148029`; Inspector job `140705685452`; 12 focused، 518 full؛ black-box 6/6؛ artifact hash ثبت‌شده در D-041 | D-041 پذیرش 15/15 را ثبت می‌کند. در این دور، سربرگ plan با ارجاع به D-041 و شواهد exact target اصلاح شد؛ وضعیت تاریخی 0/15 در PROJECT_STATE باقی مانده و باید صرفاً تاریخچه تلقی شود. |
| F5 | `PHASE5_F5_KILL_SWITCH_PLAN.md` — `891d799f2f2b92aa544922087f57cd4a39a6a1a5` | D-042؛ target `de122c6da462b8b92cc29b768d8d99a297ac188d` | run `46278025391`; Inspector job `141393686724`; 13 focused، 527 full؛ artifact `15316978067`, SHA-256 `e85f63596034d0a4c89b409e4a6a3290232946b4c09f82ceebad567d9b7e6a5d` | ACCEPTED 15/15. یک فایل تکراری با نام مشابه زیر مسیر غلط‌املای `ایجانت/xauusd-guardian/PHASE5_F5_KILL_SWITCH_PLAN.md` نیز در tree وجود دارد؛ blob فعلی آن پس از افزودن هشدار DEPRECATED برابر `eb5f644f52edda7b8dbbd67a9e30db9da56a7e49` است (blob قبلی `929d46b6dec06b62085436fb0b538920a50a8f08`). فایل فقط به‌عنوان تاریخچه نگه داشته شد و اکنون صریحاً به سند canonical ارجاع می‌دهد؛ حذف نشده است. |
| F6 | `PHASE5_F6_EXECUTION_DISABLED_PLAN.md` — `2f6d80e0cf34f298dd0dbb07f3aae10fa35b4a9d` | D-043؛ target `7d90cfdf31e15677d922918a2c5d3a34b2af945f` | run `46279035100`; Inspector job `141397313132`; 9 focused، 544 full؛ artifact `15317119070`, SHA-256 `9e334e3fa6eae66b220da4219d5db1e2f75a0ef07e1f09fb10136763d0a769e6` | ACCEPTED 15/15؛ کنترل عدم وجود قابلیت ساخت/ارسال سفارش. |
| F7 | `PHASE5_F7_AUDIT_REDACTION_PLAN.md` — `f74f53ae09279c0cf4f951c9f2030993be84ac9f` | D-044؛ target `8288e95813d4812907f630df3e813de39901745b` | run `46280017465`; Inspector job `141400549683`; redaction 11، audit 9، full 549؛ artifact `15317543341`, SHA-256 `212d0bbb8555c168aeb1622c730a7b80e652a8b4d7764e9523d764455199b59c` | ACCEPTED 13/13. |
| F8 | `PHASE5_F8_FINAL_VERIFICATION_PLAN.md` — `568375ed2e5a940b664f07ee0c2e74ae6d8b61dc` | D-045؛ target `f098952ed0de97127d2ab7d502599049033f03ae` | run `46282000073`; Inspector job `141406183161`; 183 focused، 549 full؛ artifact `15318457893`, SHA-256 `43d75990b17d17b9933d9f112a3f2f3d56ad7c302ad1791295a9db86116f878c` | ACCEPTED 8/8؛ Phase 5 مجموعاً 100/100. |

### برداشت حاکمیتی Phase 5

- تصمیم‌های D-034، D-037، D-039، D-041 تا D-045، و شواهد دقیق فوق، پذیرش تاریخی F1–F8 را پشتیبانی می‌کنند.
- وضعیت جاری Phase 5 در بالای `PHASE5_PLAN.md` و جدول `PROJECT_STATE.md` برابر 100/100 است.
- متن‌های قدیمی‌تر داخل همان plan که در مقاطع قبلی F1–F8 را NOT STARTED یا در انتظار می‌خوانند، باید به‌عنوان تاریخچه/متن superseded شناخته شوند؛ نباید آن‌ها را وضعیت جاری خواند.
- PRهای Phase 5 همچنان Draft/open/unmerged بوده‌اند؛ پذیرش فنی به معنی merge یا مجوز DEMO/سفارش نیست.

## وضعیت CI و PR #34

برای snapshot دقیق `a8294e8832d1111ed047b0b2c12908d5f694bdae`، شش workflow اجرا شده و همگی `completed / success` گزارش شده‌اند:

- Documentation Gate push: run `47561592235`.
- Documentation Gate pull_request: run `47561596653`.
- Guardian CI push: run `47561592164`.
- Guardian CI pull_request: run `47561596494`.
- CI Test & Evidence Gate: run `47561596567`.
- Phase 11 Readiness Evidence: run `47561596602`؛ این workflow fixture آمادگی Phase 11 است، نه Inspector مستقل منشور.

در زمان بررسی، Reviews رسمی PR #34 خالی بود. فایل تکراری F5 در مسیر غلط‌املای `ایجانت/` فقط یک snapshot تاریخی 0/15 است؛ فایل canonical در مسیر `ایجنت/` D-042 و پذیرش 15/15 را ثبت می‌کند. فایل غلط‌املایی حذف نشده تا تاریخچه بدون مجوز تخریبی دست‌کاری نشود. بنابراین AUDIT-01 همچنان OPEN است: این mapping نویسنده‌محور است و Independent Inspector PASS برای منشور/پرامپت ایجاد نمی‌کند.

این CI به snapshot `a8294e8...` تعلق دارد، نه commitهای مستنداتی بعدی `7501fbf`، `38c2998` یا `d2a84af` و `ddc5ad6`. هر commit جدید باید روی exact HEAD خودش CI شود؛ نتایج قبلی منتقل نمی‌شوند.

## یافته‌ها و اقدامات لازم

1. **AUDIT-04 — PARTIALLY MAPPED / OPEN:** نگاشت محتوایی فازهای 1، 4b و F1–F8 اکنون با blob SHA، تصمیم و Inspector target/run مستند شده است؛ اما Phase 0 و 0.5 artifact مستقل قابل دسترس ندارند و Phase 1 exact frozen commit مستقل در گزارش قدیمی روشن نیست.
2. **RESOLVED — Phase 4b stale status:** سربرگ `MONTE_CARLO.md` اکنون D-027 و evidence hashes را نشان می‌دهد.
3. **RESOLVED — F4 stale status:** سربرگ `PHASE5_F4_WORKER_PLAN.md` اکنون D-041، exact target و Inspector evidence را نشان می‌دهد.
4. **Duplicate typo path — F5:** فایل تکراری زیر `ایجانت/` باید جداگانه بررسی شود؛ حذف آن در این ممیزی انجام نشده است.
5. **AUDIT-01 — OPEN:** بازبین مستقل باید همین snapshot منشور/پرامپت را بررسی کند. CI ساختاری و Guardian CI این نیاز را برآورده نمی‌کنند.
6. **AUDIT-03 — LIMITATION:** تطبیق تمام تاریخچه چت‌ها ممکن نیست؛ فقط اسناد قابل بازیابی و سوابق ثبت‌شده در مخزن بررسی شده‌اند.

## مرز ایمنی

این گزارش هیچ A-04/A-05، Trusted Attestation، سیاست عددی ریسک، اجازه خواندن account fields، اتصال MT5، اجرای DEMO، ساخت/ارسال سفارش، LIVE/CONTEST، merge یا تغییر تنظیمات معاملاتی صادر نمی‌کند. PR #34 باید Draft/open/unmerged بماند تا تصمیم مالک و بررسی مستقل جداگانه انجام شوند.


## Phase 2، 3 و 6 تا 12 — تکمیل نگاشت شواهد

مبنای خواندن اسناد این بخش: درخت PR #34 و base آن `d80e2a2c50bc4ef3dda98d870e69acda29a1a230`. Blob SHAها شناسه محتوای فایل در همین snapshot هستند، نه commit یا hash آرتیفکت.

| فاز | سند canonical — Git blob SHA | تصمیم و exact evidence target | وضعیت و محدودیت |
|---|---|---|---|
| 2 | `PHASE2_PLAN.md` — `3ca97ef8c3bbcaff317dcf9ae9bc19f24ccbacd1` | A-08، 2026-11-05؛ گزارش `PHASE2-REMEDIATION-REPORT.md` | ACCEPTED تاریخی. دامنهٔ Phase 2 را با دیتاست جدید Aron/UTC دسامبر یکی نکن؛ اعتبار دادهٔ جدید و timezone/DST باید جداگانه اثبات شود. |
| 3 | `PHASE3_PLAN.md` — `a03d522ea47352b87ad68f2aca16dfb9f255dacd` | D-022؛ inspected revision `1d489dde + c4bb33565fbec4af549f8d7788c7bdf080f34f1ece5f6c39198075ade823ac83`؛ گزارش closure `artifacts/phase3-closure-20261120T1255Z.md` | S1–S7 ACCEPTED؛ F2/F3 advisory residual و D-019 deferred. ماژول `research_edge.py` جزو پذیرش Phase 3 نیست و ارزیابی ML معتبر محسوب نمی‌شود. |
| 6 | `PHASE6_PLAN.md` — `de7ac9aa68ecb9526352f89ddfbac9d393f45365` | D-047؛ target `1f9db03cb157445d4567ed6fbd1ca2a40985bda0`؛ Inspector workflow `46286994967` | B1–B11 PASS؛ 24 focused / 573 full؛ compileall 0. این پذیرش به reference backtest تاریخی و قرارداد همان snapshot محدود است؛ تغییرات جدید ATR/ASK/OOS پذیرش جدا می‌خواهند. |
| 7 | `PHASE7_PLAN.md` — `af36a1d804867bf53953a9306fe7b9e7016121fb`; `PHASE7_ACCEPTANCE_REPORT.md` — `7887e90270bd8a5968e655f519b2f0457091fe5d` | D-049؛ target `66509a1861744230e8b3034c3fcafea6119d8fc7`؛ Inspector `46291735254` | 9/9 PASS؛ 57 focused / 625 full؛ manifest 271 فایل پایدار. فقط پایش read-only. |
| 8 | `PHASE8_PLAN.md` — `696857248322e3f0f43c038bf93492f909700d0a` | D-052؛ target `517e644e431da4e8489a437665f3393576285465`؛ push Inspector #86 `46891426762`؛ PR Inspector #87 `46891431849` | 10 معیار ACCEPTED؛ 22 focused / 647 full. `RESEARCH_READY` فقط وضعیت orchestration پژوهشی است، نه مجوز معامله. |
| 9 | `PHASE9_PLAN.md` — `449f7032692ab34806031ca8aba4274281e40bb5` | D-053؛ audit target همان Phase 8 snapshot؛ Inspector `46899217027` | `AUDIT_COMPLETE_WITH_FINDINGS`: 9 MUST-FIX و 1 ADVISORY؛ auditor snapshot را تغییر نداده است. |
| 10 | `PHASE10_PLAN.md` — `306d2128de27a4114aa55a49e7264e42ea4d3c94` | D-054؛ branch target `4cbaf6fc62be0ec24ea6137a72b8824d7b61e5de` / Inspector `46907632034`; PR candidate `ac9c16f498b84bd4305479859fc135c31547b38f` / Inspector `46907645115` | 9 MUST-FIX بسته شدند؛ 286 focused / 647 full. Phase 1 advisory همچنان باز است. |
| 11 | `PHASE11_PLAN.md` — `7a5a8ebc62f09f953101232b31f2afca4349053b` | D-056؛ Inspector `46922086061`; Guardian CI `46922085986`; readiness `46922085981` | ACCEPTED فقط برای engineering/readiness. DEMO disabled و هیچ سفارش/خواندن حساب مجاز نشده است. |
| 12 | `PHASE12_DEMO_EXECUTION_PLAN.md` — original blob `c15156ed57286492b690a3b574c3a6465c3bfbb6`, reconciled status blob `6944313590cfef1bd11cdccc0f3d9755c84321ae` (commit `38c2989970b9a45a6bea5a9788a94d6a35af8f7a`); boundary `02e71f4844af684581506b349d43a73844180ebd`; risk decision `6771b71ffb42817ffadda05452a8742927c80222`; validator `6272f466953dd935402f7eb12c7c1e00b5331b5e`; event ledger `b66e1c4ca9f413c254e5761856f491ac55c4006c`; exposure reconciliation `cdb8b0af380c016a98ba0ba40abe1c0384c1270f` | Candidate `266e4e45e4ac95c622249085346e10b84822edcc`; CI `47200848349` / `47200848341`; Phase 11 Inspector `47200848348`; Phase 12 Inspector `47200848344` | Technical candidate PASS؛ operational gate BLOCKED: A-04 absent، hybrid numeric policy unapproved، A-09 unusable under current record schema، current-head Trusted Attestation not rerun. DEMO remains disabled. |

**Phase 12 manifest refresh after plan reconciliation:** plan blob `6944313590cfef1bd11cdccc0f3d9755c84321ae` now has normalized-LF SHA-256 `ab42a4498afb50e187fddf89031ee149729f6213e1bd293e9a1d0a686d053fcb`. Manifest blob `d8f4e3829638f46b35819272911fe65807a25c75`; manifest SHA-256 `ab66a72bd64a02d0d852f247923526bead9513caa4197582c9b215191b22f773`; sidecar blob `4ce3684a923e66b12d2c9ee7eb3b4dbb4d118729`. Commits: manifest `cc78ff48560ea8430af0742e1aa911f641927b68`, sidecar `f203e2bf6aaad4b5a5234e59807642734d641dc4`. These values were regenerated using the same normalized-LF SHA-256 rule documented in `scripts/phase12_manifest.py`; exact-head CI must confirm the manifest test.

### Phase 12 status reconciliation

در snapshot قبلی، سربرگ `PHASE12_DEMO_EXECUTION_PLAN.md` مستقل‌سازی/Inspector را همچنان pending نشان می‌داد؛ اما `PROJECT_STATE.md` و D-058 برای candidate `266e4e45...`، Phase 12 Inspector run `47200848344` را PASS ثبت می‌کنند (364/0/0/0). این ناسازگاری در PR #34 با یادداشت «technical candidate PASS / operational execution BLOCKED» اصلاح شد. blob SHA جدید plan برابر `6944313590cfef1bd11cdccc0f3d9755c84321ae` است (commit `38c2989970b9a45a6bea5a9788a94d6a35af8f7a`). این تغییر سندی، شواهد Inspector جدید تولید نمی‌کند.

### تفکیک زیرساخت تحقیقاتی D-059 از پذیرش فازها

D-059 candidate `1c5fdcdfcd79d0358cb1f0192ae05adc31ef07f5` را با Guardian CI run `47402029202` SUCCESS ثبت می‌کند؛ Inspector مستقل آن زمان pending بود. PRهای #29–#33 همگی در زمان بررسی OPEN و UNMERGED و فاقد review رسمی بودند:

- PR #29، HEAD `1fc50b0b6ab076b7baf03a134a8f6efdaa481540`: Push CI `47403659793` SUCCESS؛ PR-event CI برای همان SHA پیدا نشد.
- PR #30، HEAD `d8cda47d4e6fd2077328c8613ba7b53a5c08693c`: Push `47411848377` و PR CI `47411857273`, `47411857363`, `47411857434` SUCCESS.
- PR #31، HEAD `46e6ab241323994e66f3b24aca56801ab9af645b`: Push `47406900623` و PR CI `47406929780`, `47406922577`, `47406922491` SUCCESS.
- PR #32، HEAD `5f958613c52dd35476092c9b81dc58002e512321`: Push `47408182039` و PR CI `47408191303`, `47408191306`, `47408191353` SUCCESS.
- PR #33، HEAD `29629ee8a07587ef594ab7b3f47accc4add2ccb8`: Push `47413856765` و PR CI `47413886494`, `47413886387`, `47413886392` SUCCESS.

PR #30 و #33 هر دو در خانوادهٔ اصلاح short-side ASK هستند و قبل از انتخاب مسیر نهایی باید diff/base آن‌ها مقایسه شود. PR #29 نیازمند تعیین تکلیف PR-event CI است. CI PASS هیچ‌یک به معنی Inspector PASS یا پذیرش مالک نیست.

## وضعیت ممیزی پس از تکمیل این دور

- AUDIT-04: Phase 2، 3 و 6–12 اکنون در سطح تصمیم، target و محدودیت‌ها نگاشت شده‌اند؛ برای بستن کامل، باید تمام زیرمرحله‌ها و hash آرتیفکت‌های اصلی در snapshotهای frozen با bytes واقعی دوباره verify شوند.
- Phase 12: اختلاف سربرگ technical inspection اصلاح شده؛ gate عملیاتی همچنان BLOCKED.
- Research deltas: نیازمند Inspector مستقل exact-head و تعیین تکلیف PR #29 و هم‌پوشانی #30/#33 هستند.
- AUDIT-01: OPEN؛ بازبین مستقل منشور/پرامپت هنوز ثبت نشده.
