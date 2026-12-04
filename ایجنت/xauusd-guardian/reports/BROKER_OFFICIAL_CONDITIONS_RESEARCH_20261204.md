# Aron Groups official conditions research — 2026-12-04

Status: owner confirms the DEMO account type is Standard. Public Standard XAUUSD terms are documented; whether those exact terms apply to this DEMO server and the full historical dataset remains unverified. Dataset-level timezone remains unverified.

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
- **Correction (D-059, 2026-12-04):** the raw M1 TSV was exported from MetaTrader5 Python API epochs using `datetime.fromtimestamp(..., timezone.utc)`. MT5 Python bar timestamps are UTC Unix epochs; therefore the TSV is already UTC. The earlier week-open/seam analysis treated UTC calendar boundaries as broker-local wall time and is not valid evidence of broker DST. Preserve the raw TSV unchanged and do not apply a broker offset to its timestamps.
- The broker's displayed wall-clock offset is a separate concern used only to derive broker-local session/day boundaries. Measure the current offset with `tools/mt5/GuardianServerClockProbe.mq5`; historical DST effective dates remain unproven for the exact Demo server.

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

Owner confirmation (2026-12-04): the user's Aron DEMO account is **Standard**. This resolves the account-type identification for this project; it is recorded as owner-provided information, not as an independently queried account field.

Additional broker documentation:
- The broker FAQ says demo and prop accounts use “basic account mode”. This describes account mode and does not, by itself, negate the owner's identification of the account tier as Standard.
- The published Standard XAUUSD special-symbol rule is stated to apply from 2025-08-17. It must not be back-projected to earlier years without dated evidence.

Remaining limitations:
- The public Standard terms make the Standard schedule directly relevant, but do not explicitly confirm that the `AronMarkets-Demo` server applies the same XAUUSD commission schedule as a Standard live account.
- The current published threshold therefore may be used only as a clearly labelled **provisional scenario assumption**, not as verified historical/demo commission evidence.
- The broker's agreement says symbol spreads/commissions may be changed and disclosed on request.
- Commission remains BLOCKED for an evidence-grade reference backtest until Aron confirms the Demo server's applicable schedule and effective dates.

## 3. Required next evidence

Request written confirmation from Aron support for:
1. Historical server-time/DST rule for `AronMarkets-Demo` and whether it followed EU DST for the full exported period (2017-10-02 through 2026-12-04).
2. Confirm that the user's Standard DEMO account on `AronMarkets-Demo` follows the published Standard XAUUSD commission rule: 0 USD per lot per side when total daily two-sided volume is ≤10 lots; if >10 lots, 5 USD per lot per side on the entire daily volume; daily window 23:59–23:59 server time.
3. Confirm effective dates for the DEMO schedule and whether any historical commission tiers differed, especially before 2025-08-17.

Until then:
- Keep raw TSV and its SHA-256 immutable.
- Keep timezone and commission gates BLOCKED.
- Account type is owner-confirmed as Standard; do not treat the published Standard commission schedule as verified for this DEMO server until the broker confirms the DEMO application and effective dates.
- UTC-based processing of the raw MT5 timestamps is permitted; session-dependent backtests must use an explicitly labelled broker-clock rule and retain its historical uncertainty.
- The published commission schedule may be used only in a clearly labelled provisional sensitivity scenario; it is not verified DEMO commission.
