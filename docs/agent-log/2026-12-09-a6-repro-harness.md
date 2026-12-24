# 2026-12-09 — A6 reproducible backtest harness

**NON-AUTHORITATIVE — BROKER VALIDATION PENDING (B-02 OPEN)**

- ROLE: Mother Agent + A6 (Quantitative Validation) · ACTOR: AutoClaw — **not an independent inspector**
- SCOPE: deterministic harness, manifest contract, tests, mutation evidence. Not performed: commit,
  push, merge, branch switch, dependency install, MT5 call, order path, any write to the dataset.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) · 13 tracked modified (unchanged).
- CHANGED:
  - `ایجنت/xauusd-guardian/reports/A6_REPRO_HARNESS_20261209.md` — `b522369bdf18ee4448135a38e87dc7747055c36fb00c50dddc414788d5fc8e1b` (9058 B)
  - `ایجنت/xauusd-guardian/reports/patches/T026-reproduction-module.patch` — `89de81a54933004e5ba3587a2b563b43e22a312dbc66bd989b53804ce7644695` (8182 B, 217 lines)
  - `ایجنت/xauusd-guardian/reports/patches/T026-repro-harness-tests.patch` — `9e701ffa6651a66bf1e58d2ad521daae9f3f404a0b11187d05fcd2b115362154` (9969 B, 244 lines)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — T-026 added, denominator 26
  - `docs/agent-log/2026-12-09-a6-repro-harness.md` + byte-identical copy in `ایجنت/agent-log/`
- TESTS (Python 3.11.8, pytest 9.2.0):
  - `pytest tests/unit/test_repro_harness.py` → **20 passed**, 0 failed, 0 skipped, 0.80 s, exit 0
  - `pytest tests/unit` (dataset tests enabled) → **1261 passed**, 0 failed, 0 skipped, 98.48 s, exit 0
  - M1 tamper check removed → `Failed: DID NOT RAISE ReproManifestError`, exit 1
  - M2 engine commission charged twice → artefact `f396ebce…fb6d` → `b6384790…a1a5`, `net_pnl` 0.79 → 0.70
  - M3 `sort_keys=True` dropped → order-independence test fails, exit 1
  - every mutated file restored and verified byte-identical
- VERDICT: `PASS` for the harness implementation and tests. Not broker evidence, not acceptance.
- EVIDENCE:
  - `reports/A6_REPRO_HARNESS_20261209.md` — `b522369bdf18ee4448135a38e87dc7747055c36fb00c50dddc414788d5fc8e1b`
  - repeated runs ×3 → `f396ebceb6b3401a3e8aa7f79d53504735b3b86997e2536bba3121c975f9fb6d`
  - real-dataset manifest `input_sha256` → `6a103dcdad2518d5d548f4f70922673b56f89cd718e994e0017acd3ef3dd2777`
  - DB `2cb882e6…f2f6` and raw `7556a810…34af` unchanged
- REMAINING: B-01 inspection `NOT_RUN`; B-02 broker evidence OPEN; B-03 Pine source absent;
  B-04 main CI red. Harness was exercised on a 170-bar fixture only — a full 3.2 M-row run was
  deliberately not executed while B-02 is open.

## Persian summary

هارنس بازتولیدپذیری ساخته شد و موتور موازی نساخت: همان `run_backtest` را صدا می‌زند و خروجی‌اش را
با serialization متعارف پروژه (همان قرارداد ledger) هش می‌کند. سه اجرای پیاپی هش یکسان دادند.
سه جهش انجام شد و هر سه گرفتار شدند: حذف بررسی هش manifest، خاموش‌کردن sort_keys، و تغییر یک خط
موتور که هش خروجی را عوض کرد. برچسب «NON-AUTHORITATIVE» و `broker_validation = UNVERIFIED` در
قرارداد ساختاری قفل شده‌اند، نه در متن. دیتابیس و منبع خام دست‌نخورده ماندند.
