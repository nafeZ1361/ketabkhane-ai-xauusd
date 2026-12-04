# Aron Groups official conditions research — 2026-12-04

Status: documentary evidence found; dataset-level timezone and DEMO commission remain unverified.

## 1. Server clock / seasonal offset

Official broker page:
- URL: https://arongroups.co/trading-accounts/
- Section: “Commission in Aron Groups trading accounts”, FAQ note near the end of the page.
- Accessed: 2026-12-04.
- Broker wording: the time difference between the server and the country changes twice yearly because of European daylight saving time; from the end of March to the end of October the difference is 0:30 hours, and for the rest of the year it is 1:30 hours.

For an Iran-local reference clock (UTC+03:30), this implies:
- European summer period: server UTC+03:00.
- Rest of year: server UTC+02:00.

Owner-provided corroborating observation (2026-12-04):
- Broker clock 13:28; Iran clock 14:58.
- Difference 01:30, consistent with UTC+02:00 in the winter regime.

Limitations:
- This public page documents the broker's stated present/general seasonal offset relative to “the Country”; it does not explicitly identify the exact MT5 server `AronMarkets-Demo`, give a dated historical rule effective back to 2017, or prove that every historical bar in the exported TSV follows this rule.
- The independent M1 dataset's week-open analysis contains 95 days at 00:00 outside the previously tested DST disagreement windows; the prior session-anchored model achieved only 79.5% and was rejected.
- Therefore retain dataset timezone state as UNVERIFIED / CONFLICTED for historical conversion. Do not convert the raw timestamps to UTC or run session-dependent evidence-grade backtests until the discrepancy is explained against the actual bars and/or broker confirms the historical Demo-server policy in writing.

## 2. Commission

Official broker pages:
- https://arongroups.co/trading-accounts/
- https://arongroups.co/standard-account/
- Accessed: 2026-12-04.

The current public Standard-account conditions state for XAUUSD:
- Total daily traded volume is two-sided (opening plus closing volume).
- At or below 10 lots: $0 commission per lot per side.
- Above 10 lots: $5 per lot per side; the broker says the commission applies to the entire day's XAUUSD volume once the threshold is exceeded, not only the excess.
- Daily calculation window: 23:59 to 23:59 the next day, broker server time.
- The public page says this special-symbol condition applies to the Standard account. Other account types have different conditions.

Limitations:
- Repository metadata identifies the server as AronMarkets-Demo but does not identify the Demo account's underlying account tier/type.
- Public Standard-account terms do not prove that the user's Demo account mirrors Standard terms, nor that the same rule applied throughout the dataset's 2017–2026 history.
- The broker's agreement says symbol spreads/commissions may be changed and disclosed on request.
- Thus commission remains UNKNOWN for this dataset until Aron confirms the exact Demo account type, XAUUSD commission schedule, effective dates, and whether the 10-lot daily waiver applies to the Demo server.

## 3. Required next evidence

Request written confirmation from Aron support for:
1. Historical server-time/DST rule for `AronMarkets-Demo` and whether it followed EU DST for the full exported period (2017-10-02 through 2026-12-04).
2. The Demo account's account type/tier and XAUUSD commission in USD per lot per side, including any daily free-volume threshold, calculation window, and effective dates.
3. Whether commission terms for the Demo account match the published Standard-account terms.

Until then:
- Keep raw TSV and its SHA-256 immutable.
- Keep timezone and commission gates BLOCKED.
- Do not infer the Demo account type or apply the Standard commission schedule to it.
- Do not build processed bars or run the reference backtest merely from these public terms.
