# OWNER DECISION DRAFTS — O1 (ERR-0011) & O2 (ERR-0012) · Mission 3

> **DRAFT — NOT ENTERED.** هیچ DECای در `docs/DECISION_LOG.md` ثبت نشده و هیچ پینی در
> این تحویل تغییر نکرده است (قانون ۹ `AGENTS.md`: پین بی‌تصمیم ثبت‌شده بازنویسی نمی‌شود).
> این دو پیش‌نویس پس از تأیید مالک، عیناً (یا با ویرایش مالک) وارد `DECISION_LOG.md`
> می‌شوند و دستورهای هرکدام در همان PR اجرا می‌گردد. تا آن لحظه هر سه ورودی
> `validation/PIN_MANIFEST.json` در وضعیت `BLOCKED_PENDING_OWNER_DECISION` می‌مانند.

| مورد | مقدار |
|---|---|
| مبنای بررسی | PR #44 head ‏`49a4624225431fd1139ccf09673a3344728fcf4a`؛ درخت یکپارچهٔ PR #45 |
| SHA فنی تست‌شده (Mission 3) | `8ca7ce49125cdbedf9a8ac1f6bb4224a63141034` |
| تاریخ آماده‌سازی | 2026-12-25 |
| شواهد فرنزیک | `FINAL_RELEASE_AUDIT.md` بخش ۲؛ `HASH_PROVENANCE.json`؛ تست‌های `tests/test_git_blob_hashes.py` |

---

## پیش‌نویس DEC-2026-033 — O1: منبع canonical گیت‌ها و بازپین (ERR-0011/0013)

**متن پیشنهادی برای الحاق به انتهای `docs/DECISION_LOG.md` (پس از تأیید مالک):**

```markdown
## DEC-2026-033 — تأیید config/gates.yaml به‌عنوان منبع یگانهٔ گیت‌ها و بازپین (ERR-0011/0013)
- مبنا: فایل `validation/gates.yaml` از کامیت 1dad958 یک stub یک‌خطی DEPRECATED است و به
  `config/gates.yaml` ارجاع می‌دهد؛ زنجیرهٔ 11745bd ← d9d7914 ← 217facf ← 1dad958 نشان می‌دهد
  یکدست‌سازی منبع در 1dad958 انجام شد (بدهی ثبت‌شده در DEC-2026-032 پرداخت شد) و فقط بدنهٔ
  `scripts/hash_gates.py` جا ماند که در b52126a اصلاح شد.
- تصمیم: `config/gates.yaml` تنها منبع معتبر گیت‌هاست. فایل stub باقی می‌ماند ولی پین نمی‌شود.
  محتوای گیت‌ها بدون تغییر: DSR ‏ACTIVE (آستانه ۱۰، حداقل 0.95)، ‏PBO ‏INACTIVE_M_LESS_THAN_2
  (آستانه ۲، حداکثر 0.20)، ‏OOS ‏DEFERRED_NO_VALID_OOS.
- بازپین: `validation/gates.sha256` با مجوز این DEC به SHA-256 بایت خام (LF) فایل canonical
  یعنی `4d268cf57f24f3cf615407ca226a5637c563fe98d978889a2a58849f06e28761` بازنویسی می‌شود.
  پین قبلی `26413711…` (هش CRLF نسخهٔ d9d7914) در تاریخچهٔ گیت حفظ است و حذف نمی‌شود.
- ورودی `GATES-PIN-VALIDATION` در PIN_MANIFEST بازنشسته می‌شود (حذف از مانیفست؛ فایل stub دست‌نخورده).
- هیچ آستانه، پیش‌ثبت یا سابقهٔ پژوهشی تغییر نمی‌کند. پذیرش آماری همچنان BLOCKED است.
```

**دستورهای اجرا (فقط پس از الحاق تیتر DEC):**

```bash
# 1) الحاق متن بالا به docs/DECISION_LOG.md (تیتر باید دقیقاً به‌صورت ## DEC-2026-033 باشد؛
#    scripts/hash_gates.py از 684cd44 تیترمحور است و ذکر صرف را نمی‌پذیرد)
python scripts/hash_gates.py --write --decision DEC-2026-033
#    انتظار: pin written to validation/gates.sha256 under DEC-2026-033
#    و مقدار فایل = 4d268cf57f24f3cf615407ca226a5637c563fe98d978889a2a58849f06e28761

# 2) ویرایش validation/PIN_MANIFEST.json:
#    - ورودی GATES-CANONICAL-CONFIG: ‏status=VERIFIED، ‏pin_file="validation/gates.sha256"،
#      حذف observed_canonical_sha256 / owner_decision_needed، ‏errors=[]
#    - ورودی GATES-PIN-VALIDATION: حذف کامل (بازنشستگی به‌موجب DEC-2026-033)
#    - expected_files بدون تغییر

# 3) اصلاح خط خلاصهٔ سخت‌کدشده در scripts/check_hash_pins.py (main):
#    متن فعلی «...; 0 VERIFIED» باید تعداد واقعی ورودی‌های VERIFIED را از مانیفست بشمارد.
```

**تست‌هایی که در همان PR باید به‌روز شوند (وگرنه عمداً قرمز می‌شوند):**

- `tests/test_hash_pins.py`: ‏`test_real_repository_matches_registered_known_state`
  (تعداد notes: پس از O1 به‌تنهایی ۲، پس از O1+O2 صفر) و
  `test_unchanged_known_state_passes_with_mismatch_reported` (‏`matches=NO`: ‏۲ ← ۱ پس از O1، ← ۰ پس از O2).
