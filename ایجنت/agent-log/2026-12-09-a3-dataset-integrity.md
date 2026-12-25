# 2026-12-09 — A3 dataset integrity verification

- ROLE: Mother Agent + A3 (Data & Broker) · ACTOR: AutoClaw — **not an independent inspector**
- SCOPE: read-only integrity audit of the research database plus executable invariant tests and
  temporary-copy mutation proof. Not performed: any write to the original DB or raw TSV, commit,
  push, merge, branch switch, dependency install, MT5 call, order path.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) · 13 tracked modified (unchanged).
- CHANGED:
  - `ایجنت/xauusd-guardian/reports/A3_DATASET_INTEGRITY_20261209.md` — `8d84084e6264428647ad17282ba3cce0dac4e0c3efc4db1166dbf8ecd192aa4c` (9725 B)
  - `ایجنت/xauusd-guardian/reports/patches/T025-dataset-integrity-tests.patch` — `0e8b65c6b9ca98dafbb9ec091e756bba494ebd1886c1ac0d03ddd9ed77942bc2` (7291 B, new file, 186 lines)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — `e2a55ce56eb265077e040ef5533f19591a092756640bdf0f853d9977d7b63e8b` (T-025 added, denominator 25)
  - `docs/agent-log/2026-12-09-a3-dataset-integrity.md` + byte-identical copy in `ایجنت/agent-log/`
- TESTS (Python 3.11.8, pytest 9.2.0, SQLite 3.43.1):
  - `pytest tests/unit/test_dataset_integrity.py` → **9 passed**, 0 failed, 0 skipped, 34.48 s, exit 0
  - `pytest tests/unit` (dataset tests enabled) → **1241 passed**, 0 failed, 0 skipped, 104.45 s, exit 0
  - MUTATION 1 (one M1 bar moved to a Sunday) → weekend test `assert 1 == 0`, exit 1; row-count and
    duplicate tests still passed on the same copy
  - MUTATION 2 (one bar's `low` set above `high`) → OHLC test `assert 1 == 0`, exit 1; weekend test
    passed again after the revert
- VERDICT: `PASS` for the dataset-integrity deliverable. Structural integrity VERIFIED; provenance
  PARTIALLY verified (counts, endpoints, 6/6 sampled rows); transformation traceability PARTIAL;
  independent inspection `NOT_RUN`.
- EVIDENCE:
  - DB `2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26` — identical before and after
  - raw `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af`
  - `reports/A3_DATASET_INTEGRITY_20261209.md` — `8d84084e…aa4c`
- REMAINING: B-02 broker evidence (timezone/DST/session/commission/swap) — untouched by this pass;
  B-01 inspection; B-03 Pine; B-04 main CI. Provenance is sampled, not row-by-row;
  `content_sha256` derivation still unverified; date-separator normalisation has no written record.

## Persian summary

دیتابیس فقط‌خواندنی بازرسی شد: ۳٬۲۳۴٬۰۴۰ ردیف M1 دقیقاً مطابق، صفر تکرار تحت کلید اصلی خود
اسکیما، صفر کندل آخر هفته، صفر نقض OHLC، و همهٔ مُهرهای زمانی یکسان با `+00:00`. شش ردیف نمونه
(اول، آخر و چهار میانی) بیت‌به‌بیت با منبع خام منطبق‌اند. دو جهش روی یک کپی موقت اعمال شد و هر دو
دقیقاً همان آزمون مربوط را شکستند، در حالی که آزمون‌های دیگر سبز ماندند؛ هش دیتابیس اصلی قبل و بعد
یکسان است. آنچه اثبات **نشد** و ادعا هم نمی‌شود: منطقهٔ زمانی بروکر، DST، تقویم سشن، کمیسیون و
سواپ — بلوکر B-02 باز است.
