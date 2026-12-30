# COMMANDS_AND_RESULTS — 2026-12-30T20:03:07Z

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | manifest re-verification (3 previous runs) | 0 | 45+50+6 entries, 0 errors |
| 2 | live `gh api` branches | 0 | `409a5fcf…`, `ee3e1314…` unchanged |
| 3 | `gh api pulls/40/files?per_page=100` | 0 | 6 files; kill_switch +220/-27 vs base |
| 4 | candidate contents reads: broker_spec_xauusd.json, broker_source_manifest.json, guardian-ci.yml | 0 | dated 2026-12-04 artifacts; CI commands extracted |
| 5 | candidate exact-HEAD tests/CI | NOT_RUN | Windows/Python 3.11.8 runner absent; source absent on active branch |