- `tests/test_git_blob_hashes.py`: ‏`test_gates_pin_is_crlf_rendering_of_d9d7914_blob`
  با `pin == sha256(HEAD:config/gates.yaml blob)` جایگزین شود؛
  `test_canonical_gates_blob_matches_registered_observed_digest` به برابری پین با بلاب VERIFIED تبدیل شود.
- رکورد جانشین دفتر خطا: افزودن `ERR-0019` با وضعیت FIXED ‏(component=`scripts/hash_gates.py`،
  regression_test=`tests/test_hash_pins.py`، ‏fix_ref=`DEC-2026-033`) از مسیر
  `scripts/check_error_ledger.py --append`. رکوردهای ERR-0011/0013 عیناً می‌مانند (یافتهٔ F-21).

**گزینهٔ جایگزین (اگر مالک نپذیرد):** بازنشستگی کلی فایل پین بدون بازپین — در این صورت ورودی
pinned حذف و `.gitattributes` حفظ می‌شود؛ توصیهٔ این ممیزی **بازپین** است.

---

## پیش‌نویس DEC-2026-034 — O2: روش هش سایدکار پیش‌ثبت شکاف داده (ERR-0012)

**متن پیشنهادی برای الحاق به انتهای `docs/DECISION_LOG.md` (پس از تأیید مالک):**

```markdown
## DEC-2026-034 — تأیید بایت LF متعهدشده به‌عنوان مرجع هش پیش‌ثبت شکاف داده و بازپین سایدکار (ERR-0012)
- مبنا: محتوای `validation/prereg/gap_sensitivity.md` از کامیت 6760549 تا HEAD بایت‌به‌بایت
  ثابت است (بلاب d89742c…). سایدکار فعلی `0bfb71eb…` برابر SHA-256 رندر CRLF همان بایت‌هاست؛
  یعنی سایدکار روی checkout ویندوزی محاسبه شده و هیچ دست‌کاری محتوایی رخ نداده است.
  ادعای LOCKED در DEC-2026-027 دربارهٔ محتوای فایل درست است.
- تصمیم: روش مرجع، SHA-256 روی بایت خام LF متعهدشده در گیت است. محتوای پیش‌ثبت (متن و قاعدهٔ
  حکم) بدون هیچ تغییری حفظ می‌شود؛ فقط سایدکار به مقدار LF بازپین می‌شود:
  `68b25651bf5786dd904c069f94e397ff60eb506049147d7dc5b45a5e543543bd`.
  سایدکار قبلی CRLF در تاریخچهٔ گیت حفظ است.
- ورودی PREREG-GAP-SENSITIVITY در PIN_MANIFEST به VERIFIED ارتقا می‌یابد. قاعدهٔ حکم،
  ممنوعیت‌ها و وضعیت TBD دیتاست اصلاح‌شده هیچ‌کدام تغییر نمی‌کنند.
```

**دستورهای اجرا (فقط پس از الحاق تیتر DEC):**

```bash
# 1) الحاق متن بالا به docs/DECISION_LOG.md (تیتر ## DEC-2026-034)
# 2) بازنویسی فقط محتوای سایدکار (نه فایل .md):
printf '68b25651bf5786dd904c069f94e397ff60eb506049147d7dc5b45a5e543543bd\n' \
  > validation/prereg/gap_sensitivity.sha256
# 3) ویرایش validation/PIN_MANIFEST.json:
#    ورودی PREREG-GAP-SENSITIVITY: ‏status=VERIFIED، حذف observed_pin / owner_decision_needed، ‏errors=[]
```

**تست‌هایی که در همان PR باید به‌روز شوند:**

- `tests/test_git_blob_hashes.py`: ‏`test_prereg_sidecar_is_crlf_rendering_of_blob_known_blocked_state`
  به برابری LF تبدیل شود: ‏`pin_token(...) == sha256(blob)` و برابر `observed_canonical_sha256` ثبت‌شده.
  همین تست (که در Mission 3 افزوده شد) از حالا روش بازتولید از Git blob را قفل می‌کند.
- `tests/test_hash_pins.py`: شمارش‌های notes/`matches=NO` طبق توالی O1/O2 (جدول پایین).
- رکورد جانشین دفتر خطا: `ERR-0020` با وضعیت FIXED ‏(fix_ref=`DEC-2026-034`).

## توالی اجرا و شمارش‌های مورد انتظار تست‌ها

| گام | ورودی‌های BLOCKED باقی‌مانده | notes در check | `matches=NO` |
|---|---:|---:|---:|
| وضعیت فعلی (Mission 3) | 3 | 3 | 2 |
| پس از O1 تنها | PREREG-GAP-SENSITIVITY | 1 | 1 |
| پس از O2 تنها | GATES-CANONICAL-CONFIG + GATES-PIN-VALIDATION | 2 | 1 |
| پس از O1+O2 | — (هر دو پین VERIFIED) | 0 | 0 |

## خارج از دامنهٔ این دو پیش‌نویس

تغییر هر آستانه یا متن گیت‌ها؛ تغییر متن/قاعدهٔ پیش‌ثبت شکاف؛ تغییر DEC-2026-031/032 یا
DEC-2026-027؛ اجرای گرید جدید؛ تغییر وضعیت آماری (`STATISTICAL_ACCEPTANCE` همچنان BLOCKED)؛
بازنویسی تاریخچه. هرکدام DEC مستقل خودش را می‌خواهد.
