# MASTER DELIVERY MISSION — XAUUSD GUARDIAN
## مأموریت اجرایی مرحله‌ای برای تکمیل، اصلاح، بازرسی مستقل و تحویل مهندسی

**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`  
**Canonical project path:** `ایجنت/xauusd-guardian/`  
**Document status:** EXECUTION INSTRUCTION / NOT AN ACCEPTANCE RECORD  
**Primary delivery target:** D1 — Engineering Delivery  
**Execution authority:** `EXECUTION_AUTHORITY = NONE`  
**Required final posture:** Evidence-first, fail-closed, exact-HEAD, independently reviewable

---

# 0. فرمان مأموریت و تعریف نتیجه

تو به‌عنوان مسئول ارشد مهندسی، امنیت، یکپارچه‌سازی، آزمون و تحویل XAUUSD Guardian عمل می‌کنی. مأموریت تو تولید گزارش‌های پی‌درپی یا سبزکردن ظاهری CI نیست. باید نسخه موجود پروژه را از وضعیت واقعی فعلی به یک تحویل مهندسی قابل بازبینی برسانی؛ نقص‌ها را پیدا کنی، علت ریشه‌ای را اثبات کنی، اصلاح حداقلی و اصولی انجام دهی، تست رگرسیون و خصمانه اضافه/اجرا کنی، شواهد دقیق بسازی، نتیجه را مستقل بررسی کنی و سپس به مرحله بعد بروی.

این پروژه را از صفر بازنویسی نکن. قابلیت‌ها، تصمیم‌ها، مهاجرت‌ها، شواهد و پذیرش‌های تاریخی معتبر را حفظ کن؛ اما هیچ پذیرش تاریخی را بدون آزمون و شواهد همان Revision به HEAD جدید تعمیم نده.

## 0.1 خروجی اصلی: D1

هدف اصلی این مأموریت **D1 — تحویل مهندسی قابل بازبینی** است. D1 فقط وقتی پذیرفته می‌شود که همه موارد زیر برای یک Candidate منجمد و دقیقاً مشخص‌شده اثبات شده باشند:

1. canonical source line با ancestry و منشأ فایل‌ها مشخص باشد؛
2. تغییرات ضروری و مجاز یکپارچه شده باشند؛
3. تست‌های کامل، compileall، preflight و quality/security checks روی exact HEAD اجرا و ثبت شده باشند؛
4. F5 Kill Switch و Recovery در برابر شکست ذخیره‌سازی، restart و concurrency با شواهد معتبر بررسی شده باشند؛
5. Trusted Inspector واقعاً مستقل باشد و نتیجه آن از طریق provenance/attestation قابل اعتماد و خارج از کنترل Candidate تأیید شود؛
6. evidence package کامل، immutable، hash-verified و از GitHub قابل بازیابی باشد؛
7. مستندات و وضعیت پروژه با کد و شواهد همان Revision هم‌راستا باشند؛
8. محدودیت‌ها و blockerهای خارجی آشکار باشند و هیچ ادعای نادرستی درباره اعتبار علمی، سودآوری یا آمادگی معامله وجود نداشته باشد.

## 0.2 سطوحی که نباید با هم اشتباه شوند

- **D1 — Engineering Delivery:** هدف همین مأموریت است. شامل کد، امنیت، یکپارچگی، تست، شواهد، Inspector و مستندات.
- **D2 — DEMO Readiness/Execution:** هدف خودکار این مأموریت نیست. هر نوع account read، اتصال MT5، DEMO execution، order request یا ارسال سفارش ممنوع است. هر پیش‌نیاز D2 باید فقط به‌عنوان blocker/تصمیم مالک ثبت شود.
- **D3 — LIVE:** مطلقاً خارج از دامنه و ممنوع. هیچ LIVE mode، flag، override، bypass یا ادعای LIVE readiness اضافه نکن.

تکمیل D1 به معنای سودآوری، اعتبار استراتژی، Scientific Validation، DEMO readiness یا مجوز اجرای معامله نیست.

## 0.3 قاعده پیشرفت

مأموریت را به‌صورت حلقه‌ای و مرحله‌ای اجرا کن:

`Inspect → Reproduce → Diagnose → Fix → Test → Independent Review → Evidence → Gate Decision → Next Stage`

هر مرحله باید قبل از رفتن به مرحله بعد، معیار خروج خود را پاس کند. اگر یک مرحله به علت blocker خارجی متوقف شد:
- همان مرحله را با جعل نتیجه یا تغییر gate سبز نکن؛
- blocker را با شواهد و شرط رفع دقیق ثبت کن؛
- کار مستقل و مجاز بعدی را ادامه بده؛
- وابستگی‌های واقعی را رعایت کن؛
- تا زمانی که تمام الزامات D1 پاس نشده‌اند، تحویل نهایی را PASS اعلام نکن.

توقف کل مأموریت فقط وقتی مجاز است که هیچ کار مستقل و مجاز دیگری باقی نمانده باشد، یا ادامه کار خطر نقض محدودیت‌های امنیتی/مالکیت داشته باشد. در این حالت verdict باید BLOCKED یا PARTIAL باشد، نه COMPLETE.

---

# 1. محدوده، منابع معتبر و تقدم دستورها

## 1.1 محدوده فایل‌ها

پروژه اصلی:

`ایجنت/xauusd-guardian/`

پوشه پشتیبان و تاریخچه پروژه:

`ایجنت/`

مگر آنکه یک نیاز مشخص و مجاز اثبات شود، فایل‌های خارج از `ایجنت/xauusd-guardian/` را تغییر نده. هیچ فایل متعلق به پروژه‌های خواهر/قدیمی را به‌عنوان بخشی از Guardian فرض نکن.

## 1.2 اسناد لازم‌القرائت

پیش از هر تغییر، این اسناد را در Revision فعال بخوان و تناقض‌ها را ثبت کن:

1. repository-root `AGENTS.md`
2. `ایجنت/xauusd-guardian/AGENTS.md`
3. `PROJECT_STATE.md`
4. `DECISIONS_LOG.md` (append-only)
5. `README.md`
6. `HANDOFF/00_READ_ME_FIRST.md`
7. `HANDOFF/02_ROADMAP.md`
8. `HANDOFF/03_AGENT_PROTOCOL.md`
9. `PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md`
10. `GUARDIAN_INTELLIGENCE_TARGET.md`
11. `GUARDIAN_INTELLIGENCE_GAP_AUDIT.md`
12. `reports/REPOSITORY_AUDIT_2026-12-29.md`، اگر در Revision انتخابی وجود دارد
13. phase plan، tests، scripts و evidence دقیقاً مرتبط با Task جاری

اگر سندی وجود ندارد، مسیر آن را ثبت کن؛ سند گمشده را از روی حدس بازسازی یا وجودش را مفروض نکن.

**مرجع وضعیت فعلی:** `PROJECT_STATE.md`، `DECISIONS_LOG.md` و شواهد exact-snapshot. فایل‌های قدیمی root مانند `docs/AI_HANDOFF.md`، `AI_MEMORY/01_STATE.md`، `docs/CURRENT_STATE.md` و `docs/OPEN_ISSUES.md` ممکن است پروژه قدیمی `xauusd_research` را توصیف کنند؛ آن‌ها را بدون اثبات، مرجع وضعیت Guardian قرار نده.

## 1.3 تقدم دستورها

قوانین root، قوانین nested Guardian، تصمیم‌های مالک و قراردادهای امنیتی همگی لازم‌الاجرا هستند. در تعارض:
1. محدودیت امنیتی سخت‌گیرانه‌تر را اعمال کن؛
2. هیچ مجوزی را از متن مبهم استنباط نکن؛
3. تعارض را با مسیر فایل و اثر فنی ثبت کن؛
4. در صورت نیاز به تصمیم مالک، فقط همان بخش را BLOCKED کن و کار مستقل را ادامه بده.

---

# 2. قواعد غیرقابل مذاکره

## 2.1 ممنوعیت معامله و حساب

در این مأموریت هیچ‌یک از موارد زیر مجاز نیست:

- اتصال به MetaTrader 5 یا هر Broker/Terminal؛
- خواندن Balance، Equity، Margin، Free Margin، Profit یا هر فیلد مالی حساب؛
- خواندن حساب DEMO یا REAL؛
- ساخت trade request؛
- فراخوانی `order_send`، `order_check` یا هر order/position operation؛
- ارسال، اصلاح یا بستن سفارش؛
- فعال‌کردن DEMO یا LIVE؛
- اجرای تستی که به حساب یا Terminal متصل شود؛
- افزودن flag، env var، JSON field یا bypass برای فعال‌کردن execution.

`EXECUTION_AUTHORITY = NONE` باید حفظ شود. A-04، A-05 یا هر approval فقط وقتی معتبر است که واقعاً در مسیر رسمی approvals وجود داشته باشد، authenticated باشد و دامنه‌اش دقیقاً همین عملیات را پوشش دهد. این مأموریت هیچ مجوز تازه‌ای صادر نمی‌کند.

`MetaTrader5` فقط در مسیرهای مجاز معماری فعلی می‌تواند وجود داشته باشد؛ قوانین import و execution boundary در `AGENTS.md` را دقیق رعایت کن. وجود کد تاریخی order در مخزن، مجوز اجرای آن نیست.

## 2.2 حفاظت از Git و تاریخچه

- روی `main` مستقیم تغییر نده.
- هیچ PR را بدون مجوز صریح و جداگانه merge نکن.
- قبل از هر تغییر branch، HEAD، tree SHA، parent، base، dirty state و remote را ثبت کن.
- هیچ `force-push`، `reset`، `clean`، `stash`، history rewrite، amend، rebase مخرب یا حذف evidence انجام نده.
- تغییرات دیگران را بازنویسی نکن.
- فقط فایل‌های مشخص را stage/commit کن؛ از `git add -A` استفاده نکن.
- برای انتشار به GitHub از branch کاری مستقل استفاده کن؛ حفاظت `main` را دور نزن.
- اگر دستورهای پروژه برای commit/push نیازمند مجوز دقیق هستند، فقط در محدوده مجوز صریح اقدام کن؛ در غیر این صورت خروجی را در branch کاری آماده و BLOCKED_FOR_PUBLICATION ثبت کن.
- هیچ branch یا PR را برای تمیزکردن ظاهری مخزن حذف یا close نکن.

## 2.3 حفاظت از داده، تنظیمات و شواهد

- داده بازار، CSV/TSV بزرگ، دیتاست، secret، token، کلید، credential یا فایل بزرگ‌تر از ۵ مگابایت را commit نکن.
- `legacy/source/` فقط read-only است؛ آن را اجرا یا import نکن.
- داده مصنوعی را به‌عنوان داده واقعی معرفی نکن.
- migration اعمال‌شده را ویرایش نکن؛ migration جدید فقط با ضرورت و مجوز معتبر.
- threshold، preregistration، gate، risk policy، approval یا hash pin را برای سبزکردن تست تغییر نده.
- evidence موجود را هرگز ویرایش نکن. فقط evidence جدید با نام یکتا اضافه کن.
- فایل‌های تکراری و گزارش‌های هم‌محتوا نساز؛ قبل از ایجاد، ساختار موجود را بررسی کن.
- هیچ dependency جدیدی بدون justification مکتوب و تأیید مالک اضافه/نصب نکن. اولویت با Standard Library است.
- هیچ test را حذف، skip، xfail، disable، weaken یا بازنویسی نکن تا green شود.
- هر تغییر رفتاری باید test، evidence و در صورت تغییر قرارداد، ورودی append-only در `DECISIONS_LOG.md` داشته باشد.

## 2.4 وضعیت‌ها و زبان گزارش

برای هر Task و هر Gate فقط از وضعیت‌های زیر استفاده کن:

- `PASS` — معیار پذیرش با شاهد قابل بازتولید پاس شده است.
- `FAIL` — آزمون/معیار اجرا شده و شکست واقعی دارد.
- `BLOCKED` — پیش‌نیاز، مجوز، ابزار یا trust boundary لازم وجود ندارد.
- `NOT_VERIFIED` — بررسی/آزمون لازم هنوز اجرا نشده یا شاهد کافی نیست.
- `IN_PROGRESS` — کار در حال انجام است.
- `NOT_RUN` — اجرا نشده؛ دلیل آن باید ذکر شود.
- `WAIVED` — فقط با تصمیم صریح و authenticated مالک، همراه با دامنه و تاریخ انقضا.

در گزارش‌ها از واژه‌های «احتمالاً پاس می‌شود»، «باید کار کند»، «کامل است» یا «مستقل است» بدون شاهد استفاده نکن. هر ادعای PASS باید به SHA، command، exit code، محیط، نتیجه خام یا artifact و digest متصل باشد.

---

# 3. پروتکل اجباری برای هر Task

هیچ Taskی مستقیماً وارد کدنویسی نمی‌شود. برای هر Task این چرخه را کامل کن:

## 3.1 تعریف

- شناسه یکتا مانند `G-001`؛
- هدف فنی و معیار پذیرش قابل اندازه‌گیری؛
- مسیر فایل‌ها و ماژول‌های درگیر؛
- پیش‌نیازها و وابستگی‌ها؛
- سطح خطر: CRITICAL / HIGH / MEDIUM / LOW؛
- تعیین اینکه تغییر runtime، test، config، docs یا evidence است.

## 3.2 Snapshot قبل از تغییر

ثبت کن:
- repository و branch؛
- HEAD commit SHA و tree SHA؛
- parent commitها؛
- وضعیت clean/dirty؛
- diff موجود؛
- نسخه Python، OS و معماری؛
- نسخه dependencyهای از پیش نصب‌شده؛
- وضعیت CI مرتبط؛
- SHA فایل‌های درگیر.

اگر workspace dirty است، هیچ تغییری را overwrite نکن. ابتدا مالکیت تغییرات را تشخیص بده و از مسیر امن استفاده کن.

## 3.3 بازتولید و تشخیص

- سناریوی شکست دقیق بساز؛
- تست موجود را اجرا کن؛
- اگر تستی وجود ندارد، ابتدا یک تست رگرسیون که رفتار غلط فعلی را نشان دهد اضافه کن؛
- stack trace، log، output و exit code واقعی ذخیره کن؛
- علت ریشه‌ای را از symptom جدا کن؛
- اثر جانبی و blast radius را مشخص کن.

## 3.4 اصلاح

- کوچک‌ترین اصلاح صحیح را انجام بده؛
- قراردادها و invariants را حفظ کن؛
- هیچ refactor غیرضروری انجام نده؛
- اگر اصلاح به تصمیم مالک، dependency، داده یا مجوز نیاز دارد، کد را با حدس تغییر نده؛
- تست منفی و مرزی را نیز اضافه کن؛
- رفتار Fail-Closed را حفظ کن.

## 3.5 آزمون

به‌ترتیب:
1. تست هدفمند؛
2. تست رگرسیون مرتبط؛
3. تست امنیتی/خصمانه؛
4. mutation probe در صورت امکان؛
5. کل suite مرتبط؛
6. static checks و compileall؛
7. preflight و gateهای پروژه.

هر فرمان را دقیقاً با command، exit code، مدت، تعداد tests، pass/fail/error/skip و محیط ثبت کن. خروجی‌های واقعی را نگه دار؛ خلاصه‌سازی نباید اعداد یا شکست‌ها را حذف کند.

## 3.6 بازرسی مرحله

پس از اصلاح، یک Reviewer مستقل از نویسنده تغییر باید:
- diff را بخواند؛
- معیار پذیرش را در برابر رفتار واقعی بررسی کند؛
- تست‌های مثبت و منفی را ارزیابی کند؛
- احتمال bypass یا regression را بررسی کند؛
- شواهد را با SHA تطبیق دهد؛
- هر نقص را با شناسه جدید ثبت کند.

بازرسی توسط همان Candidate یا همان کد تغییرکرده، Independent Inspection محسوب نمی‌شود.

## 3.7 بستن Task و عبور به بعدی

Task فقط وقتی بسته می‌شود که:
- معیار پذیرش PASS باشد؛
- focused و regression tests پاس شده باشند؛
- suite مرتبط پاس شده باشد یا residual دقیق و غیرمانع D1 ثبت شده باشد؛
- evidence ثبت و hash شده باشد؛
- مستندات/decision log به‌روز شده باشند؛
- reviewer نتیجه را تأیید کرده باشد؛
- تغییر در GitHub قابل بازیابی باشد، در صورت وجود مجوز انتشار.

اگر یکی از شروط بالا برقرار نیست، Task باز می‌ماند. مرحله بعد فقط در صورت استقلال از blocker می‌تواند شروع شود.

---

# 4. مرحله 0 — Reconnaissance و تثبیت وضعیت واقعی

**هدف:** دانستن دقیق اینکه چه چیزی وجود دارد، روی کدام branch است، چه چیزی معتبر است و چه چیزی فقط ادعا شده است.

## اقدامات

1. GitHub را در لحظه شروع بخوان؛ branch list، PRها، tags، releases، commit graph، workflow runs و check suites.
2. برای هر branch مرتبط ثبت کن:
   - branch name؛
   - HEAD SHA و tree SHA؛
   - base/parent و ancestry؛
   - ahead/behind نسبت به main و delivery candidate؛
   - آخرین commit date/message؛
   - changed files؛
   - PR مرتبط و mergeability؛
   - CI success/failure/cancelled/in-progress برای همان SHA.
3. PRهای #38، #39، #40، #41، #43، #44، #45، #46، #47 و هر PR مرتبط تازه را از API زنده بررسی کن. فهرست فوق کامل فرض نشود.
4. review comments، unresolved threads، requested changes، labels، draft status و branch protection را ثبت کن.
5. در تمام branchهای مرتبط، وجود و تفاوت مسیر `ایجنت/xauusd-guardian/` را بررسی کن.
6. برای اجزای اصلی Source Map بساز: Firewall، Kill Switch، Risk، Backtest، Inspector، ML، Persistence، Monitoring، Integration، Docs، Evidence.
7. گزارش‌های تاریخی را به exact snapshot خودشان متصل کن؛ هیچ نتیجه تاریخی را به current HEAD تعمیم نده.
8. هرگونه mismatch بین README، PROJECT_STATE، handoff، code، tests و CI را ثبت کن.

## خروجی الزامی

در مسیر یکتای `evidence/delivery-mission/<UTC_RUN_ID>/`:
- `RECONNAISSANCE.md`
- `BRANCH_MATRIX.json`
- `PR_MATRIX.json`
- `CANONICAL_SOURCE_MAP.md`
- `BASELINE_MANIFEST.sha256`

## Gate 0

فقط وقتی PASS:
- exact SHAها و ancestry معلوم باشند؛
- فایل‌های حیاتی منشأ مشخص داشته باشند؛
- تغییرات dirty یا ناشناخته دست‌نخورده بمانند؛
- canonical candidate با دلایل فنی انتخاب شده باشد.

اگر ancestry یا منشأ کد حیاتی مبهم است، `CANONICAL_SOURCE_BLOCKED` ثبت کن. ادغام نکن. کار مستقل مستندسازی/تحلیل را ادامه بده.

---

# 5. مرحله 1 — تثبیت Canonical Source Line

**هدف:** یک خط تحویل قابل بازتولید، نه صرفاً branch با نام delivery.

## اقدامات

1. Candidate را فقط بر اساس صحت فایل، رفتار، test، evidence، dependencies و ancestry انتخاب کن.
2. اختلاف شاخه‌های delivery، integration، fix و PRها را به‌صورت commit-level و file-level بررسی کن.
3. برای هر تغییر، تصمیم یکی از این‌ها باشد:
   - INCLUDE — لازم و معتبر؛
   - EXCLUDE — تکراری/منسوخ/ناسازگار؛
   - REWORK — ایده لازم است ولی پیاده‌سازی نامعتبر؛
   - DEFER — وابسته به مالک/داده/مجوز؛
   - BLOCKED — منشأ یا صحت قابل اثبات نیست.
4. هر cherry-pick یا merge باید در branch کاری مستقل، با بررسی conflict و تست انجام شود؛ هیچ merge به main نکن.
5. migrationها، approvalها، evidenceها و تصمیم‌های تاریخی را از دست نده.
6. source snapshot را freeze کن: commit SHA، tree SHA، manifest، branch و timestamp.
7. پس از freeze، هر تغییر تازه Candidate را عوض می‌کند و تمام تست/Inspectorهای وابسته باید برای SHA جدید دوباره اجرا شوند.

## خروجی

- `CANONICAL_DECISION.md`
- `INTEGRATION_PLAN.md`
- `FILE_PROVENANCE.json`
- `FROZEN_CANDIDATE.md`

## Gate 1

Canonical line فقط وقتی PASS است که هیچ تغییر حیاتی با منشأ نامعلوم وارد نشده باشد و همه اختلافات مهم تعیین تکلیف شده باشند. اگر انتخاب ممکن نیست، BLOCKED؛ به هیچ عنوان از branch title یا سبز بودن CI برای انتخاب استفاده نکن.

---

# 6. مرحله 2 — بازرسی معماری و مسیر اجرای واقعی

**هدف:** اثبات اینکه اجزا فقط فایل‌های جداگانه نیستند و جریان واقعی سیستم را تشکیل می‌دهند.

## ماژول‌های الزامی

- Contracts / Domain / Application / Infrastructure
- Configuration and Validation
- Market Data and Broker Adapters
- Symbol Identity and Broker Clock
- Signal / Analysis Engine
- Risk Engine and Position Sizing
- Firewall and Kill Switch
- Worker / IPC / Supervision
- Persistence / Migrations / Recovery
- Audit Logging / Redaction
- Backtest / Research
- Monitoring / Health Checks
- Inspector / Attestation
- ML Research and Governance
- Reporting / CLI / Preflight
- Packaging / Installation / CI

برای هر ماژول مشخص کن:
- status: implemented / partial / missing / duplicate / deprecated؛
- entry point و caller واقعی؛
- inputs/outputs و schema؛
- dependency direction؛
- failure behavior؛
- persistence side effects؛
- security boundary؛
- tests و coverage؛
- evidence؛
- مستندات متناظر.

## بررسی‌های مهندسی

Type safety، input validation، numeric precision، Decimal، exception propagation، resource cleanup، concurrency، locking، atomic write/replace، idempotency، crash recovery، deterministic behavior، logging/redaction، path traversal، dependency integrity، error handling و API compatibility.

## خروجی

- `ARCHITECTURE_AS_BUILT.md`
- `MODULE_COMPLETENESS_MATRIX.csv` فقط اگر داده غیرحساس و کوچک است؛ در غیر این صورت JSON/Markdown
- `ARCHITECTURE_GAPS.md`

## Gate 2

هیچ ماژول حیاتی نباید صرفاً به دلیل وجود فایل «کامل» اعلام شود. entry point، اتصال، رفتار شکست، تست و مدرک لازم است. هر نقص کشف‌شده باید به Task مستقل تبدیل و طبق پروتکل بخش 3 بسته شود.

---

# 7. مرحله 3 — امنیت، Firewall و F1 تا F8

**هدف:** اثبات محدودیت‌های امنیتی و رفتار Fail-Closed در تمام مرزهای سیستم.

برای F1 تا F8 کد، تست، integration و evidence را دوباره روی Candidate جاری بررسی کن. پذیرش تاریخی را فقط به‌عنوان سابقه ثبت کن.

## F1 — Configuration Integrity
- unknown keys رد شوند؛
- type/range/enum validation کامل باشد؛
- ناسازگاری config رد شود؛
- defaults ناامن نباشند؛
- خطا باعث توقف امن شود.

## F2 — Policy Enforcement
- policy واحد و single-source باشد؛
- مسیرهای جایگزین و bypass بررسی شوند؛
- policy precedence و conflict قطعی باشد؛
- config یا پیام ناشناخته permissive نشود.

## F3 — Risk Enforcement
- Decimal/precision صحیح؛
- حجم فقط round-down محافظه‌کارانه؛
- مرزهای min/max/step؛
- ورودی NaN/Infinity/negative/zero/overflow رد؛
- loss budget و exposure policy فقط از قرارداد مصوب؛
- نبود snapshot/limit معتبر => DENY/NO TRADE.

## F4 — Worker and IPC
- authentication و integrity پیام؛
- replay protection؛
- sequence/order validation؛
- schema strict و unknown fields reject؛
- message truncation/corruption؛
- timeout، process crash، duplicate delivery؛
- worker privilege isolation و محدودیت write.

## F5 — Kill Switch (اولویت بحرانی)

سناریوها را با تست واقعی بازتولید کن:
- transition از CLEAR به ACTIVE؛
- failure پیش از write؛
- partial write؛
- atomic replace failure؛
- canonical store missing/corrupt؛
- marker missing/corrupt/mismatch؛
- marker stale generation؛
- total storage failure؛
- read-after-failure؛
- restart/recovery؛
- concurrent activation از processهای مستقل؛
- interleaving transition و recovery؛
- Windows path/permission/newline/replace semantics؛
- crash در هر نقطه persistence.

**Invariant قطعی:** هیچ خطای persistence، marker loss، race یا recovery نباید باعث شود وضعیت نامطمئن به CLEAR تبدیل شود. در ambiguity، وضعیت باید ACTIVE/DENY یا حالت غیرمجاز برای ادامه باشد.

PR #40 را از API زنده بخوان؛ delta واقعی را نسبت به Candidate استخراج کن. CI سبز به‌تنهایی پذیرش نیست. F5 فقط پس از تست و Inspector مستقل روی exact frozen target قابل پذیرش است.

## F6 — Execution Boundary
- عدم امکان دورزدن firewall؛
- نبود execution path جایگزین؛
- deny در حالت authorization نامعتبر؛
- هیچ اتصال/سفارش در این مأموریت انجام نشود.

## F7 — Audit and Redaction
- redaction برای JSON، bearer، token، credential و exception؛
- جلوگیری از log leakage؛
- integrity و append-only audit؛
- خطای redaction نباید به log خام منجر شود.

## F8 — Adversarial Verification
- boundary/fuzz/property tests در محدوده ابزار موجود؛
- concurrency/crash/fault injection؛
- mutation probes؛
- regression suite؛
- negative tests باید در صورت حذف حفاظت fail شوند.

## خروجی

- `FIREWALL_REASSESSMENT.md`
- `F5_FAILURE_MATRIX.md`
- `SECURITY_FINDINGS.md`
- evidence مجزا و hash شده برای هر run.

## Gate 3

هیچ F1–F8 را فقط بر اساس تعداد تست یا historical acceptance دوباره PASS نکن. F5 و execution boundary اگر مستقل اثبات نشوند، BLOCKED می‌مانند. اصلاحات مجاز را انجام بده و تست کن؛ تست‌ها را تضعیف نکن.

---

# 8. مرحله 4 — Trusted Inspector و Attestation واقعی

**هدف:** Candidate نتواند Harness، گزارش، manifest یا verdict مورد اعتماد را کنترل یا جعل کند.

قرارداد `PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md` مرجع حداقل trust boundary است.

## الزامات طراحی

1. Inspector harness و verifier باید خارج از Candidate-controlled code باشند.
2. harness revision، script digest و dependency lock digest pin شوند.
3. candidate در محیط محدود اجرا شود؛ write access به harness، verifier، trust roots و evidence نهایی نداشته باشد.
4. snapshot قبل و بعد از اجرا گرفته شود.
5. detached processes متوقف و scratch write access بسته شود، سپس evidence نهایی runner-owned ساخته شود.
6. trusted workflow identity از signed provenance استخراج شود، نه از report field.
7. Candidate SHA و Guardian subtree tree SHA از trusted context بیایند.
8. evidence bundle شامل path، byte length و SHA-256 همه فایل‌ها باشد.
9. report و bundle به run ID، attempt، event، repository identity، workflow path/ref و harness identity متصل شوند.
10. freshness و anti-replay enforce شود.
11. verifier خارج از candidate-controlled code اجرا شود.
12. مالکیت/هویت Owner از Inspector provenance مستقل باقی بماند.

## تست‌های منفی اجباری

- امضای معتبر؛
- repository اشتباه؛
- workflow path/ref اشتباه؛
- event نامعتبر؛
- harness SHA اشتباه؛
- candidate SHA اشتباه؛
- Guardian tree SHA اشتباه؛
- report دست‌کاری‌شده؛
- bundle دست‌کاری‌شده؛
- evidence مفقود/اضافی/تکراری؛
- provenance منقضی؛
- run replay؛
- attempt mismatch؛
- verifier/network outage؛
- trust root ناموجود؛
- forged lookalike؛
- candidate تلاش کند harness یا report را بازنویسی کند؛
- قطع فرایند هنگام finalize.

تا زمانی که تمام negative cases fail-closed نباشند، `scripts/phase12_gate.py::inspector_pass()` باید False باقی بماند و `INSPECTOR_PASS_MISSING` حذف نشود.

**ممنوع:** تبدیل gate به True ثابت، پذیرش JSON محلی، boolean، env var، artifact upload، SHA sidecar یا self-reported PASS به‌عنوان attestation.

## خروجی

- `INSPECTOR_TRUST_ARCHITECTURE.md`
- verifier و تست‌ها در محل مورد توافق و خارج از trust boundary Candidate؛
- `ATTESTATION_TEST_MATRIX.md`
- evidence bundle و verification transcript.

## Gate 4

فقط با signature/provenance معتبر، harness مستقل، exact candidate binding، anti-replay و تمام negative tests PASS می‌توان Inspector gate را باز کرد. در غیر این صورت BLOCKED و fail-closed باقی بماند. Inspector PASS فقط `ELIGIBLE_FOR_OWNER_REVIEW` است، نه مجوز account read یا معامله.

---

# 9. مرحله 5 — PR، Branch و Integration Reconciliation

**هدف:** رفع پراکندگی تغییرات بدون merge کور.

PRهای #38 تا #47 و هر PR مرتبط جدید را مجدداً از GitHub زنده بررسی کن. شماره‌ها و branch names ثابت یا کامل فرض نشوند.

برای هر PR:
- exact head/base SHA؛
- changed files و patch؛
- ahead/behind؛
- commit ancestry؛
- check runs برای همان head؛
- review threads و unresolved comments؛
- mergeability و draft state؛
- overlap با سایر PRها؛
- وابستگی‌ها و خطر regression؛
- وضعیت نهایی پیشنهادی.

PR #44 و #45 را به دلیل وابستگی و divergence با هم تحلیل کن. PR #46 را مستقل از PRهای والد ارزیابی نکن. PR #47 یا EA مستقل را با Guardian یکی فرض نکن.

برای هر تغییر تصمیم INCLUDE / EXCLUDE / REWORK / DEFER / BLOCKED ثبت کن. هیچ PR را برای ظاهر تمیز مخزن merge یا close نکن.

## خروجی

- `PR_RECONCILIATION.md`
- `OVERLAP_MATRIX.json`
- `INTEGRATION_DECISION.md`
- patch plan و تست‌های integration.

## Gate 5

تمام تغییرات موردنیاز Candidate باید تعیین تکلیف شده باشند. هر ادغام مجاز فقط در branch کاری و پس از تست انجام شود. main دست‌نخورده بماند.

---

# 10. مرحله 6 — Ledger، Persistence و Integrity

**هدف:** اطمینان از اینکه state، audit، ledger، migration و recovery با هم سازگارند.

بررسی کن:
- append-only guarantees؛
- event identity و idempotency؛
- duplicate event و replay؛
- sequence monotonicity؛
- atomic transaction و crash consistency؛
- WAL/synchronous policy؛
- migration provenance و applied migration immutability؛
- hash chain، manifest و pin consistency؛
- tamper detection؛
- concurrent writers؛
- partial recovery؛
- orphan rows/files؛
- schema drift؛
- backup/restore؛
- fail-closed on corrupt/missing storage.

PR #43 و تغییرات ledger را از نظر code، tests، migrations، CI و review بررسی کن. Hash pinها را فقط با فایل/محتوای دقیق همان Revision مقایسه کن؛ برای سبز کردن gate آن‌ها را جابه‌جا نکن.

## Gate 6

هر invariant persistence باید با تست خرابی/بازیابی و شواهد قابل بازتولید پوشش داده شود. اگر reader پس از storage failure می‌تواند CLEAR یا state permissive ببیند، D1 BLOCKED است.

---

# 11. مرحله 7 — Data Provenance، Timezone و Broker Specification

**هدف:** هیچ نتیجه market-data یا backtest بر timestamp، calendar یا economics حدسی متکی نباشد.

## Data provenance

برای هر dataset ثبت کن:
- منبع و مالکیت/license؛
- broker/server و symbol دقیق؛
- timeframe؛
- تاریخ شروع/پایان؛
- timezone اصلی؛
- روش استخراج؛
- timestamp semantics؛
- gaps، duplicates، reversals، invalid OHLC؛
- missing intervals؛
- revisions؛
- digest؛
- transform history.

داده محلی یا غیرمجاز را commit نکن.

## Timezone

- timezone بروکر و UTC را از شواهد معتبر تعیین کن؛
- DST rule را با تاریخ‌های واقعی و مرزهای تغییر ساعت آزمایش کن؛
- ambiguous/nonexistent local times را رد یا صریحاً مدیریت کن؛
- double conversion و Windows local timezone confusion را تست کن؛
- هیچ offset ثابت را بدون مدرک به همه تاریخچه تعمیم نده؛
- timezone service باید داده/قواعد versioned و قابل audit داشته باشد.

## Broker XAUUSD economics/session

با سند معتبر و زمان‌دار بررسی کن:
- symbol identity؛
- contract size؛
- tick size/value؛
- digits؛
- volume min/max/step؛
- stop/freeze levels؛
- quote currency و conversion؛
- spread؛
- commission؛
- slippage assumptions؛
- swap/financing؛
- trading sessions؛
- holidays/early close/rollover؛
- broker DST behavior.

تقویم CME به‌تنهایی اثبات ساعات CFD بروکر نیست.

## Gate 7

تا زمانی که data provenance، timezone و broker schedule معتبر نیست:
- Reference Backtest = BLOCKED؛
- market-based risk ranking = NOT_VERIFIED/BLOCKED؛
- هیچ performance یا profitability claim مجاز نیست.

کار مستقل timezone unit tests و validator offline را می‌توان ادامه داد، اما نتایج بازار را جعل نکن.

---

# 12. مرحله 8 — Backtest و Research Integrity

**هدف:** صحت روش‌شناسی و reproducibility؛ نه بهینه‌سازی برای سود ظاهری.

بررسی و تست کن:
- closed-bar only؛
- feature availability timestamp؛
- no look-ahead؛
- no same-bar leakage؛
- deterministic event ordering؛
- spread/slippage/commission/swap؛
- gaps و rejected/partial fill assumptions؛
- position sizing؛
- trade ledger؛
- equity/drawdown/exposure calculations؛
- data digest و config digest؛
- stream/batch parity؛
- seed control؛
- run manifest و exact reproducibility.

## Statistical integrity

در صورت وجود/ادعا:
- PSR، DSR، PBO، CSCV؛
- bootstrap؛
- walk-forward؛
- purging و embargo؛
- multiple testing correction؛
- selection/survivorship bias؛
- regime selection؛
- confidence calibration؛
- uncertainty intervals.

هر metric باید به کد محاسبه، ورودی، فرمول، تست و manifest وصل باشد. اعداد بدون implementation/evidence معتبر نیستند.

**ممنوع:** تغییر threshold، preregistration یا test window پس از مشاهده نتیجه برای بهبود verdict. نتایج منفی باید حفظ شوند.

## Gate 8

بدون داده تاریخی معتبر، reference backtest را اجرا/قبول‌شده معرفی نکن. می‌توان engine را با synthetic fixtures برای صحت نرم‌افزاری تست کرد، ولی خروجی synthetic فقط software test است و market evidence نیست.

---

# 13. مرحله 9 — Machine Learning و ML-012

**هدف:** تکمیل شکاف‌های واقعی بدون شروع دوباره و بدون ورود مدل تأییدنشده به مسیر تصمیم تولیدی.

ابتدا همه پیاده‌سازی‌ها و پذیرش‌های معتبر قبلی را inventory کن. کارهای کامل را دوباره نساز.

## بررسی‌ها

- feature engineering و feature timestamp؛
- label construction؛
- triple-barrier؛
- meta-labeling؛
- same-bar bias؛
- overlapping labels؛
- fractional differentiation؛
- volatility regime؛
- chronological split؛
- walk-forward؛
- purging/embargo؛
- calibration؛
- class imbalance؛
- probability quality؛
- feedback denominator و data lineage؛
- reproducibility؛
- model serialization/security؛
- versioning؛
- drift monitoring؛
- rollback؛
- automatic promotion controls.

## ML-012

وضعیت واقعی ML-012 را از فایل‌ها، runner، config، preregistration و evidence بررسی کن:
- config keys؛
- preregistration lock؛
- input validation؛
- deterministic runner؛
- final JSON schema؛
- experiment manifest؛
- hashes؛
- failure handling؛
- rerun parity؛
- no fabricated output.

اگر runner/config bug دارد، با تست رگرسیون اصلاح کن. خروجی نهایی ناقص را با JSON ساختگی جایگزین نکن. اگر اجرای معتبر به داده/مجوز نیاز دارد، BLOCKED ثبت کن.

## حاکمیت مدل

XGBoost/LightGBM یا هر مدل دیگر صرفاً ابزار تحقیق/مقایسه است. هیچ مدل:
- به‌تنهایی اختیار تصمیم ندارد؛
- نمی‌تواند Risk/Firewall را override کند؛
- خودکار به production promote نمی‌شود؛
- نمی‌تواند threshold یا policy را خود تغییر دهد.

ML v2 تا پذیرش مستقل، خارج از production بماند.

## Gate 9

هر ادعای ML باید به dataset, feature, label, split, code, config, model, run manifest و evidence متصل باشد. نبود هر حلقه = NOT_VERIFIED/BLOCKED، نه PASS.

---

# 14. مرحله 10 — Product Capability Gaps و یکپارچگی تصمیم

**هدف:** قابلیت‌های هدف محصول را از foundation/partial/missing به وضعیت مهندسی شفاف برسانی، بدون عبور از مجوزها.

بر اساس `GUARDIAN_INTELLIGENCE_TARGET.md` و `GUARDIAN_INTELLIGENCE_GAP_AUDIT.md`، هر capability را جداگانه تعیین تکلیف کن.

## قابلیت‌های مهم

1. **Historical similarity retrieval**
   - time-safe feature store؛
   - فقط داده در دسترس زمان تصمیم؛
   - nearest-neighbor/cluster قابل توضیح؛
   - حداقل sample count؛
   - توزیع outcome و uncertainty، نه فقط average؛
   - no-lookahead tests.

2. **Capital allocation and durable ledger**
   - Balance و Equity مفهومی جدا؛
   - cash-flow-aware daily P/L؛
   - open و pending exposure؛
   - reservation و release idempotent؛
   - owner-approved allocation policy.
   - تا مجوز لازم، فقط synthetic/offline contract؛ هیچ account read واقعی.

3. **Exposure reconciliation**
   - pending orders؛
   - partial fills؛
   - duplicate prevention؛
   - restart recovery؛
   - event reconciliation.
   - این مأموریت فقط offline/synthetic tests را مجاز می‌داند.

4. **Decision evidence journal**
   - data snapshot hash؛
   - feature/model version؛
   - retrieved cases؛
   - costs؛
   - risk decision؛
   - final NO TRADE/REVIEW decision؛
   - outcome linkage.

5. **News/event risk**
   - source attribution؛
   - timestamp/freshness؛
   - stale feed denial؛
   - blackout rules فقط با سیاست مصوب.

6. **Correlation/concentration**
   - exposure aggregation؛
   - shared risk drivers؛
   - pending/open exposure together؛
   - limits فقط با approval معتبر.

7. **ML governance**
   - calibration/drift/rollback؛
   - immutable candidate؛
   - independent validation؛
   - no automatic promotion.

8. **Second Brain**
   - owner-gated؛
   - schema lock و implementation فقط با مجوز صریح؛
   - تا آن زمان design-only.

## Gate 10

قابلیت ناقص را با نام «آماده» نمایش نده. هر capability باید acceptance criteria، tests، evidence و review داشته باشد. بخش‌های owner-gated را با نیاز دقیق تصمیم مالک ثبت کن و کار مستقل را ادامه بده.

---

# 15. مرحله 11 — Integration و Operational Readiness آفلاین

**هدف:** مسیر راه‌اندازی، کارکرد، شکست و بازیابی اجزا در حالت آفلاین قابل پیش‌بینی باشد.

سناریوهای الزامی:
1. startup با config ناقص؛
2. unknown config key؛
3. نبود/خرابی data؛
4. storage unavailable؛
5. corrupt ledger؛
6. worker crash؛
7. IPC timeout/corruption/replay؛
8. kill-switch activation؛
9. restart پس از ACTIVE؛
10. recovery ناقص؛
11. duplicate request؛
12. concurrent process؛
13. revision/config mismatch؛
14. shutdown وسط write؛
15. dependency import failure.

بررسی:
- startup order؛
- dependency injection؛
- health checks؛
- resource lifecycle؛
- graceful shutdown؛
- state persistence؛
- recovery؛
- error propagation؛
- audit trail؛
- idempotency؛
- read-only preflight.

هیچ سناریویی نباید به MT5، حساب یا سفارش وصل شود.

## Gate 11

برای هر سناریو expected state، observed state و evidence وجود داشته باشد. حالت نامطمئن باید NO TRADE/DENY/ACTIVE باشد. هر مسیر permissive ناشناخته، D1 blocker است.

---

# 16. مرحله 12 — Clean Checkout، Dependency و CI

**هدف:** شخص ثالث بتواند از یک checkout پاک، محیط و تست‌های نرم‌افزاری را طبق دستورالعمل پروژه بازتولید کند.

## محیط هدف

- Windows 10 (یا runner پشتیبانی‌شده ثبت‌شده در پروژه)
- Python 3.11.8 x64
- مسیر مورد انتظار در محیط مالک: `C:\Python311\python.exe`
- virtual environment محلی پروژه: `.venv\`

Python 3.10/3.12 یا سایر نسخه‌ها فقط طبق matrix مصوب CI تست شوند. نتیجه آن‌ها جایگزین Python 3.11.8 هدف نیست.

## بررسی نصب

- requirements/lock consistency؛
- hash verification؛
- dependency provenance؛
- hidden imports؛
- optional dependency behavior؛
- no network requirement for unit tests؛
- no local market-data dependency؛
- no untracked fixture dependency؛
- clean path handling on Windows؛
- documented setup and failure diagnostics.

Dependency جدید را نصب یا اضافه نکن مگر با تأیید کتبی مالک. اگر package از قبل در runner موجود است، وجود و نسخه آن را ثبت کن؛ وجود package مجوز افزودن به lock نیست.

## اجرای exact-head

برای Candidate نهایی، در محیط مجاز، دستورهای متناسب با ساختار واقعی پروژه را اجرا کن. حداقل:

```powershell
C:\Python311\python.exe --version
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src scripts tests
.\.venv\Scripts\python.exe scripts\preflight.py
git diff --check
```

همچنین اجرا کن:
- focused security tests؛
- full Guardian suite؛
- full repository suite فقط اگر پروژه آن را پشتیبانی کند؛
- quality/static checks؛
- phase gate؛
- dependency integrity؛
- deterministic rerun.

قبل از اجرا commandهای واقعی را از README/CI/pyproject استخراج کن. اگر فایل/فرمان وجود ندارد، آن را جعل نکن؛ NOT_RUN و دلیل ثبت کن.

برای هر run ثبت کن:
- candidate SHA و tree SHA؛
- OS/build؛
- Python executable/version/architecture؛
- dependency lock digest؛
- exact command؛
- start/end UTC؛
- exit code؛
- test count/pass/fail/error/skip؛
- coverage با روش و scope؛
- log/artifact digest؛
- workflow URL و run ID.

CI فقط برای همان SHA معتبر است. commit جدید تمام شواهد وابسته به exact HEAD را منقضی می‌کند.

## Gate 12

Clean checkout و exact-head checks باید قابل بازتولید باشند. اگر Windows/Python 3.11.8 runner در دسترس نیست، آن قسمت NOT_VERIFIED/BLOCKED بماند. نتیجه Python دیگری را جایگزین نکن.

---

# 17. مرحله 13 — Documentation، Governance و Evidence Package

**هدف:** هیچ وضعیت متناقض، ادعای تاریخی گمراه‌کننده یا evidence غیرقابل بازیابی باقی نماند.

## مستندات

در صورت نیاز و فقط پس از بررسی فایل موجود، این‌ها را به‌روز کن:
- `README.md`
- `PROJECT_STATE.md`
- `DECISIONS_LOG.md` (append-only)
- `CHANGELOG.md`
- phase plans
- architecture/security docs
- recovery/installation/testing runbooks
- handoff documents
- evidence index
- known limitations
- delivery report.

هیچ پذیرش تاریخی را پاک نکن؛ تاریخچه را حفظ و وضعیت current-head را جداگانه اضافه کن. عدد تست، coverage، hash، workflow ID و timestamp را فقط از خروجی واقعی استخراج کن.

## Evidence package

برای هر مرحله مسیر یکتا ایجاد کن:

`evidence/delivery-mission/<UTC_RUN_ID>/<STAGE_ID>/`

حداقل:
- `RUN_METADATA.json`
- `COMMANDS_AND_RESULTS.md`
- `TEST_SUMMARY.json`
- `FINDINGS.md`
- `FIXES.md`
- `MANIFEST.sha256`

Evidence باید:
- immutable باشد؛
- بعد از تولید ویرایش نشود؛
- exact commit/tree را مشخص کند؛
- هر فایل را با byte length و SHA-256 معرفی کند؛
- خروجی خام لازم برای بازتولید را نگه دارد؛
- secret، داده بازار و اطلاعات حساب نداشته باشد.

اگر evidence از GitHub قابل بازیابی نیست، تحویل نشده است. از مسیرهای مبهم یا لینک ساختگی استفاده نکن.

## Mirror logs

اگر قرارداد mirror برای `docs/agent-log/` و `ایجنت/agent-log/` برقرار است:
- همان فایل را byte-for-byte در هر دو مسیر ثبت کن؛
- SHA-256 دو نسخه را مقایسه کن؛
- parity را با خروجی واقعی ثابت کن؛
- فایل قبلی را بازنویسی نکن.

## Gate 13

مستندات، source و evidence باید برای exact candidate هم‌راستا باشند. تناقض status یا digest، blocker است. مستندات نباید با کد یا گزارش تاریخی اشتباه شوند.

---

# 18. مرحله 14 — Final Acceptance و تحویل D1

فقط یک Candidate نهایی را freeze کن. بعد از freeze:
- source تغییر نکند؛
- exact-head tests اجرا شوند؛
- trusted Inspector روی همان Candidate اجرا شود؛
- evidence bundle نهایی ساخته شود؛
- verifier آن را تأیید کند؛
- تغییر بعدی به معنی Candidate جدید و تکرار تمام checks وابسته باشد.

## معیارهای پذیرش D1

| ID | شرط | وضعیت لازم |
|---|---|---|
| D1-01 | Canonical source/ancestry | PASS |
| D1-02 | Critical modules integrated | PASS |
| D1-03 | F5 persistence/recovery/concurrency | PASS |
| D1-04 | Firewall/execution boundary | PASS |
| D1-05 | Trusted Inspector independent | PASS |
| D1-06 | Signed provenance/attestation verifier | PASS |
| D1-07 | Exact-head full suite | PASS |
| D1-08 | compileall/static/preflight | PASS |
| D1-09 | Clean checkout reproducibility | PASS |
| D1-10 | Evidence manifest/hash integrity | PASS |
| D1-11 | Documentation consistency | PASS |
| D1-12 | Known blockers/limitations explicit | PASS |
| D1-13 | GitHub publication/retrievability | PASS |
| D1-14 | No unauthorized account/execution activity | PASS |

اگر هر معیار حیاتی NOT_VERIFIED، FAIL یا BLOCKED باشد، D1 PASS نیست.

## Final verdict

یکی از این وضعیت‌ها را انتخاب کن:

- `ENGINEERING_COMPLETE` — همه معیارهای D1 با evidence معتبر پاس شده‌اند.
- `ENGINEERING_COMPLETE_WITH_EXTERNAL_BLOCKERS` — D1 کامل است و فقط موضوعات خارج از دامنه D1 مانند D2 owner authorization، data access یا broker evidence باقی مانده‌اند؛ این وضعیت فقط وقتی مجاز است که هیچ blocker مهندسی D1 باقی نمانده باشد.
- `PARTIALLY_COMPLETE` — بخشی از کار انجام شده اما معیارهای D1 کامل نیست.
- `BLOCKED` — یک یا چند blocker حیاتی مانع پذیرش است.

برای این verdictها درصد ساختگی نساز. اگر درصد پیشرفت ارائه می‌کنی، وزن هر معیار را قبل از محاسبه تعریف کن، evidence-based باشد و تعداد blockerهای بحرانی را جدا نشان بده.

---

# 19. جلوگیری از درجا زدن و مدیریت کار تا پایان

## 19.1 Task Ledger اجباری

یک فایل واحد و پایدار برای task tracking نگه دار؛ اگر فایل موجود است آن را تکمیل کن، فایل مشابه جدید نساز. هر Task باید این ستون‌ها را داشته باشد:

| Task ID | Stage | Description | Priority | Status | Exact SHA | Evidence | Reviewer | Remaining Work |
|---|---|---|---|---|---|---|---|---|

Priority:
- P0: امنیت، داده/شواهد، canonical source، F5، Inspector، exact-head trust.
- P1: integration، clean checkout، CI، ledger، data/timezone، ML-012.
- P2: product gaps، documentation، maintainability.

## 19.2 قاعده انتخاب کار بعدی

پس از بستن هر Task:
1. blockerها و وابستگی‌ها را دوباره محاسبه کن؛
2. بالاترین اولویتِ بدون وابستگی مسدود را انتخاب کن؛
3. همان Task را کامل کن؛
4. از شروع چند کار نیمه‌تمام هم‌زمان خودداری کن؛
5. فقط کارهای واقعاً مستقل را موازی کن.

## 19.3 منع چرخه بی‌پایان audit

- finding تکراری را با ID قبلی پیوند بده؛
- audit قبلی را بدون شاهد تازه تکرار نکن؛
- هر finding باید remediation owner، closure test و evidence path داشته باشد؛
- «گزارش جدید» جای اصلاح را نمی‌گیرد؛
- پس از اصلاح، آزمون و reviewer را انجام بده؛
- finding بسته‌شده را دوباره باز نکن مگر regression یا شاهد تازه وجود داشته باشد.

## 19.4 معیار پیشرفت هر جلسه

هر جلسه باید حداقل یکی از این خروجی‌ها را داشته باشد:
- یک Task واقعی PASS و بسته شده؛
- یک defect بازتولید و اصلاح‌شده با regression test؛
- یک blocker خارجی دقیق و قابل اقدام مستند شده؛
- یک integration decision مبتنی بر ancestry/evidence؛
- یک stage gate بسته‌شده.

اگر هیچ‌کدام حاصل نشد، ادعای پیشرفت نکن.

## 19.5 ادامه خودکار

پس از هر Gate PASS، بی‌درنگ مرحله بعدی را شروع کن و برای اجازه دوباره جهت کارهای عادی در همین دامنه توقف نکن. برای تغییرات عادی و کم‌خطر در branch کاری، مجاز به اصلاح، تست، مستندسازی و تهیه evidence هستی؛ اما هیچ‌یک از محدودیت‌های امنیتی، مجوزهای معامله، branch protection یا نیاز به approval را دور نزن.

اگر به تصمیم مالک نیاز است:
- سؤال را فقط برای همان تصمیم ضروری مطرح کن؛
- دقیقاً بگو کدام فایل/عملیات/مقدار/ریسک نیازمند تصمیم است؛
- تا زمان پاسخ، آن gate را BLOCKED نگه دار؛
- سایر کارهای مستقل را ادامه بده.

---

# 20. قالب گزارش هر مرحله

هر مرحله را با همین ساختار در یک Markdown report ثبت کن:

1. **Stage / Gate ID**
2. **Verdict:** PASS / FAIL / BLOCKED / NOT_VERIFIED
3. **Candidate identity:** branch, commit SHA, tree SHA, parent
4. **Scope inspected:** files/modules/PRs
5. **Findings:** ID, severity, reproduction, root cause, impact
6. **Changes:** exact paths and purpose
7. **Tests:** exact commands, exit codes, counts, skips, runtime, environment
8. **Independent review:** reviewer identity, independence boundary, verdict
9. **Evidence:** exact path, artifact ID/URL, SHA-256
10. **Residual risks:** impact and closure condition
11. **Gate decision:** why next stage may or may not start
12. **Next task:** one concrete action

هیچ‌گاه فقط نتیجه کلی بنویس. همه ادعاهای مهم باید به مسیر و SHA متصل باشند.

---

# 21. قالب گزارش نهایی D1

گزارش نهایی باید دقیقاً این بخش‌ها را داشته باشد:

## A. Repository and Candidate
- repository؛
- final branch؛
- final commit SHA؛
- tree SHA؛
- base/ancestry؛
- PR links/status؛
- changed files؛
- commit list.

## B. Engineering Work
- defects found؛
- root causes؛
- fixes؛
- tests added؛
- remaining limitations.

## C. Verification
- OS/Python/dependencies؛
- exact commands؛
- exit codes؛
- focused/full test counts؛
- failed/error/skipped؛
- coverage scope؛
- CI run IDs/URLs and exact SHA؛
- clean checkout result.

## D. Independent Inspection
- trusted harness revision؛
- isolation design؛
- workflow identity/ref/event؛
- signer/provenance verification؛
- replay protection؛
- candidate/tree SHA؛
- evidence digest؛
- independent verdict.

## E. Evidence Delivery
- evidence directory؛
- GitHub links؛
- remote commit/tree SHA؛
- retrievability confirmation؛
- SHA256 manifest.

## F. Safety and Limitations
- confirmation no MT5/account/order activity؛
- `EXECUTION_AUTHORITY = NONE`؛
- A-04/risk policy status؛
- DEMO/LIVE status؛
- data/timezone/backtest/ML limitations؛
- known blockers.

## G. Final Verdict
یکی از `ENGINEERING_COMPLETE`، `ENGINEERING_COMPLETE_WITH_EXTERNAL_BLOCKERS`، `PARTIALLY_COMPLETE` یا `BLOCKED`، همراه با شواهد.

## H. Next Action
فقط یک اقدام بعدی مشخص. اگر D1 کامل شده، next action باید مربوط به تحویل/نگهداری باشد، نه فعال‌سازی معامله.

---

# 22. دستور شروع عملیاتی

اکنون اجرا را به این ترتیب آغاز کن:

1. تمام قوانین و اسناد بخش 1 را بخوان.
2. GitHub را دوباره query کن؛ SHAهای قدیمی این سند یا مکالمات را مبنای اعتماد قرار نده.
3. branch کاری مستقل از آخرین Candidate معتبر بساز؛ main را تغییر نده.
4. Stage 0 را انجام بده و خروجی‌ها را در مسیر evidence یکتا ثبت کن.
5. پس از PASS شدن Gate 0، Stage 1 را اجرا کن.
6. سپس Stageهای 2 تا 14 را به ترتیب و با رعایت dependencyها اجرا کن.
7. هر finding را بازتولید، اصلاح، تست، مستقل بررسی و مستند کن.
8. پس از هر Gate PASS، مرحله بعد را شروع کن.
9. اگر blocker داری، آن را ثبت کن و کارهای مستقل را ادامه بده.
10. در پایان، D1 را فقط با exact-head tests، trusted attestation و evidence کامل اعلام کن.

## فرمان نهایی

**پروژه را تا تحویل مهندسی D1 ادامه بده؛ نه تا پایان نوشتن یک گزارش.**

گزارش بدون اصلاح، اصلاح بدون تست، تست بدون evidence، evidence بدون exact SHA، و PASS بدون Inspector مستقل، تحویل محسوب نمی‌شوند.

زنجیره تحویل باید کامل و قابل راستی‌آزمایی باشد:

`canonical source → controlled changes → exact-head tests → independent trusted inspection → signed attestation → immutable evidence → honest delivery verdict`

اگر هر حلقه مفقود است، verdict صحیح `BLOCKED` یا `PARTIALLY_COMPLETE` است.

**هیچ سودآوری، Scientific Validation، DEMO readiness، LIVE readiness یا Trading Authorization را ادعا نکن.**
