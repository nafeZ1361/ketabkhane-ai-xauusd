# 2026-12-09 — T-012 engine correctness verification (Directive v5.1, Phase 3)

- ROLE: Orchestrator + Developer · ACTOR: AutoClaw (single agent) — **not an independent inspector**
- SCOPE: verification of the existing short-side fix candidate, plus governance records. Not performed:
  commit, push, merge, close, rebase, branch switch, worktree add/remove, `reset`/`clean`/`stash`,
  dependency install, MT5 call, order path, `src/` edit inside the repository tree.
- BASE: branch `fix/w1-timezone-validation` · HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5`
  (unchanged) · worktree `11 M / 0 staged / 82 ?? / 138 ignored` · candidate tested from a disposable
  `git archive` snapshot of `5afffc2`.
- CHANGED (new files only; no existing file rewritten):
  - `ایجنت/xauusd-guardian/reports/T012_ENGINE_VERIFICATION_20261209.md` — `85b79320dfdccee5373fc46a18d384a01db10998854a8ae6006d68026b892560` (6269 B)
  - `ایجنت/xauusd-guardian/reports/patches/T012-short-tp-test.patch` — `64a824e839766aec1ed8bb41ec88027096c0638c52838c03363d8e5ab21d9c0d` (2693 B, +35 lines, 1 hunk)
  - `ایجنت/xauusd-guardian/reports/RECOVERY_AUDIT_CURRENT.md` — `da4b75fa9d8ee1add1198cf1aa3ad23ac7e4e0776d7168dd8945f9a56448ca32` (2586 B)
  - `ایجنت/xauusd-guardian/MISTAKE_REGISTER.md` — `ba46c04b65225913bf852fe76bf191cc21fb2828c54e59c48f7470b26bda9cb2` (3244 B)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — updated (T-005 → TESTED, T-017…T-019 added, corrected note) — `f02529308bf48908a5fba3e6237a4cef2805d78592d89dec0c2d69e545012d46` (8147 B)
  - `docs/agent-log/2026-12-09-t012-verification.md` + byte-identical copy in `ایجنت/agent-log/`
- TESTS (exact, executed this session; interpreter `ایجنت/xauusd-guardian/.venv` → Python 3.11.8, pytest 9.2.0):
  - RED — `pytest tests/unit/test_backtest.py::{test_short_stop_trigger_uses_ask_high_including_spread, test_short_target_does_not_trigger_on_bid_low_alone, test_short_stop_gap_uses_ask_open_and_adverse_slippage, test_opposite_signal_bars_held_uses_actual_exit_bar}` against the `d80e2a2` engine → **4 failed, exit 1** (`assert 0 == 3` on `bars_held`).
  - GREEN — `pytest tests/unit/test_backtest.py tests/unit/test_backtest_stops.py tests/unit/test_backtest_risk_layer.py --tb=no` on `5afffc2` → **58 passed, 0 failed, 0 skipped, 1.93 s, exit 0**.
  - GREEN — `pytest tests/unit --tb=no` on `5afffc2` → **1225 passed, 0 failed, 0 skipped, 67.24 s, exit 0**.
- VERDICT: `PASS` for the verification task itself; the *candidate* is `TESTED`, not `INSPECTED`,
  not `ACCEPTED`, not merged.
- EVIDENCE:
  - `reports/T012_ENGINE_VERIFICATION_20261209.md` — `85b79320dfdccee5373fc46a18d384a01db10998854a8ae6006d68026b892560`
  - `reports/patches/T012-short-tp-test.patch` — `64a824e839766aec1ed8bb41ec88027096c0638c52838c03363d8e5ab21d9c0d`
  - `reports/RECOVERY_AUDIT_CURRENT.md` — `da4b75fa9d8ee1add1198cf1aa3ad23ac7e4e0776d7168dd8945f9a56448ca32`
- REMAINING:
  - T-012a: owner must name the canonical ref — `5afffc2` (PR #33), `d8cda47` (PR #30) or local `c603c9e`.
  - T-011: independent inspection `NOT_RUN`; acceptance impossible without it.
  - T-006/T-007/T-008: broker DST + commission + swap evidence; reference backtest stays blocked.
  - T-009: Pine source absent.
  - `main` still red (12 consecutive drift-check failures).

## Persian summary

نقص واقعی سمت Short با آزمون قرمز/سبز اثبات شد: چهار آزمون متمایزکننده روی موتور بدون وصله شکست
می‌خورند و روی کاندید `5afffc2` هر ۵۸ آزمون بکتست و ۱۲۲۵ آزمون واحد سبز هستند. یک نکتهٔ مهم در
گزارش قبلی اصلاح شد: وصله فقط روی ریموت کهنه نیست؛ شاخهٔ محلی `021aff5` هفت کامیت جلوتر است و خودش
کامیت `c603c9e` را دارد. آزمونی که این جلسه اضافه کردم صادقانه «پوشش» علامت خورده، نه «شاهد»، چون
روی موتور معیوب هم سبز شد. هیچ کامیت/پوش/ادغامی انجام نشد؛ همهچیز در `ایجنت/` تولید و آینه شد.
