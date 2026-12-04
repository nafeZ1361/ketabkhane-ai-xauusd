# Historical backtest report

- generated_utc: `2026-12-04T16:38:00Z`
- software_revision: `a2066b894a674b4f4ea60f4663ebcaac205dbb29`
- symbol/timeframe: `XAUUSD./M5`
- input_sha256: `2ed356ff8841e5e6d97888b334691368250e4aff7eb6a466f3d951a453ca93bc`
- content_sha256: `fea9e558fb6d611011198bf1c25f6c837c206240f64a608a3d8709261e2d01a1`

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
