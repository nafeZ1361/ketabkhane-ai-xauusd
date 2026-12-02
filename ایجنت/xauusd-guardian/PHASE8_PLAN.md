# PHASE 8 — INTEGRATION

Status: ACCEPTED — D-052 (2026-12-02; all ten frozen criteria verified; PR #18 remains Draft/unmerged)
Authority: D-029. Implementation starts only after Phase 7 independent acceptance.

## Mission
Integrate accepted Guardian components through explicit contracts and fail-closed orchestration without enabling broker execution.

## Frozen acceptance criteria
1. Component boundaries are explicit and dependency direction remains valid.
2. Startup rejects incompatible schema/config/contract versions and unknown fields.
3. One deterministic end-to-end research/readiness flow succeeds from controlled fixtures.
4. Any component failure propagates to a safe blocked state; no partial success is reported as healthy.
5. Retry/restart behavior is idempotent and cannot duplicate persisted evidence or simulated trades.
6. Configuration and environment provenance are recorded in the run manifest.
7. No order request construction/submission, LIVE mode, DEMO activation, or prohibited account access.
8. Adversarial integration tests cover malformed messages, stale state, duplicate/replay input, component crash and dependency mismatch.
9. Full suite + compileall + evidence + SHA-256 sidecars pass.
10. Independent read-only Inspector PASS on a frozen snapshot is required.

## Safety
No destructive migration edits, force-push, evidence rewriting or new dependency without approval.


## Frozen integration contract — D-050 (2026-11-29)

Before implementation, the following composition boundary is frozen:

- The integration layer is a pure orchestration boundary over already accepted components: Phase 6 deterministic backtest, Phase 7 verified monitoring report, Phase 5 status-only firewall policy, and Phase 5 persistent Kill Switch state.
- The orchestrator accepts typed historical bars and a mandatory explicit `BacktestSpec`; it recomputes the backtest and never accepts caller-supplied trade outcomes. Backtest remains in-memory and creates no simulated-trade records in persistent storage.
- It accepts a `MonitoringReport` only after `verify_integrity()` succeeds. Only an overall `HEALTHY` report can produce `RESEARCH_READY`; DEGRADED, BLOCKED, malformed or unverifiable telemetry produces BLOCKED.
- The firewall input must be a valid empty-payload `POLICY_STATUS` request and must be allowed by the existing Phase-5 policy. No new operation or authorization is added.
- Kill Switch state must be valid and CLEAR. Missing, malformed, ACTIVE, stale-generation or otherwise ambiguous state blocks; the integration layer never activates, clears, or recovers it.
- Component schema versions are exact and allow-listed. Unknown, missing, boolean-as-integer, or mismatched versions block before any downstream result is reported.
- Integration identity and report digest are deterministic over the canonical bars/spec, verified monitoring report, policy request/decision, Kill Switch generation/state, schema versions and pinned software revision. Wall-clock time is excluded.
- Evidence persistence is create-once: an identical retry returns the existing verified digest without writing a duplicate; a same-identity/different-content collision fails closed. No existing evidence is overwritten or deleted.
- Provenance records the source-bar digest, full backtest assumptions, monitoring input/report digests, schema versions, software revision and evidence digest. Reports contain no credentials, account identifiers or financial fields.
- This layer is research/readiness orchestration only. It does not activate DEMO/LIVE, connect to MT5/broker, read account financial data, create orders, or call execution APIs.

### D-050 implementation boundary

The integration API is intentionally non-executing. `RESEARCH_READY` means only that the historical backtest result and operational telemetry were composed and verified under the frozen contracts; it is not a trading signal, permission to trade, DEMO readiness, or profitability claim. A failed component yields one BLOCKED envelope with stable reason codes and no partial-success status.


### D-050 clock-freshness clarification (pre-acceptance)

The integration caller must supply one timezone-aware UTC observation instant and a positive explicit maximum age for the Phase 7 report. The report timestamp must not be in the future and its age at that injected instant must not exceed the supplied bound. No implicit current-time lookup or hidden freshness default is permitted. This makes replay deterministic while preventing an old HEALTHY report from being treated as current.


### D-050 provenance completeness clarification (pre-acceptance)

The final integration envelope exposes the complete backtest assumptions (BID/ASK fill convention, per-bar spread source, abstract-unit position model, commission model and terminal handling), the Phase 7 source-digest map (including the config-file digest), and runtime provenance (Python implementation/version, operating system and architecture). These values are covered by the canonical input and report hashes. No account identity or host-specific identifier is collected.


### D-050 config-contract version pin

The exact component-version allow-list includes a separately versioned configuration contract (`config=1`) in addition to Guardian, firewall, monitoring and integration schemas. A HEALTHY Phase 7 report must also carry a valid SHA-256 for the source configuration file; the monitor's strict settings loader remains the authority for parsing and rejecting unknown configuration fields.


### D-050 safety-state generation pin

The caller must provide the expected Kill Switch generation alongside the read-only state snapshot. The snapshot generation must exactly match this expected integer; missing, non-positive, mismatched or malformed generations block. The integration layer never activates, clears or recovers the switch.


### D-050 cross-component scope binding

The Phase 7 monitoring snapshot must identify the same symbol and timeframe as the Phase 6 backtest specification. A mismatch, missing field or unknown scope blocks before the backtest result is exposed. Historical bars must also carry the exact current market-contract schema version.


## Phase 8 verification evidence — D-051 (2026-12-02)

Status: TECHNICAL GATES PASS; formal Phase 8 acceptance has not yet been recorded.

- Exact branch HEAD inspected: `dda96a341dc508e44b1f4aa96889e1a5c6b01e22` (Inspector run #70, `46885634615`): focused 22/22, full suite 647/647, compileall 0, static findings 0, read-only write probe denied, source unchanged; 292 source files; manifest SHA-256 `db2ed8d2d141c54ee1252e5b2e50fc0eb99478f49f9b7fb229246d9be638010e`.
- Synthetic PR merge candidate inspected: `1a267f44f6f7c93c6da246eaede15dd7a4f64c04` (Inspector run #71, `46885645542`): same focused/full/compile/static/read-only/source-unchanged results and same source manifest.
- Evidence artifacts and result JSON checksums were independently recomputed and matched GitHub artifact metadata: run #70 artifact `f66e47a0d43c3361085b8ca12b528f91b14564db33eb1588566256fe5423cdb1`, result JSON `107f26d861559f6e5587b223e6c707b23eb5349f5f4c2482b406c87ab84a946e`; run #71 artifact `e81e31480e550b677f5731c945fa0a8723c674769eafd5225ea3da8613f00dcc`, result JSON `719c9ad69b731a3163aad625ef5747fe87c212c6c5ed702e0215e93ddbfd4631`.
- CI passed on the inspected branch HEAD: CI Test & Evidence Gate (Python 3.10 and 3.12) and guardian-ci.
- These runs verify the pre-record source snapshot only. This documentation update changes the source revision; CI and the independent Inspector must pass again on the resulting exact HEAD before formal acceptance is recorded.
- PR #18 remains Draft/open/unmerged. No Phase 9 authorization is implied.


## D-052 — Phase 8 technical acceptance (2026-12-02)

**Status: ACCEPTED — all ten frozen Phase 8 acceptance criteria are satisfied.**

- Exact Phase 8 branch snapshot: `cf3119a79e0ed64de763371290d0569c31abc19e`; independent push Inspector run #81 passed (22/22 focused, 647/647 full suite, compileall 0, static findings 0, 292 source files, stable manifest, all-source read-only write probe denied, distinct non-admin Inspector identity).
- Exact GitHub synthetic PR merge candidate: `89bd1b67bbd05882efc5cde3985bdc9e4b489310`; independent PR Inspector run #82 passed with the same results. CI Test & Evidence Gate passed on Python 3.10 and 3.12 (120/120 each); guardian-ci passed.
- Both Inspector artifact ZIP digests matched GitHub metadata; all seven embedded manifest entries and result JSON sidecars were independently recomputed and passed. Source manifest SHA-256: `38752cb4fe00d390c0bc4fd673605c2708f7f4e73f96550d9c4043fd319cddca`.
- The acceptance evidence and exact run references are recorded in PR #18, D-052. This decision does not authorize merge or Phase 9.
- Safety boundary remains unchanged: no MT5/broker access, account financial reads, order construction/submission, DEMO/LIVE activation or trading permission. `RESEARCH_READY` is research orchestration only.
