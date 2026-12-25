# DATA_INTEGRITY_REPORT — Master Execution Mission

## اصل حاکم
دادهٔ بدون provenance معتبر، «دادهٔ تأییدشده» محسوب نمی‌شود. در این درخت دادهٔ واقعی بازار وجود ندارد (`data/` فقط `.gitkeep`؛ `sample_300k.tsv` و `xauusd_research_utc_corrected.sqlite3` در main/PR43/Guardian غایب‌اند — با `git ls-tree` در هر سه شاخه تأیید شد). پس این گزارش دو بخش دارد: (الف) یکپارچگی مکانیزم‌های ورود/اعتبارسنجی داده (اثبات‌شده با تست)، (ب) وضعیت provenance (مسدود بیرونی).

## (الف) کنترل‌های یکپارچگی — همه با تست منفی اثبات‌شده

| کنترل | لایه | رفتار هنگام نقض | تست |
|---|---|---|---|
| هدر: ستون‌های الزامی، ستون تکراری، نبود هدر | `schema.normalise_header` | `SchemaError` | `test_schema*` (موجود) |
| تعداد فیلد هر خط (کوتاه/اضافی غیرخالی) | `schema.iter_candles` | `SchemaError` (بدون repair بی‌صدا) | موجود |
| مقدار عددی نامعتبر | `schema._num` | `SchemaError` | موجود |
| **NaN/Inf به‌صورت رشته (“NaN”, “inf”)** | `schema._num` | **`SchemaError` (جدید MF-01)** | `SchemaFiniteTests` |
| **بایت غیر UTF-8 در کل فایل** | `schema._strict_lines` | **`SchemaError` (جدید MF-22، فازی ۲۰۰ جهش)** | `test_invalid_utf8_rejected_as_schema_error` |
| تاریخ نامعتبر تقویمی (‏‏2026.02.30) | `schema.parse_date` | `SchemaError` (پروب ممیزی تأیید کرد) | پروب + موجود |
| زمان ناموجود (DST spring) / مبهم (autumn) | `timezones` + `schema` | `InvalidServerTime`/`AmbiguousServerTime` → `SchemaError` | `test_timezones` |
| قیمت صفر/منفی/**غیرمتناهی** | `validation` | fatal `NON_POSITIVE_PRICE` (جدید MF-02) | `SchemaFiniteTests` |
| OHLC ناسازگار (high<max(o,c) و…) | `validation` | fatal `BAD_OHLC` | `test_validation` |
| timestamp تکراری / عقب‌گرد | `validation` | fatal `DUPLICATE_TIME`/`OUT_OF_ORDER` | `test_validation` |
| **حجم منفی (tickvol/volume)** | `validation` | **fatal `NEGATIVE_VOLUME` (جدید MF-19)**؛ صفر قانونی («گزارش‌نشده») | `AuditRegressionTests` |
| فایل خالی از ردیف | `validation` | fatal `EMPTY`؛ CLI ‏`INVALID_DATA` exit 2 (پروب شد) | `test_validation`, `test_cli` |
| فروپاشی خروجی JSON | `report.dumps_strict` | NaN/Inf → `null` (RFC 8259)؛ PF=∞ در wins-only به‌درستی null می‌شود | `test_json_strict` |
| manifest هش ورودی/خروجی پایپ‌لاین | `report.write_manifest` | SHA-256 هر فایل؛ tamper با تست‌های منفی Mission 2/3 رد می‌شود (باقی‌ماندهٔ هم‌زمان F-04 مستند) | `test_hash_pins` |

نتیجهٔ پایانی پایپ‌لاین: هر fatal → ‏`INVALID_DATA` و exit 2، بدون نوشتن خروجی نتیجه (`cli.run_pipeline`).

## (ب) Provenance و وضعیت دادهٔ واقعی
- منبع دادهٔ واقعی، مجوز و معنای timestampها **تثبیت نشده** (پلن PR43 §7: `BLOCKED`). تایم‌زون سرور `UNVERIFIED` می‌ماند؛ سیاست `eu-dst` یک فرض مهندسیِ برچسب‌خورده است، نه واقعیت اثبات‌شده.
- پروفایل بروکر داخل مخزن (`config/broker_profile*.json`) برچسب `PROVISIONAL_COST_SCENARIO` دارد (منبع: اسکرین‌شات مشخصات MT5 در خود فایل مستند است)؛ `VERIFIED_COSTS` فقط با `verified:true` مستند مالک — در این درخت هیچ پروفایلی verified نیست.
- گیت‌های آماری و پین‌ها دست‌نخورده: `config/gates.yaml` هش `4d268cf5…`، هر ۳ ورودی `PIN_MANIFEST` همچنان `BLOCKED_PENDING_OWNER_DECISION` (O1/O2). دادهٔ مصنوعی فیكسچر فقط برای plumbing قطعی است و در همهٔ خروجی‌های این مأموریت با برچسب synthetic مشخص شده است.

## حکم این بخش
یکپارچگی مکانیزم ورود/اعتبارسنجی: **PASS با شاهد تست**. Provenance دادهٔ واقعی: **BLOCKED_EXTERNAL_DEPENDENCY (MF-16)** — بدون دادهٔ دارای منشأ معتبر، هیچ ادعای real-data (از جمله برای ML) مجاز نیست.
