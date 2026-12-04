# MT5 timestamp and broker-clock correction — 2026-12-04

Status: Python tests and compile PASS on commit
`7d24c9414df7ef781e84e60dd6c651ac3fa63cb0` (Guardian CI workflow
`47342034132`). The Windows/MT5 MQL5 compile and live clock probe remain pending.

## Critical finding

The previous implementation incorrectly described timestamps returned by the
MetaTrader5 Python API as broker-local wall-clock epochs. MT5 Python bar and
tick timestamps are UTC Unix timestamps. The existing exporter already used
`datetime.fromtimestamp(epoch, timezone.utc)`, so its TSV date/time columns
were UTC all along; they were not broker-local timestamps.

Consequences:

- Do not apply a broker UTC+2/UTC+3 offset to the raw MT5 epoch.
- The previous `aronmarkets_server_time_analysis.json` seam analysis must not
  be used to infer broker DST from the exported UTC calendar-day boundaries.
- Keep the raw TSV immutable. Its SHA-256 remains
  `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af`.
- Convert UTC to broker wall time only for server-session/day grouping, using a
  separately evidenced offset rule. Never change the stored source timestamps.

## Implemented correction

1. `Mt5ReadOnlyAdapter.copy_rates_range` now documents the UTC epoch contract.
2. `server_time_probe` now reports tick UTC timestamp and feed age/clock skew;
   it no longer reports that difference as broker timezone.
3. `export_m1_history.py` labels output timestamps and summary fields as UTC.
4. `BrokerClock.to_utc` is identity decoding of the MT5 UTC epoch;
   `BrokerClock.to_server` derives a separate broker wall-clock view.
5. `analyze_server_time.py` no longer treats UTC bar-day seams as broker DST
   evidence.
6. `GuardianServerClockProbe.mq5` records `TimeTradeServer`, `TimeCurrent`,
   `TimeGMT`, and `TimeLocal` at repeated intervals, without orders or
   account financial reads. `analyze_mql5_clock_probe.py` summarizes the
   current offset and stability.
7. `collect_broker_spec.py` no longer labels Python tick age as a server
   timezone measurement.
8. `commission_scenarios.py` and `run_commission_scenarios.py` calculate
   explicit fee scenarios from broker-day two-sided volume. The public Standard
   schedule remains provisional for DEMO applicability and only effective from
   2025-08-17; it is not promoted to verified commission.

## Commission calculation semantics

For the published Standard scenario:

- Daily volume input is opening lots plus closing lots.
- At or below 10.0 two-sided lots: commission is zero.
- Above 10.0 two-sided lots: USD 5 per lot per side applies to the entire
  two-sided volume, not just the excess.
- Example: 6.0 lots opened and 6.0 lots closed = 12.0 two-sided lots; provisional
  commission = 12 × $5 = $60 for that broker day.

The scenario tool can aggregate individual opening/closing deal records into
two-sided daily volume using the current EU-DST server-clock model. This grouping
is provisional for historical DEMO days; the tool never invents deal records. No DEMO history/financial fields are queried.

## Current limitations / next verification

- Full Python test suite and compile step passed in Guardian CI workflow `47342034132` on commit `7d24c9414df7ef781e84e60dd6c651ac3fa63cb0`.
- Compile and run the MQL5 probe on the user's Windows MT5 terminal; verify
  Windows time synchronization before trusting `TimeGMT`.
- Preserve the resulting CSV and JSON as append-only evidence.
- The live offset probe establishes only the present server wall-clock offset.
  It does not prove historical DST dates back to 2017.
- The commission calculator is a scenario tool. A true historical fee result
  requires actual trade/deal volume and the applicable historical commission
  schedule. The present M1 price dataset alone contains neither.
- No raw market data is changed; no orders, order checks, balance/equity reads,
  or account modifications are performed.
