# Broker specification — XAUUSD. on AronMarkets-Demo

**Collected:** 2026-12-04T09:18Z · **Method:** read-only Python MetaTrader5 API (5.0.6231) through
`guardian.adapters.mt5_readonly` · **Specification:** `data/metadata/broker_spec_xauusd.json`
**Source manifest:** `data/metadata/broker_source_manifest.json` ·
**Raw evidence:** `evidence/broker_spec_20261204T091833Z.json` (earlier sample `…T085515Z` retained)
**Collector:** `scripts/collect_broker_spec.py` · **Validation:** `guardian.domain.broker_spec`

## 1. Identity

| Item | Value | State |
|---|---|---|
| Broker | Aron Markets Ltd | VERIFIED (terminal + account identity) |
| Server | `AronMarkets-Demo` | VERIFIED |
| Account mode | DEMO | VERIFIED |
| Account currency | USD | VERIFIED |
| Terminal | `C:\Program Files\Aron Markets MT5`, build 6230, connected | VERIFIED |
| Symbol | `XAUUSD.` — "Gold vs US Dollar / Spot" | VERIFIED |

No login number, balance, equity, margin or profit was read; the collector uses the adapter's
identity-only path. Nothing here is a credential.

## 2. Specification fields (all read directly from `symbol_info`)

| Field | Value | Unit | State |
|---|---|---|---|
| contract_size | 100.0 | troy ounces per lot | VERIFIED |
| digits | 2 | decimal places | VERIFIED |
| point | 0.01 | price units | VERIFIED |
| tick_size | 0.01 | price units | VERIFIED |
| tick_value | 1.0 | account currency per tick per lot | VERIFIED |
| tick_value_profit / loss | 1.0 / 1.0 | same | VERIFIED |
| volume_min / max / step | 0.01 / 10.0 / 0.01 | lots | VERIFIED |
| volume_limit | 50.0 | lots (aggregate open) | VERIFIED |
| stops_level | 10 | points | VERIFIED |
| freeze_level | 0 | points | VERIFIED |
| swap_mode | 0 | MT5 enum (interpretation not established here) | VERIFIED |
| swap_long | −72.523 | depends on swap_mode | VERIFIED |
| swap_short | 22.83 | depends on swap_mode | VERIFIED |
| swap_rollover3days | 7 | MT5 weekday enum (meaning not inferred) | VERIFIED |
| execution_mode | 2 | MT5 enum | VERIFIED |
| filling_mode | 1 | MT5 bitmask | VERIFIED |
| calc_mode | 4 | MT5 enum | VERIFIED |
| margin_initial | 0.0 | broker default (no override published) | VERIFIED value, meaning UNVERIFIED |
| spread (current) | 16 → 14 points within 15 minutes | points | **UNVERIFIED — sampled, volatile** |

The spread is deliberately not marked verified as a constant: two reads minutes apart returned 16 and
14 points. A later read *should* differ; treating it as a constant would corrupt any cost model.

## 3. What the API cannot supply

| Item | State | Why |
|---|---|---|
| Commission tiers | **UNKNOWN** | not exposed by `symbol_info()`; comes from the broker's specification dialog or official documentation. No tiers were supplied with this task, so none are recorded — and none are assumed to be zero |
| Trading sessions (quote/trade) | **UNKNOWN** | `SymbolInfoSessionQuote/Trade` are MQL5-only; executing an MQL5 script was not authorized for this collection |
| Historical server-time rule | **PLAUSIBLE_UNVERIFIED** | see §4 |
| Leverage / margin mode | **UNKNOWN** | account-level, outside this task and outside the read-only identity path |

## 4. Timezone investigation

Three independent pieces of evidence, none of which is sufficient alone:

