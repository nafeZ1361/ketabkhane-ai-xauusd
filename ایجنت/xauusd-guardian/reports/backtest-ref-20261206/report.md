# Historical backtest report

- generated_utc: `2026-12-06T17:38:11Z`
- software_revision: `ddc491669ed7b3bb451e52f81a211d505f176316`
- symbol/timeframe: `XAUUSD./M5`
- input_sha256: `5bc17b44fc2f5e74294d952d9384ff1c229a98d055baee151f36e1b8a6f01a19`
- content_sha256: `38a9cb2c1089ca6084e4eb4dd4c090a40c467da27e6ce905470ffef30b4bd640`

## Results

| Metric | Value |
|---|---:|
| gross_pnl_price_units | 1478.49 |
| net_pnl_price_units | 1478.49 |
| trade_count | 12787 |
| wins | 3397 |
| losses | 9385 |
| breakeven | 5 |
| win_rate | 0.2656604363806991475717525612 |
| expectancy_price_units | 0.1156244623445687025885665129 |
| profit_factor | 1.036834480396125938152035128 |
| max_drawdown_price_units | 2525.49 |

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
