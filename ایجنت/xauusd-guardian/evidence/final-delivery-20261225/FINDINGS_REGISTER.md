# FINDINGS_REGISTER — Master Execution Mission

هر نقص: ID یکتا، مسیر دقیق، شدت، اثر، بازتولید، اصلاح، تست لازم، وضعیت، شاهد.
یافته‌های تاریخی F-01..F-22 (پوشهٔ `pr44-release-gate-20261225/`) دست‌نخورده‌اند؛
این ثبت فقط یافته‌های جدید این مأموریت (MF) را فهرست می‌کند و در انتها وضعیت Fها را ارجاع می‌دهد.

شدت‌ها: Critical = اجرای ناخواسته/نشت کلید/از دست رفتن داده؛ High = fail-open یا دادهٔ فاسدِ پذیرفته‌شده؛
Medium = رفتار نادرست محدودشده؛ Low = نقص جزئی/robustness.

| ID | مسیر/موقعیت | شدت | نقص (بازتولیدشده قبل از اصلاح) | اصلاح | تست رگرسیون | وضعیت | شاهد |
|---|---|---|---|---|---|---|---|
| MF-01 | `src/xauusd_research/schema.py` `_num` | High | `float("NaN")`/`float("inf")` در CSV پذیرفته می‌شد؛ مقایسه‌های NaN همه False‌اند پس قیمت غیرمتناهی از ولیدیشن OHLC/positivity هم رد نمی‌شد | رد `not math.isfinite` با `SchemaError` | `SchemaFiniteTests` (۲ تست) | FIXED | `ff45cf8` |
| MF-02 | `src/xauusd_research/validation.py` `feed` | High | کندل NaN هیچ issueای نمی‌گرفت (`p <= 0` برای NaN برابر False) | بررسی صریح finiteness در همان کد `NON_POSITIVE_PRICE` | `test_validator_flags_nonfinite_with_distinct_times` | FIXED | `ff45cf8` |
| MF-03 | `src/xauusd_research/costs.py` `BrokerProfile.from_dict` | High | NaN/inf/string/bool برای همهٔ فیلدهای عددی پذیرفته می‌شد (`spread=NaN` → `cost_per_trade()=nan`)؛ `lot_step<=0` چک گرید را دور می‌زد؛ `tick_size/tick_value=0`، `min_lot<=0`، `swap=NaN` پذیرفته؛ `max_lot` اصلاً خوانده نمی‌شد | همهٔ فیلدها: نوع JSON number واقعی (bool ممنوع) + متناهی؛ مثبت‌بودن اجباری برای contract/point/tick/lots/min_lot/lot_step؛ swap متناهی؛ `max_lot` اختیاری ولی اگر باشد مثبت و `lots<=max_lot` | `BrokerProfileStrictTests` (۹ تست) | FIXED | `ff45cf8` |
| MF-04 | `src/xauusd_research/ml_engine/regime_tree.py` `classify` | High | ویژگی NaN → خروجی `ALLOW_RANGE` با ریسک‌مالتیپلایر ۱٫۰ (fail-open قابل معامله) | NaN/inf در هر ویژگی → `VOLATILITY_SHOCK` + `CASH_LOCKOUT` + ریسک ۰٫۰؛ سازنده آستانه‌های NaN را رد می‌کند؛ `extract_features` پنجرهٔ NaN را رد می‌کند | `MLBoundaryTests` (۳ تست) | FIXED | `ff45cf8` |
| MF-05 | `src/xauusd_research/fracdiff.py` | Medium | `d=NaN` → خروجی «identity transform» جعلی (دادهٔ خام به‌عنوان فیچر)؛ سری NaN → خروجی NaN؛ `d` رشته‌ای TypeError خام | اعتبارسنجی: `d` عدد متناهی در `(0,1]`، `thres>0` متناهی، همهٔ مقادیر سری متناهی، `size` صحیح نامنفی | `FracDiffStrictTests` (۵ تست) | FIXED | `ff45cf8` |
| MF-06 | `src/xauusd_research/meta_labeling.py` `get_triple_barriers` | Medium | ایندکس `-1` به انتهای سری wrap می‌شد و لیبل اشتباه تولید می‌کرد؛ `pt_points=NaN` بی‌صدا همه‌چیز را `stop_loss` می‌کرد | ایندکس باید int نامنفی؛ pt/sl/point_size متناهی و نامنفی/مثبت؛ `max_holding_bars>=1`؛ قیمت ورود متناهی | `MetaLabelingStrictTests` (۳ تست) | FIXED | `ff45cf8` |
| MF-07 | `src/xauusd_research/ml_engine/feedback_loop.py` `diagnose_trade` | Medium | `pnl=NaN` → دستهٔ `GENERIC_LOSS` (تشخیص اشتباه → تطبیق پارامتر اشتباه)؛ `costs<0` پذیرفته؛ لجر می‌توانست JSON نامعتبر (`NaN`) بنویسد | همهٔ اقتصادهای معامله متناهی، `costs>=0`؛ لجر با `allow_nan=False` | `MLBoundaryTests` (۲ تست) | FIXED | `ff45cf8` |
| MF-08 | `src/xauusd_research/backtest.py` / `stream.py` | Medium | ورودی خالی → «موفقیت» با ۰ معامله (false PASS برای پایپ‌لاین) | `run_backtest([])` و `run_stream([])`/`finish()` خالی → `ValueError` | `test_empty_backtest_rejected`, `test_empty_stream_rejected` + تبدیل `test_stream.test_empty_stream` به قرارداد fail-closed (حذف نشد) | FIXED | `ff45cf8` |
| MF-09 | `src/xauusd_research/strategies.py` `signals` | Medium | `fast>=slow` بی‌صدا هیچ سیگنالی نمی‌داد؛ `close=NaN` میانگین‌ها را مسموم می‌کرد | `validate_spec` (1<=fast<slow صحیح) + `validate_trend_window` + رد close غیرمتناهی؛ stream هم همان اعتبارسنجی را دارد | `BacktestBoundaryTests` (۳ تست) | FIXED | `ff45cf8` |
| MF-10 | `src/xauusd_research/cli.py` + `pyproject.toml` | Medium | `python -m xauusd_research.cli …` بدون گارد `__main__` با exit 0 بی‌صدا هیچ کاری نمی‌کرد؛ اسکریپت کنسول هم نبود (موفقیت جعلی برای اتوماسیون) | گارد `__main__` + `[project.scripts] xauusd-research` | `test_module_entry_point_runs` (subprocess واقعی) + smoke نصب تمیز | FIXED | `ff45cf8` |
| MF-11 | `src/xauusd_research/ui/server.py` | Medium | `profile` غیررشته‌ای → `AttributeError` مهارنشده و قطع اتصال به‌جای 400؛ `trend_window` با `int()` بی‌صدا truncate/coerce می‌شد؛ نام فایل‌ها بدون escape در HTML | چک نوع صریح در `resolve_profile`/`start_run` (فقط int واقعی)؛ `html.escape` در `render_page` | `UiTypeStrictnessTests` (۴ تست روی HTTP واقعی) | FIXED | `ff08e06` |
| MF-12 | `src/xauusd_research/regime.py` | Low | `is_major_session(20)=True` برخلاف قرارداد `[07:00,20:00)`؛ ساعت خارج بازه بی‌صدا False؛ `calculate_atr(period=0)` → `ZeroDivisionError` | نیمه‌باز `[7,20)`؛ ساعت باید int در `[0,23]`؛ `period>=1` صحیح | `SessionBoundaryTests` (۳ تست) | FIXED | `ff45cf8` |
| MF-13 | `src/xauusd_research/ml_engine/runner.py` (رانر ML-012) | High | رانر آزمایش ML در هیچ شاخه‌ای وجود نداشت؛ پلن PR43 سه نقص را ثبت کرده: کلید کانفیگ اشتباه رانر، مقایسهٔ رشته/عدد، نبود JSON/manifest نهایی | رانر ساخته شد: اسکیمای کلید بسته با نام‌بردن کلید خطادار، رد نوع رشته/bool/NaN در مرز عددی، JSON سخت‌گیر + manifest هش‌دار همیشگی و overwrite-refusal، split زمانی + purge، fail-closed با دادهٔ کم/تک‌کلاسه؛ بازاجرا بایت‌ایده‌نتیکال | `tests/test_ml012_runner.py` (۱۶ تست) | FIXED | `3e61be7` + `ML_COMPLETION_REPORT.md` |
| MF-14 | `pyproject.toml` + `.github/workflows/ci.yml` | Medium | `requires-python >=3.10` و ماتریس CI ‏`3.10/3.12` با قرارداد رسمی `>=3.11,<3.12` در تضاد | هم‌ترازی با سیاست رسمی: `requires-python=>=3.11,<3.12` و ماتریس `['3.11']` | نصب تمیز روی 3.11.2 + CI ‏3.11 (run نهایی در گزارش تحویل) | FIXED | `ad867d4` |
| MF-15 | `.github/workflows/gov-drift.yml` | Low | path filterها `src/**`/`tests/**`/`pyproject.toml` را ندارند؛ drift ادعای تعداد تست با تغییر صرفِ کد trigger نمی‌شد | افزودن مسیرها به هر دو رویداد push/pull_request + به‌روزرسانی ادعاهای ۱۷۴→۲۳۴ تست و پوشش در اسناد drift | منطق drift محلی PASS (۲۳۴ در ادعاها حاضر) | FIXED | `ad867d4`, `809d242`, `5827e88` |
| MF-16 | داده (`data/sample_300k.tsv`, sqlite اصلاح‌شده) | High (بیرونی) | هر دو در main/PR43/Guardian غایب‌اند؛ ادعای real-data برای ML ممکن نیست | مسیر مجازِ provenance‌دار نیازمند تصمیم/دسترسی مالک؛ تا آن زمان فقط plumbing با دادهٔ مصنوعی و برچسب صریح | — | BLOCKED_EXTERNAL_DEPENDENCY | پلن PR43 §7/§8 |
| MF-17 | ML-007/009/010/011 | Medium (مدرک) | هیچ سند/تست هم‌شناسه در هیچ شاخه‌ای نیست؛ فقط یک خط در پلن | ماژول‌های ML موجود + تست‌هایشان در SHA دقیق revalidate شدند؛ نگاشت ID→ماژول **UNVERIFIED** اعلام می‌شود، جعل نمی‌شود | اجرای سوئیت ML در گزارش تست نهایی | NOT_APPLICABLE (ثبت صادقانه) | `BASELINE_AUDIT.md §3` |
| MF-18 | Brain2 / Guardian در این درخت | Info | Brain2 و کد Guardian در این درخت غایب‌اند؛ Phase 5 فقط روی شاخهٔ Guardian؛ هیچ سطح اجرایی در این درخت نیست (grep خالی) | اثبات عدم اختیار اجرا: تست رانر ML-012 (`execution_authority=NONE`)؛ انتقال Guardian = O4 مالک | `test_ml012_runner` (بند authority) | BLOCKED_OWNER_DECISION (O4) | `GUARDIAN_TRANSFER_MAP.md` |
| MF-19 | `src/xauusd_research/validation.py` | Medium | حجم منفی (tickvol/volume) در validator دیده نمی‌شد | کد کشندهٔ `NEGATIVE_VOLUME` (صفر قانونی می‌ماند) | `test_negative_tickvol_is_fatal` | FIXED | `e17f2eb` (audit r1) |
| MF-20 | `src/xauusd_research/costs.py` | Low | کوئرشن `str()` روی profile_id/symbol/source (‏123→"123") | اجبار نوع واقعی رشتهٔ غیرخالی | `test_profile_string_fields_must_be_strings` | FIXED | `e17f2eb` (audit r1) |
| MF-21 | `src/xauusd_research/stream.py` | Low | ‏`feed()` پس از `finish()` و finish دوم بی‌صدا پذیرفته می‌شد | پرچم `_finished`؛ هر دو `ValueError` | `test_stream_feed_after_finish_rejected` | FIXED | `e17f2eb` (audit r1) |
| MF-22 | `src/xauusd_research/schema.py` | Medium | بایت غیر UTF-8 به‌صورت `UnicodeDecodeError` خام منتشر می‌شد (CLI با برچسب اشتباه exit 3) | تبدیل در `_strict_lines` و خواندن نمونه به `SchemaError`؛ CLI exit 2 درست | `test_invalid_utf8_rejected_as_schema_error`, `test_cli_invalid_utf8_exit_2`, فازی ۲۰۰ جهش | FIXED | `5827e88` (audit r2) |

