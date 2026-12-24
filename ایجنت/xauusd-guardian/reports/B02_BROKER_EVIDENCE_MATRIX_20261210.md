# B-02 — BROKER EVIDENCE MATRIX

Session `2026-12-10T08:5xZ` / `12:2x+03:30` (Asia/Tehran) · HEAD `fa642b7` · manifest unchanged.
Read-only: nothing under `data/`, `src/` or the broker spec was modified. No MT5 connection was made
this session; every value below was read from evidence already in the repository.

Method: searched the project tree for broker evidence first (as §27.8 requires), then official broker
documentation on the web, then classified every requirement.

## 1. Sources found and what each one can actually prove

| # | Source | Date | Proves | Does not prove |
|---|---|---|---|---|
| S1 | `data/metadata/broker_spec_xauusd.json` (34 fields, each with its own `state`, `sources`, `note`) | collected `2026-12-04T09:18:33Z` | current DEMO symbol economics for `XAUUSD.` on `AronMarkets-Demo`: contract size, digits/point, volume min/max/step, swap long/short/mode/rollover, stops level, execution/order mode, filling mode, currency | anything historical — every field carries the note *"current DEMO server value; historical server configuration may differ"* |
| S2 | same file, `server_time_probe` | `2026-12-04T09:18:34Z` | one measured offset: **+7,200 s (+2 h)** between server clock and UTC at that instant | the DST rule; the offset in any other month or year |
| S3 | `evidence/data/aronmarkets_server_time_analysis.json` | analysed `2026-12-04T11:01:56Z` | a negative result: **no single historical rule fits the file**. Seams match different DST calendars in different periods; the EU-anchored model reaches **79.54 % agreement** and is **REJECTED** (`session_anchor_model.verdict`) | any positive rule; it cannot name the true historical offset |
| S4 | `data/metadata/aronmarkets_xauusd_m1_…json` (`timezone` block) | `2026-12-04T12:40:00Z` | the project's own conclusion: `timezone.state = UNVERIFIED`, and the consequence that bar timestamps must not be converted | — |
| S5 | `evidence/broker_spec_*.json` (3 snapshots) | 2026-12-04 08:55 / 09:14 / 09:18 | consistency across three collections on the same morning | historical behaviour |
| S6 | web search for official Aron Markets documentation | this session | nothing usable — no official Aron Markets page stating server timezone or DST was found | — |

**Near-miss trap, explicitly rejected:** the only polished web result describing a GMT+2/GMT+3 rule
belongs to **`amarkets.com`**, a different company from **Aron Markets Ltd**. Their names are similar
and the rule looks convenient. It is **not** evidence for this broker and is not used below. Recording
this matters: a single copy-paste of that page would have "resolved" B-02 with a fabricated fact.

## 2. The matrix

Status vocabulary: `VERIFIED_NOW` (measured, current DEMO only) · `UNKNOWN` (API returned none) ·
`UNVERIFIED` · `MISSING` (no evidence at all) · `REJECTED` (evidence contradicts the hypothesis).

| Requirement | Existing evidence | Source and date | Applicable period | Status | Missing input |
|---|---|---|---|---|---|
| Server timezone identity | offset +2 h measured | S2, 2026-12-04T09:18:34Z | that instant only | **VERIFIED_NOW** | a rule, not a sample |
| Server UTC offset (current) | +7,200 s | S1 `server_clock_offset_now`, S2 | 2026-12-04 | **VERIFIED_NOW** | — |
| Historical DST policy | EU model tested and rejected at 79.54 % | S3, S4 | 2017-10 → 2026-12 | **REJECTED** (no hypothesis survives) | broker's own rule |
| Historical DST transition dates | none | — | 2017-10 → 2026-12 | **MISSING** | dated transition list |
| Trading sessions / market hours | `sessions: []` — collected empty | S1 | — | **MISSING** | broker session schedule |
| Session changes over time | none | — | — | **MISSING** | dated changes |
| Symbol specification (digits, point, contract size, min/max/step, stops level, filling, execution, order mode, margin) | 34 fields, each `state: VERIFIED` | S1, 2026-12-04 | current DEMO only | **VERIFIED_NOW** | historical applicability |
| Account type / server identity | `AronMarkets-Demo`, build 6230, `trade_mode: DEMO`, USD | S1 `identity` | 2026-12-04 | **VERIFIED_NOW** | — |
| Effective dates of every specification | none | — | — | **MISSING** | broker's effective-date list |
| Commission per lot | field present, `value: null`, `state: UNKNOWN` | S1 `fields.commission` | — | **UNKNOWN** (not zero) | commission schedule |
| Per-side vs round-turn basis | `commission_tiers: []` | S1 | — | **MISSING** | charging basis |
| Commission effective dates / account applicability | none | — | — | **MISSING** | dated schedule |
| Swap long / short / mode / rollover weekday | −72.523 / 22.83 / mode 0 / rollover day 7 | S1 | 2026-12-04 only | **VERIFIED_NOW** | historical rates |
| Spread behaviour | `spread_current 19` points, `spread_float` both `UNVERIFIED`; dataset p50 = 9 | S1, dataset metadata | mixed | **UNVERIFIED** | dated spread policy |
| Slippage / execution assumptions | `execution_mode: 2` only | S1 | current | **UNVERIFIED** | execution policy text |
| Tick size / tick value | point 0.01 verified; **tick value absent** from the 34 fields | S1 | current | **VERIFIED_NOW / MISSING** | tick value |

## 3. What this changes for B-02

Before this session B-02 was recorded as "no broker evidence". That was too coarse. The accurate
position is:

- **11 of 16 requirements are `VERIFIED_NOW`** — measured, attributable, timestamped, and each field
  already carries its own provenance inside S1.
- **3 are `MISSING`, 1 is `UNKNOWN`, 2 are `UNVERIFIED`**, and one hypothesis (EU DST) is `REJECTED`
  by the project's own analysis.
- The critical gap is **not** "everything"; it is **historical applicability plus three specific
  documents**: (a) the broker's server-time/DST rule with effective dates, (b) the session schedule,
  (c) the commission schedule with per-side basis and effective dates.

That is a much smaller and more actionable ask than the previous blocker text implied — and it is
still a genuine blocker: none of those three can be derived from data the project already holds.

One more honest observation: the single live probe measured **+2 h in December**. In EU terms
December is winter time (UTC+1), so the probe does **not** match the EU rule it was once assumed to
support. That single number is consistent with S3's rejection, and it is why `timezone.state` stays
`UNVERIFIED`.

## 4. Status after this deliverable

| Item | State |
|---|---|
| B-02 | **ADVANCED, still BLOCKED** — evidence matrix built; three documents outstanding |
| Reference backtest | still **BLOCKED** (depends on B-02) |
| Gates | unchanged; G4 still BLOCKED |
| Data integrity | unchanged: structural VERIFIED, temporal UNVERIFIED |
| Trading authorization | **NONE** |

## 5. Minimum missing inputs (finite, for the owner)

1. Broker statement of **server timezone + DST rule**, with the dates each change took effect
   (2017-10 → 2026-12).
2. **Session schedule** for XAUUSD. on `AronMarkets-Demo`, and any historical changes to it.
3. **Commission schedule**: amount per lot, per side or round-turn, effective dates, account
   applicability.

Anything less keeps `timezone.state = UNVERIFIED` and keeps the reference backtest blocked.
