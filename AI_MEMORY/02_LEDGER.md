# AI_MEMORY/02_LEDGER — دفتر کار

وضعیت‌ها: DONE / IN_PROGRESS / BLOCKED / NOT_STARTED. هر مورد DONE باید شاهد داشته باشد.

| # | کار | وضعیت | شاهد |
|---|---|---|---|
| 1 | MVP-1: schema/validation/strategies/backtest/report | DONE | src/xauusd_research, tests |
| 2 | بارگذار TSV + timezone (eu-dst) | DONE | tests/test_tsv.py, tests/test_timezones.py |
| 3 | موتور جریانی + هم‌ارزی | DONE | docs/evidence/full_dataset_run.md |
| 4 | مدل هزینهٔ بروکر (اسپرد/اسلیپیج/سواپ) | DONE | docs/evidence/cost_modeling.md |
| 5 | حساسیت اسپرد و رد MA 5/20 | DONE | docs/evidence/spread_sensitivity.md |
| 6 | سه تلاش استراتژی و انتخاب نامزد | DONE | docs/evidence/strategy_attempts.md |
| 7 | OOS 2008–2015 | BLOCKED (داده D1 بود) | out_of_sample_validation_2008_2015.md |
| 8 | Sanity 2024–2026 | DONE (درون‌نمونه‌ای) | sanity_check_2024_2026.md |
| 9 | UI A2.1 | DONE | a2_1_ui_skeleton.md |
| 10 | UI A2.2 | DONE (ولی طبق v2.0 باید پس از A2.5 باشد) | a2_2_run_form.md |
| 11 | A2.5 اعتبارسنجی آماری | IN_PROGRESS | gates.yaml + splits.py + AT-STAT-06 (لایهٔ اول) |
| 12 | ADL.md | DONE | docs/ADL.md |
| 13 | سند مادر ۲.۰ + AI_MEMORY | DONE | PROJECT_CHARTER_V3.md, AI_MEMORY |
| 14 | ارتقای نهادی: Meta-Labeling + FracDiff + Regime | DONE | docs/evidence/institutional_enhancements.md |
| 15 | اندیکاتورهای TradingView + حلقه بازخورد یادگیری ماشین (DEC-2026-029) | DONE | docs/evidence/tv_indicators_ml_feedback.md |
| 16 | fail-closed schema، finite numbers و strict JSON | DONE | tests/test_integrity_regressions.py |
| 17 | causal Supertrend/FracDiff و conservative barriers | DONE | tests/test_leakage_and_research_regressions.py |
| 18 | verified/locked experiment ledger | DONE (Linux tested; Windows NOT_RUN) | tests/test_ledger_integrity.py |
| 19 | UI security hardening | DONE | tests/test_ui_security.py |
| 20 | recursive coverage + skip-free quality/CI evidence + read-only integrity CI gate | DONE (known pins BLOCKED) | scripts/quality.py, tests/test_quality_tool.py, .github/workflows/ci.yml, scripts/check_integrity.py |
| 21 | real dataset provenance and authoritative timezone | BLOCKED | final-delivery-20261227/05_DATA_AND_TIMEZONE_AUDIT.md |
| 22 | Guardian and Phase 6 implementation/acceptance | BLOCKED | PHASE6_PLAN.md; final-delivery-20261227/03_GUARDIAN_SAFETY_AUDIT.md |
| 23 | independent OOS/statistical acceptance | BLOCKED | final-delivery-20261227/04_MACHINE_LEARNING_COMPLETION.md |
| 24 | final-SHA CI and clean-room verification | BLOCKED | final-delivery-20261227/07_FULL_TEST_MATRIX.md; 11_CLEAN_ROOM_DELIVERY.md |

## بعدی
1) تصمیم مالک برای re-pin canonical gates و preregistration بدون بازنویسی تاریخچه.
2) تعیین تکلیف snapshot Guardian/Phase 5 و سپس اجرای Phase 6 فقط پس از acceptance.
3) تأمین دادهٔ واقعی معتبر و اجرای OOS/CI روی SHA نهایی؛ هیچ مجوز معامله‌ای صادر نشده است.
