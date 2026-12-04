# 2026-12-04 — Broker specification collection, validation and server-time investigation

- ROLE: Developer (automation agent, AutoClaw) · ACTOR: local automation, worktree `C:/GuardianP12/wt` (branch `work/phase12-local`)
- SCOPE: allowed — inspect the repository, collect the DEMO symbol specification read-only through the existing MT5 adapter, record provenance and hashes, investigate the server-time rule, add schema/validation code and tests, update the reports, commit and push. Out of scope — orders, account modification, credential storage, balance/equity/margin/profit reads, running MQL5 scripts, editing A-08/A-09, granting A-04, approving a risk contract, machine shutdown.
- BASE: HEAD `b5770dad3b9cdb2544fca8c503d1231a1f66c6dc` (remote equal at start)
- CHANGED (SHA-256):
  - `ایجنت/xauusd-guardian/src/guardian/adapters/mt5_readonly.py` — bcf894729118cebf990672ad82ba8376e383f1187bec8639a6cd93be8562ee0e
  - `ایجنت/xauusd-guardian/src/guardian/domain/broker_spec.py` — 814dfa015612c6063987e24407e63e25bc5c0e262616a5c72c379f0499d1f88e
  - `ایجنت/xauusd-guardian/src/guardian/domain/market/server_time_rules.py` — aae01d4b36cb9bf03bc2a2e0c339cca1fdadf509cde266cf9ac8ecac147a5253
  - `ایجنت/xauusd-guardian/scripts/collect_broker_spec.py` — 39b4cb6695030a6393e963937aa544372e1ac70c2e91dcee3c04ea162026b3f9
  - `ایجنت/xauusd-guardian/scripts/analyze_server_time.py` — 86f473c1bdb72ff21c309778177f6f08636cd0908702a1d606976153e56c5687
  - `ایجنت/xauusd-guardian/tests/unit/test_broker_spec.py` — 1ab85dc12a552a1a4f913cd8d92ab30a87657af9aa9ad20066bcc425bdccb855
  - `ایجنت/xauusd-guardian/tests/unit/test_server_time_rules.py` — b9792dc9fcf8e2fad22a2cb9453773ac15f9ffde84e28f4c2bd061cd00340f3f
  - `ایجنت/xauusd-guardian/data/metadata/broker_spec_xauusd.json` — ef3f3bb199c1e8f0717381a95a1d2c75286e18bc31ddfb25a5bfdabf3f1f238c
  - `ایجنت/xauusd-guardian/data/metadata/broker_source_manifest.json` — fa98721fb4041afc4d2f04622675296d4b2866a34ac7efede4bca471931e415d
  - `ایجنت/xauusd-guardian/evidence/data/server_time_analysis.json` — eefb394dec9071f85ded836410abab1c8beffd7068d65b1403b0a90bf1451283
  - `ایجنت/xauusd-guardian/reports/BROKER_SPECIFICATION_REPORT.md` — eb5b199ded3e3b42fa3207d289298a7d4e618bc5bf8410e46697e57dadf0bb9e
  - `ایجنت/xauusd-guardian/reports/SESSION_HANDOFF.md` — c4af6e3def45812c920553bc51e9e7621ee149e67ba96b28b887ab8641e02130
  - `ایجنت/xauusd-guardian/reports/FINAL_HANDOFF_REPORT.md` — 12b5267378984d7379fd14bf27591395352cb7b4aa9a4eb16b9e007c66ba6575
- EVIDENCE (raw MT5 snapshots, appended not overwritten):
  - `evidence/broker_spec_20261204T085515Z.json` — 4f0c20d082d08c9c1f66d345ffa1967ab0724c0fc0fbb057c33a1929762f6be7
  - `evidence/broker_spec_20261204T091444Z.json` — d7da897bd18c935bbed8760225fa8f593f0789977e9e496fb58c99238c7579ca
  - `evidence/broker_spec_20261204T091833Z.json` — 179d5092dc55f8d650c3d4edd68f01046d5055c57e8ab1d64de024cb61811581 (referenced by the manifest)
- COLLECTED (read-only, `AronMarkets-Demo`, Aron Markets Ltd, DEMO, USD, terminal build 6230):
  contract_size 100 oz; digits 2; point 0.01; tick_size 0.01; tick_value 1.0; volume 0.01/10.0/0.01;
  volume_limit 50; stops_level 10; freeze_level 0; swap_mode 0; swap_long -72.523; swap_short 22.83;
  swap_rollover3days 7; execution_mode 2; filling_mode 1; calc_mode 4; margin_initial 0.0.
- SERVER TIME: seam analysis over 2,576 trading days — 169 of 174 days inside the US/EU DST
  disagreement windows open one hour early, 0 of 2,402 other days do; the "US-anchored session + EU
  server clock" model reaches **99.806 % agreement**. Live probe at 08:56Z and 09:11Z: **UTC+2**.
  Verdict **PLAUSIBLE_UNVERIFIED**; timezone-dependent reference backtests remain prohibited.
- UNKNOWN: commission tiers (not exposed by `symbol_info()`; none supplied), trading sessions
  (MQL5-only), historical server-time rule (needs broker documentation or a UTC-anchored event),
  leverage/margin mode (account-level, out of scope).
- TESTS (`C:/Python311/python.exe` 3.11.8, pytest 9.2.0; `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`):
  - `tests/unit/test_broker_spec.py` → 30 passed
  - `tests/unit/test_server_time_rules.py` → 16 passed
  - full Guardian suite → **1108 passed / 0 failed**, exit 0 (baseline 1062)
  - `python -m compileall -q src scripts tests` → exit 0
- CROSS-CHECK: fresh API re-read compared with the recorded spec over 28 fields — 27 identical, 1
  differs (`spread_current` 16 → 14 points). The spread is therefore recorded as `UNVERIFIED`
  (sampled, volatile) rather than as a verified constant; no constant field drifted.
- VERDICT: **PASS** for this collection and validation scope. Timezone: **PLAUSIBLE_UNVERIFIED** (not
  established). Commission/sessions: **UNKNOWN**. Independent Inspector and CI on this SHA: **NOT_RUN**
  (no GitHub authentication in this environment).
- ERRORS AND FIXES:
  - PowerShell cannot take a heredoc (`<<`) or an inline `python -c` containing nested quotes; two patch
    attempts failed and one of them still ran the collector, which is why three evidence snapshots exist
    (kept, never overwritten).
  - The first API cross-check reported four `MISSING_IN_SPEC` fields: my comparison mapped MT5 attribute
    names instead of spec field names. Re-run with `FIELD_MAP` → the only real difference was the spread.
  - A seam-detection tie (two equally frequent first-bar hours) made the modal baseline unstable; ties
    now resolve to the later hour, because the anomaly under study is an *earlier* open.
- REMAINING: record commission tiers verbatim; obtain or explicitly waive the session table; resolve the
  server-time rule from broker documentation or a UTC-anchored event; then (and only then) allow a
  timezone-dependent reference backtest. Phase 12 execution stays BLOCKED with six gate blockers.
