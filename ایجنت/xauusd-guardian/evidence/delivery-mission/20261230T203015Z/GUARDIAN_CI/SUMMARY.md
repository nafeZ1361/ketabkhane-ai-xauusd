# SUMMARY — guardian-ci روی PR #48 سبز شد (Windows / Python 3.11.8)

- Workflow `.github/workflows/guardian-ci.yml` عیناً از کاندید تأییدشدهٔ `409a5fcf…` کپی شد (blob `58d88a35…`، ‏1525 بایت) و commit ‏`4964dd0…` push شد. Inspector harness/workflows در این گام کپی نشدند (تصمیم جداگانهٔ Stage 4).
- روی head ‏`4964dd0…` هر سه run سبز شدند: guardian-ci ‏`52833690013` ‏(push) و ‏`52833677661` ‏(PR) — هر دو **success**؛ قدم‌های Install/Tests/Compile همگی success (API jobs). ‏CI ریشه ‏`52833690092` هم success.
- محیط guardian-ci: ‏`windows-latest` + ‏Python ‏3.11.8 + ‏`pip install -r requirements.lock` + ‏pytest کامل Guardian (سقف 180s) + compileall. این اولین شاهد Windows برای این درخت روی همین PR است — اما محیط ‏owner ‏(`C:\Python311\python.exe`) نیست و attestation امضاشده محسوب نمی‌شود.
- PR #48: OPEN/MERGEABLE، ‏mergeState ‏BLOCKED فقط به‌خاطر reviewهای ruleset/مجوز merge مالک. Merge انجام نشد.
- D1: همچنان BLOCKED (Trusted Inspector + attestation، review/merge authorization).
