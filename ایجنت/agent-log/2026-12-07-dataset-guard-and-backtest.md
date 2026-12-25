# 2026-12-07 — گارد تفکیک‌پذیری داده، برش دامنه، و بک‌تست کاوشی روی دیتاست مالک

- ROLE: Developer · ACTOR: AutoClaw (agent نشست دسکتاپ، حساب مالک)
- SCOPE: مجاز — `src/xauusd_research/{validation,cli,report}.py`، `scripts/{quality,make_fixture,audit_dataset}.py`،
  `tests/{test_validation,test_cli}.py`، `docs/evidence/`، `docs/OPTIMIZATION_2026-12-07.md`، `vault/STATUS.md`،
  بازگرداندن `ایجنت/xauusd-guardian/کمبود-در-پروژه.md`. خارج از دامنه — `legacy/source/` (قرنطینه، دست‌نخورده)،
  کد `ایجنت/xauusd-guardian/src` (تغییر نکرد)، MT5/سفارش، merge، push، بازنویسی شواهد قبلی.
- BASE: branch `fix/w1-timezone-validation` · HEAD `a12185544473a57e565a0efde513f7be1d92d3f9` · worktree در شروع ۸۸ مسیر dirty/untracked (کار کاربر، دست‌نخورده ماند) · snapshot پس از کار `manifest sha256=bf51739ed70b94d37bdbbbe8b8919061c14d281a4163ab6f80ee726f30c01eee` (۲۰۷۶ فایل؛ بدون `.git`, `.venv`, `.zwork`, کش‌ها) در `artifacts/bt-20261207/snapshot-after.txt` (کامیت‌نشده؛ `artifacts/*` در gitignore است)
- CHANGED:
  - `src/xauusd_research/validation.py` — `9ee93ebf15b5e1f9857c1f22cd9701a839af12b9034e8fd90d3267da77524478`
  - `src/xauusd_research/cli.py` — `993712bea0d2a2c2d962985e3276b78374af8f5eaf64a09f8464cf249c942262`
  - `src/xauusd_research/report.py` — `cad1bc3cda4aa186ad27481e9116ba43308cc24a3e073e933c11da42222bd70a`
  - `scripts/quality.py` — `09156cb2eaa4c9392c7942a1031f62b26ca87b3d55ee658a7429d14c71921130`
  - `scripts/make_fixture.py` — `58db97e3d6c764bfb513e62a18245d2624e9e98b7bb4ba728b0a981c00d2f54d`
  - `scripts/audit_dataset.py` — `583e9dc67ae04630978fa2a426a7a9370da9ab31d251ed540acfae6023db0533`
  - `tests/test_validation.py` — `920f1593afec97bf3a824efda85d74aa3161f141d3f560623bac5081f57448d6`
  - `tests/test_cli.py` — `67cb9c027589fa501a2857b385b6105072f23be9e3627d108fb8f0be8e7d9d44`
  - `docs/evidence/2026-12-07-dataset-and-backtest.md` — `747a71a29b44f180476bd5f3a5d4d8ad6ea0908fdc396847bf822d217dd8bd43`
  - `docs/OPTIMIZATION_2026-12-07.md` — `b73e0a87c56c04a9e61b0d52f1918f2e6f301d0adbc23608f7aec62e9ef7dee3`
  - `vault/STATUS.md` — `c008634e4f2be07806190799bce9b869919d74c728f9b1e511182d55323bf4ba`
  - `ایجنت/xauusd-guardian/کمبود-در-پروژه.md` (بازگردانده‌شده، بایت‌به‌بایت از `artifacts/wt-p05/ایجنت/xauusd-guardian/`) — `942e88147307d8a64debe53917fcba432f7f43fa013aeea3707dbc113e5d5fe5`
