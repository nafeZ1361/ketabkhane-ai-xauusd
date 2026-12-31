# Broker-spec content review (candidate, read-only)

Files: `data/metadata/broker_spec_xauusd.json`, `data/metadata/broker_source_manifest.json` (+ dated evidence copies 2026-12-04).

Facts inside the artifacts:
- Collected: `2026-12-04T09:18:33Z` via `scripts/collect_broker_spec.py`, read-only Python MetaTrader5 API (mt5-python 5.0.6231), server `AronMarkets-Demo`, symbol `XAUUSD.`, company Aron Markets Ltd.
- `server_time_probe`: value `2.0` hours ahead of UTC — measured instantaneously; the artifact itself states this is an instantaneous measurement, NOT a historical DST rule.
- Sessions: `trading_sessions` reason states session quotes/trades are not exposed by the Python MetaTrader5 API (MQL5-only).
- Several fields carry the note "current DEMO server value; historical server configuration may differ"; some values null.

Stage 7 consequence (precise): dated broker evidence EXISTS (correcting any earlier blanket "no dated doc" reading), but by its own contents it does not prove historical timezone/DST behaviour or trading sessions. Gate 7 remains BLOCKED; no fixed +2 offset may be generalized; no market dataset exists; nothing was collected/committed in this mission (historical collection by the project predates this mission and is recorded as-is).
