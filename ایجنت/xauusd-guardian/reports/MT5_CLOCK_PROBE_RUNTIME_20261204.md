# Aron MT5 live clock probe — 2026-12-04

## Result

**Observed current broker wall-clock offset: UTC+02:00**, stable across five consecutive one-second samples on the Aron Markets DEMO terminal.

The probe ran after Windows Time Service successfully resynchronized. This is a current-time observation only; it does not establish historical DST transitions or prove the broker's historical offset policy.

## Source CSV

File: `%APPDATA%\\MetaQuotes\\Terminal\\Common\\Files\\GuardianClockProbe.csv`

SHA-256:
`6CDDB29B4A31D599B962E59815ED7CF105A5571EC36247055E5D5C3CAF2C364B`

Exact captured rows:

```csv
sample,time_trade_server,time_current_last_quote,time_gmt_pc_derived,time_local_pc,server_minus_gmt_seconds,local_minus_gmt_seconds,server_minus_local_seconds
1,2026.12.04 15:50:51,2026.12.04 15:50:51,2026.12.04 13:50:51,2026.12.04 17:20:51,7200,12600,-5400
2,2026.12.04 15:50:52,2026.12.04 15:50:52,2026.12.04 13:50:52,2026.12.04 17:20:52,7200,12600,-5400
3,2026.12.04 15:50:53,2026.12.04 15:50:53,2026.12.04 13:50:53,2026.12.04 17:20:53,7200,12600,-5400
4,2026.12.04 15:50:54,2026.12.04 15:50:54,2026.12.04 13:50:54,2026.12.04 17:20:54,7200,12600,-5400
5,2026.12.04 15:50:55,2026.12.04 15:50:55,2026.12.04 13:50:55,2026.12.04 17:20:55,7200,12600,-5400
```

## Windows time synchronization evidence

Immediately before this second probe, the user ran `w32tm /resync` successfully. The subsequent `w32tm /query /status` output reported:

- Leap Indicator: 0 (no warning)
- Stratum: 5 (synchronized to secondary NTP reference)
- Source: `time.windows.com,0x9`
- Last Successful Sync Time: `2026-12-04 17:19:06`
- Root Delay: 0.1226529 s
- Root Dispersion: 7.8303197 s

The probe sample began at local PC time 17:20:51, approximately 105 seconds after the reported successful synchronization. The root dispersion is not zero; retain the result as a stable observed offset with a small host-time uncertainty, not a laboratory-grade UTC attestation.

## Interpretation

- `TimeTradeServer - TimeGMT = +7200 s` in all five samples: current server display clock observed at UTC+2.
- `TimeLocal - TimeGMT = +12600 s`: Windows local clock configured at UTC+3:30.
- `TimeTradeServer - TimeLocal = -5400 s`: server display clock is 90 minutes behind this Windows local clock.
- `TimeCurrent` matched `TimeTradeServer` in all samples; this is consistent with the last quote time at sampling.

## Engineering consequences

1. MT5 Python API bar/tick timestamps remain UTC Unix epochs. Do not shift stored source timestamps by +2 hours.
2. Use UTC+2 only as the measured current broker wall-clock view for this observation date, and only for broker-local session/day interpretation after the applicable date rule is established.
3. Do not generalize this one winter observation into a historical DST calendar. A summer observation and independently supported historical broker policy are still needed.
4. The earlier CSV (SHA-256 `79F60E0575F886F04C550062A64E42D93E27881CC846C22FEDE60883AEB564F3`) is retained as a separate pre-resynchronization observation; this report uses only the later CSV above.
5. This probe reads clock values only. No account financial fields, positions, deals, orders, or trading actions were accessed.

## Status

**PASS — current offset observed, stable 5/5.**  
**LIMITATION — historical DST and historical DEMO commission applicability remain unverified.**