**(a) Live clock probe.** At 2026-12-04T08:56Z and again at 09:11Z the server tick carried an epoch
7,150 s ahead of the machine's UTC clock, i.e. **UTC+2**, rounded to the hour. December is EU winter
time, so UTC+2 is consistent with EET — and would also be consistent with any fixed UTC+2 feed.

**(b) Seam analysis of the export.** Across 2,576 trading days the first bar of the day is at 01:00
except on **169 days** clustered in two windows every year: mid-March → late March, and late October →
early November. Those windows are exactly where the **US** and **EU** daylight-saving calendars
disagree.

**(c) A model that explains both.** If the market session is anchored to a US-Eastern clock while the
server clock follows the **EU** rule, the local open hour must be one hour earlier during exactly those
two windows — and nowhere else. Measured:

| Model test | Result |
|---|---|
| Days evaluated | 2,576 |
| Days inside a disagreement window | 174 |
| …of which one hour early (observed) | **169** |
| Days outside every window that were early | **0** |
| Agreement | **99.806 %** → SUPPORTED |

**Verdict: `PLAUSIBLE_UNVERIFIED`.** The export behaves like a Europe/Kyiv-style server clock
(EET/EEST, UTC+2/+3) with a US-anchored session, and the live probe agrees for December. That is
strong support, **not proof**: the file carries no offset, the broker publishes no rule in the
repository, and a probe taken today cannot establish the rule for 2016.

**Consequence (recorded in `evidence/data/server_time_analysis.json`):** timezone-dependent reference
backtests remain **prohibited**. Bar timestamps must not be converted to UTC on the strength of this
analysis alone.

What would settle it, in evidence order: the broker's own server-time documentation for this server;
or an independently reproducible UTC-anchored event (for example a scheduled US release whose
spread/volume spike is visible in the export at a known UTC minute) confirming the offset on at least
one date per DST regime.

## 5. Conflicts and cross-checks

| Check | Result |
|---|---|
| Internal consistency of the record (schema, ranges, volume grid) | **pass** — `broker_spec.summary(...).ok == True`, one commission gap (no tiers) |
| Volume grid | 0.01 / 10.0 are multiples of the 0.01 step; min ≤ max |
| Fresh API re-read vs recorded spec (28 fields) | **27 identical, 1 differs**: `spread_current` 16 → 14 points, expected for a sampled value |
| Sources disagreeing on a constant | **none** |

No field is marked VERIFIED while a source disagrees with it; the one drifting field is marked
UNVERIFIED for that reason.

## 6. Consequence for the Phase 12 risk path

`guardian.domain.broker_spec.critical_readiness()` reports `critical_verified: true` and
`rollover_verified: true`, so the **conversion inputs** for a USD backtest now exist and are traceable
(contract size 100, tick value 1.0 USD per 0.01 move per lot, point 0.01, stops level 10).

That does **not** unblock Phase 12 execution, and it does not authorize a reference backtest:

- the commission model is UNKNOWN, so net P&L cannot be claimed as account-accurate;
- the sessions are UNKNOWN, so session-boundary logic is unverifiable;
- the timezone is PLAUSIBLE_UNVERIFIED, so UTC conversion is still prohibited;
- the gate's own blockers (`EXECUTION_AUTHORIZATION_*`, `ACCOUNT_DATA_AUTHORIZATION_MISSING`,
  `OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED`, `RISK_DATA_CONTRACT_MISSING`,
  `INSPECTOR_PASS_MISSING`) are untouched by any of this.

## 7. Remaining work

1. Obtain the **commission tiers** exactly as displayed and record them with `min`, `max`, `value`,
   `currency`, `unit`, `direction` — no interpretation, no default to zero.
2. Obtain a **session table** for the symbol (broker documentation, or an authorized MQL5 read-only
   script) and record it with its own source entry.
3. Resolve the **server-time rule** with broker documentation or a UTC-anchored event (§4).
4. Re-collect and re-validate after any terminal/server change; the manifest carries the SHA-256 of
   both the spec and its raw evidence.
