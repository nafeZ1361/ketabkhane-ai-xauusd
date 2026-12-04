# Historical backtest report

- generated_utc: `2026-12-04T15:17:41Z`
- software_revision: `4c818b012e1d91dee8f895d26b981aed2769d00d`
- symbol/timeframe: `XAUUSD./M5`
- input_sha256: `9027d3bdd387119adc91c8fa448ee41fb835eb92d908d2ef61d75975303e5e9f`
- content_sha256: `e667da3c6d7abc5d621f788802b93c78e5e3c10f8ea9dc470044b76384b4ed2f`

## Results

| Metric | Value |
|---|---:|
| gross_pnl_price_units | 1697.19 |
| net_pnl_price_units | 1697.19 |
| trade_count | 12716 |
| wins | 3380 |
| losses | 9324 |
| breakeven | 12 |
| win_rate | 0.2658068575023592324630386914 |
| expectancy_price_units | 0.1334688581314878892733564014 |
| profit_factor | 1.044140721616102979672313290 |
| max_drawdown_price_units | 2318.23 |

## Assumptions and limitations

- Historical MT5 OHLC values are BID prices, matching Mt5MarketAdapter.rates().
- A signal is known only after its M5 bar closes and fills no earlier than the next available bar open.
- One abstract unit position is simulated; lot size, leverage and account equity are not modelled.
- Spread is applied adversely to buys using the stored spread_points and explicit point_size.
- Explicit slippage_points is applied adversely to every fill; explicit round-trip commission is deducted at exit.
- Open positions at the data boundary are closed at the final bar close and marked END_OF_DATA.
- P&L, expectancy and drawdown are raw price units per abstract unit, not account-currency values or R-multiples.
- Historical gaps and session closures are not interpolated or converted into synthetic bars.
- This is a deterministic research model, not a broker fill simulator, forecast, profitability claim or guarantee.