## وضعیت یافته‌های تاریخی (F-01..F-22، بدون تغییر در این مأموریت)

- F-04 (باقی‌ماندهٔ tamper هم‌زمان manifest+canonical): باز؛ نیازمند لنگر خارجی از مسیر O1/O2.
- ERR-0011/ERR-0012 (پین‌های CRLF): باز، منتظر تصمیم مالک O1/O2 (پیش‌نویس DEC-2026-033/034 آماده، وارد نشده).
- بقیهٔ Fها طبق ثبت Mission 3 تعیین‌تکلیف شده‌اند (FIXED/ACCEPTED/BLOCKED_OWNER_DECISION) و در این مأموریت دست نخورده‌اند.

## شمارش نهایی مأموریت

- Critical: ۰ (قبل و بعد)
- High: ۵ ← MF-01, MF-02, MF-03, MF-04, MF-13 — **همه FIXED** (+MF-16 بیرونی، نه نقص کد)
- Medium: ۹ ← MF-05..MF-11, MF-14, MF-19, MF-22 — **همه FIXED** (+MF-17 مدرکی، ثبت صادقانه)
- Low: ۳ ← MF-12, MF-15, MF-20, MF-21 — **همه FIXED**
- بازِ مانده: MF-16 (BLOCKED_EXTERNAL_DEPENDENCY)، MF-18/O4 (BLOCKED_OWNER_DECISION)، موارد تاریخی F-04/O1/O2/O3، و گیت بازرسی مستقل شخص ثالث (A12).