- TESTS:
  - `python scripts/quality.py` → exit **0**، ۱۲۹ تست، ۰ failure، ۰ error، پوشش ۹۴٫۹۵٪ (پیش از کار: کرش `TypeError` + ۲ خطای `data/sample_300k.tsv` غایب)
  - `python scripts/audit_dataset.py --csv <CSV> --md … --json …` → exit **0**، ۲٬۵۵۵٬۱۴۳ ردیف، ۰ زمان تکراری، ۰ ترتیب معیوب
  - `python run_mvp.py run … --mode stream` (کل فایل) → exit **2** `INVALID_DATA` / `MIXED_RESOLUTION` (پیش از اصلاح: exit **0**، ۳٬۱۱۷ معامله)
  - `python run_mvp.py run … --start 2017-10-10 --end 2024-12-31 --broker-profile config\scenario_s3.json` → exit **0**، ۳٬۱۱۰ معامله، net −۵۴۹٫۱۱
  - `python run_mvp.py run …` (همان دامنه، بدون پروفایل هزینه) → exit **0**، ۳٬۱۱۰ معامله، net +۶۲۱٫۱۳
  - `python run_mvp.py run … --end 2017-08-08 --broker-profile config\scenario_s3.json` → exit **0**، ۳ معامله، net −۲۵۷٫۳۵
  - `python run_mvp.py run … --end 2017-10-08 …` → exit **2** `MIXED_RESOLUTION` (سال ۲۰۱۷ در این برش H1 است)
- VERDICT: **BLOCK** برای اعتبارسنجی استراتژی (`G-01`, `G-02`, `G-04`, `G-05`, `G-06` باز) / **PASS** برای گارد داده و دروازهٔ کیفیت. این ورودی بازرسی مستقل نیست؛ حکم مستقل روی این HEAD وجود ندارد.
- EVIDENCE:
  - `docs/evidence/2026-12-07-dataset-and-backtest.md` — `747a71a29b44f180476bd5f3a5d4d8ad6ea0908fdc396847bf822d217dd8bd43`
  - `docs/evidence/2026-12-07/data-audit.md` — `a362951139ba6a1b1b878aedcd93cefe15b9c4921cb238c3b84241f6fb6a2433`
  - `docs/evidence/2026-12-07/data-audit.json` — `5cdb83b2fd93cc9f8e9f26a244f0efb3048a5e15050192b6515e834b3fd04114`
  - `docs/evidence/2026-12-07/run-before-full.summary.json` — `98b1e23186c7be527e6f0cbd5b15dea5b7de3ab1809cfa61189c63248ff6b5bd`
  - `docs/evidence/2026-12-07/run-m1-2017-2024.summary.json` — `73c93a89a0a3debad0b0123b00a415697e52cdeb512128454cc94cf8e549350b`
  - `docs/evidence/2026-12-07/run-m1-nocost.summary.json` — `ffc992b4c5493440e0ea5dd4522325049355e94a8b9255d916620a6e3492c43f`
  - `docs/evidence/2026-12-07/run-d1-2008-2017-08.summary.json` — `74bbbd6511e591687f2ebb70e35d19fcc717e6b1c38242de68d8dcc58e1d0887`
  - `docs/evidence/coverage.md` — `a5cf4044fe9c1f53aa302cda7dce9688f394b281ce2e2978393c042e3849bcc3`
  - دیتاست ورودی: ۱۵۴٬۹۹۴٬۱۵۶ بایت، sha256 `ad67e3839e1bdc2b871386e6f4258ec09e460fe2a88ad57d0f200a283dc015b5` (کامیت نشد؛ gitignored)
- REMAINING:
  - `G-01` بازرسی مستقل روی این HEAD انجام نشده (`INDEPENDENCE_NOT_ESTABLISHED`).
  - `G-02` هیچ merge/push انجام نشد؛ ادغام به main نیازمند مجوز مالک است.
  - `G-04` اثبات DST/provenance با منبع دوم باز است؛ کمیسیون رسمی بروکر (`G-03`) تأییدنشده است.
  - `G-05`/`G-06` پیش‌ثبت گرید و OOS منجمد انجام نشد؛ نتایج این ثبت «کاوشی» است و مجوز استنتاج عملکردی نمی‌دهد.
  - گارد تفکیک‌پذیری سال‌محور است؛ فایلی با دو رژیم در یک سال ولی سال غالب یکتا را رد نمی‌کند.
