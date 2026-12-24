# 2026-12-09 — T-015 approval schema + read-only validator

- ROLE: Mother Agent + A1 (Repository & Governance) · ACTOR: AutoClaw — **not an independent inspector**
- SCOPE: build and test the approval-record schema and validator. Not performed: commit, push, merge,
  close, rebase, branch switch, dependency install, MT5 call, order path, any edit to an existing
  approval record.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) · 13 tracked modified (unchanged).
- CHANGED (new files only):
  - `ایجنت/xauusd-guardian/approvals/APPROVAL_RECORD.schema.json` — `9b5ece69ac73f94e1740bc3a108a57580ae1fd791113c7724b7796e426df80f7` (3530 B)
  - `ایجنت/xauusd-guardian/scripts/validate_approvals.py` — `d49c126f622f51ab8b1ad7abb7b23733b1ce697bd2163b5e50e5b806b03602e0` (9402 B)
  - `ایجنت/xauusd-guardian/tests/unit/test_validate_approvals.py` — `bf6ee9dc4630ad02d43e68b65e97b7b182c3eaf234f4e9169e339c6c898ed887` (5751 B)
  - `ایجنت/xauusd-guardian/reports/T015_APPROVAL_SCHEMA_20261209.md` (new)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — T-015 → PASS (implementation)
  - `docs/agent-log/2026-12-09-t015-approval-schema.md` + byte-identical copy in `ایجنت/agent-log/`
- TESTS: `python -m pytest tests/unit/test_validate_approvals.py --tb=short -p no:cacheprovider`
  → **12 passed**, 0 failed, 0 skipped, 4.98 s, exit 0 · Python 3.11.8, pytest 9.2.0, stdlib validator.
  Tamper check outside pytest: edited copy of `A-01` → `1 invalid`, `record_sha256 : MISMATCH`, exit 1.
  Read-only proof: all six record hashes identical before and after.
- VERDICT: `PASS` for the implementation. Record compliance is **tier-1 only**;
  authorization evidence is **absent**; independent acceptance is `NOT_RUN`.
- EVIDENCE:
  - `reports/T015_APPROVAL_SCHEMA_20261209.md`
  - validator `d49c126f…02e0` · schema `9b5ece69…80f7`
- REMAINING: B-01 inspection; B-05 approvals lack the 12-field authorization profile; B-02 broker
  evidence; B-03 Pine source; B-04 main red.

## Persian summary

دو قرارداد متفاوت بودند و باید جدا می‌ماندند: قرارداد نوشته‌شده (۱۰ فیلد + زنجیرهٔ هش) و قرارداد
مجوزدهی (۱۲ فیلد امضا/دامنه/انقضا). اسکیما هر دو را مدل می‌کند اما فقط اولی را اعمال می‌کند؛ دومی
به‌عنوان شکاف گزارش می‌شود نه تخلف. نتیجه: هر شش رکورد از نظر ساختاری سالم و زنجیره سالم است، ولی
**هیچ‌کدام** فیلدهای مجوزدهی را ندارد. اعتبارسنج کاملاً فقط‌خواندنی است و هش هیچ رکوردی تغییر نکرد.
