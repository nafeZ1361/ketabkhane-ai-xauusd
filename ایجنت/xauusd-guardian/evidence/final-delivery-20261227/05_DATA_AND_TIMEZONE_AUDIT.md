# 05 — Data and Timezone Audit

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- Verdict: `BLOCKED`
- `TIMEZONE_STATE = UNVERIFIED`
- `REFERENCE_BACKTEST = BLOCKED`

## Available evidence

The repository contains only the committed synthetic 500-row fixture at `tests/fixtures/synthetic_500.csv` (SHA-256 `962b2726b23be1119d8bba1edaf6a8deecbf42471c4f2f87fc521a5de3090736`). `data/` contains no market dataset in this checkout. No Aron Markets original file, corrected SQLite database, broker export specification, or independent timezone approval was available to inspect.

The existing `eu-dst` conversion tests pass for synthetic spring-gap/autumn-ambiguity cases. That verifies code behavior only; it does not prove the broker's actual export timezone, DST settings, M1/M5 aggregation, tick consistency, or historical provenance.

## Required external evidence

Authoritative source/license and original timestamps; broker timezone and DST configuration; original and corrected dataset hashes; missing/duplicate interval and OHLC reports; M1/M5 aggregation and tick/bar consistency where available. Missing observations must not be invented. Until those inputs exist, no real-data reference backtest or scientific validation is claimed.
