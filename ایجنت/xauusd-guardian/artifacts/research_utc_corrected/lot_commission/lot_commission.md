# Reference backtest — fixed 0.01 lot map and commission sensitivity

- Source database: `data\research\xauusd_research_utc_corrected.sqlite3`
- Bars: 647746 M5 bars, 2017-10-02T00:00:00+00:00 → 2026-12-04T12:35:00+00:00
- Fixed size: 0.01 lot, contract size 100 oz
- Reference run commission: 0 (price units)

## Commission sensitivity

| commission (price units) | USD at 0.01 lot | trades | net (price units) | net USD | expectancy USD | max DD USD |
|---|---|---|---|---|---|---|
| 0 | 0.00 | 12716 | 1697.19 | 1697.1900 | 0.1334688581314878892733564014 | 2318.2300 |
| 0.005 | 0.00500 | 12716 | 1633.610 | 1633.61000 | 0.1284688581314878892733564014 | 2367.36500 |
| 0.01 | 0.0100 | 12716 | 1570.03 | 1570.0300 | 0.1234688581314878892733564014 | 2416.5000 |
| 0.02 | 0.0200 | 12716 | 1442.87 | 1442.8700 | 0.1134688581314878892733564014 | 2514.7700 |
| 0.05 | 0.0500 | 12716 | 1061.39 | 1061.3900 | 0.08346885813148788927335640138 | 2809.5800 |

## Lot map (first and last trades)

| # | side | entry (UTC) | exit (UTC) | price units | USD | cumulative USD | exit reason |
|---|---|---|---|---|---|---|---|
| 1 | LONG | 2017-10-04T06:00:00+00:00 | 2017-10-05T21:00:00+00:00 | -6.30 | -6.3000 | -6.3000 | OPPOSITE_SIGNAL |
| 2 | SHORT | 2017-10-05T21:00:00+00:00 | 2017-10-06T20:35:00+00:00 | -4.34 | -4.3400 | -10.6400 | OPPOSITE_SIGNAL |
| 3 | LONG | 2017-10-06T20:35:00+00:00 | 2017-10-09T09:05:00+00:00 | 6.58 | 6.5800 | -4.0600 | OPPOSITE_SIGNAL |
| 4 | SHORT | 2017-10-09T09:05:00+00:00 | 2017-10-09T11:10:00+00:00 | -2.37 | -2.3700 | -6.4300 | OPPOSITE_SIGNAL |
| 5 | LONG | 2017-10-09T11:10:00+00:00 | 2017-10-09T14:40:00+00:00 | -1.85 | -1.8500 | -8.2800 | OPPOSITE_SIGNAL |
| 12712 | SHORT | 2026-12-03T10:30:00+00:00 | 2026-12-03T11:45:00+00:00 | -18.62 | -18.6200 | 1554.4400 | OPPOSITE_SIGNAL |
| 12713 | LONG | 2026-12-03T11:45:00+00:00 | 2026-12-03T19:15:00+00:00 | 69.25 | 69.2500 | 1623.6900 | OPPOSITE_SIGNAL |
| 12714 | SHORT | 2026-12-03T19:15:00+00:00 | 2026-12-03T20:50:00+00:00 | -10.19 | -10.1900 | 1613.5000 | OPPOSITE_SIGNAL |
| 12715 | LONG | 2026-12-03T20:50:00+00:00 | 2026-12-03T22:55:00+00:00 | -14.96 | -14.9600 | 1598.5400 | OPPOSITE_SIGNAL |
| 12716 | SHORT | 2026-12-03T22:55:00+00:00 | 2026-12-04T12:40:00+00:00 | 98.65 | 98.6500 | 1697.1900 | END_OF_DATA |

The full map is in `lot_map.json` (12716 rows).

## Provisional status

- The broker's DEMO commission schedule is **unverified**; these levels are a sweep, not a quote.
- The published Standard XAUUSD tier (0 USD per lot per side at ≤10 lots daily two-sided volume,
  else 5 USD per lot per side on the whole day) is *not* applied here as a fact. At 0.01 lot per
  trade the two-sided daily volume stays far below 10 lots, so that published rule would imply 0
  commission — recorded as a provisional observation only, pending broker confirmation for the DEMO server.
- The server-time rule is unverified, so day-boundary and session-dependent figures stay provisional.

