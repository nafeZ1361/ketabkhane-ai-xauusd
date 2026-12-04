# PHASE 12 — RISK MANIFEST

**Status: BLOCKED — NOT APPROVED.**
The manifest is frozen and verifiable; the risk path it describes is not authorized.

**Artefact:** `evidence/phase12/risk-manifest.json` (+ sidecar `.json.sha256`)
**Builder:** `scripts/phase12_manifest.py` (stdlib only; deterministic)
**Verifier:** `scripts/phase12_gate.py` (`manifest_problems`, `boundary_contract_frozen`)
**Consumer:** the Phase 12 gate and the independent Inspector

---

## 1. What the manifest is

One JSON file that pins the Phase 12 artifact set to SHA-256 digests and records the approval-chain
state the contract depends on. It is the link between the documents, the implementation and the tests:
if any pinned file changes without the manifest being regenerated, the gate reports
`RISK_MANIFEST_NOT_FROZEN` and fails closed.

It is deterministic by construction — sorted keys, no timestamp, no environment, no host name — so
building it twice from the same tree yields the same bytes and the same digest. That is what makes the
digest quotable in evidence.

## 2. Structure

```json
{
  "schema": "phase12.artifact_manifest.v1",
  "phase": 12,
  "contract": "phase12.execution_boundary.v2",
  "status": "BLOCKED",
  "risk_path": {
    "a04": "ABSENT",
    "fixed_volume_contract": "NOT_ACCEPTED",
    "status": "BLOCKED"
  },
  "approval_chain": {
    "records": ["A-01", "...", "A-09"],
    "chain_valid": true,
    "chain_reason": "VALID",
    "chain_digest": "sha256:..."
  },
  "artifacts": { "<path>": "<sha256>" },
  "notes": ["..."]
}
```

| Field | Meaning | Fail-closed behaviour |
|---|---|---|
| `artifacts` | digest of every Phase 12 document, script and test | a missing file is recorded as `MISSING`, never omitted; `MISSING` can never read as verified |
| `approval_chain.chain_valid` | result of recomputing every record digest and every link | `false` ⇒ gate reports `APPROVAL_CHAIN_INVALID` |
| `approval_chain.chain_digest` | SHA-256 over `id:record_sha256` lines | identifies the exact chain a manifest was built against |
| `risk_path` | presence of an accepted risk record | anything but an accepted phase-12 record leaves the gate BLOCKED |
| `status` | `BLOCKED` until an accepted risk record exists | `READY_*` values still do not authorize execution |

`status` values are deliberately not "PASS": the manifest is an integrity artefact, not a permission.

## 3. Limits and inputs the risk path must fix before acceptance

The manifest names the risk path; it does not define it. The two alternatives are specified in
`A04_MINIMUM_FIELD_PROPOSAL.md` (path A) and `RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md` (path B). Until
the owner chooses one and a correctly sealed record exists, the following remain undefined and
therefore unimplementable without inventing them:

| Item | State |
|---|---|
| Maximum lots per trade, per position, aggregate | PROPOSED in path B — NOT APPROVED |
| Risk fraction per trade and its unit | UNRESOLVED — the `0.25` setting's unit is not established in code |
| Sizing input source (account equity vs fixed volume) | UNRESOLVED — path A needs A-04, path B needs no financial field |
| Daily loss stop / max concurrent positions | PROPOSED in path B — NOT APPROVED |
| Data source for price, spread and stop distance | existing read-only adapter; not re-verified in this phase |

## 4. Validation and failure behaviour

- Rebuild is the only supported edit path; hand-editing the JSON is detectable by design.
- `python scripts/phase12_manifest.py --check` returns 0 when the tree matches, 1 with
  `DRIFT <keys>` otherwise. CI runs it; the Inspector runs it independently.
- A drift is never repaired by widening the manifest silently: the manifest is regenerated only after
  the underlying change is reviewed and tested.
- When the approval chain changes (a new record is sealed), the manifest must be rebuilt because
  `chain_digest` moves; a stale `chain_digest` is itself evidence that the manifest predates the chain.

## 5. Audit and tests

| Concern | Artefact |
|---|---|
| Determinism (same tree ⇒ same bytes) | `tests/unit/test_phase12_manifest.py::test_manifest_is_deterministic` |
| Every artifact pinned | `test_manifest_pins_every_artifact` |
| Missing artifact recorded, not dropped | `test_missing_artifact_is_recorded_not_omitted` |
| Drift detected | `test_drift_is_detected` |
| Status stays BLOCKED without a risk record | `test_manifest_status_stays_blocked_without_risk_record` |
| Committed manifest matches the tree | `test_repository_manifest_matches_the_tree_when_present` |
| Gate consumes the manifest instead of a substring | `tests/unit/test_phase12_gate.py::test_edited_boundary_source_blocks` |

## 6. What remains

1. Owner decision on path A (A-04 minimum fields) or path B (fixed-volume contract).
2. A correctly sealed `RISK_AUTHORIZATION` record for phase 12, named in the execution
   authorization's `prerequisites`, with machine-checkable expiry, scope and single-use flag.
3. An execution-authorization record declaring `record_type: EXECUTION_AUTHORIZATION` for phase 12.
4. A fresh independent Inspector PASS on the exact candidate SHA.
5. Regeneration of this manifest on the final candidate, followed by `--check` returning 0.

Until items 1–2 exist, the gate stays BLOCKED. No agent may perform items 1–2 on the owner's behalf,
and no test may be weakened to make the gate green.
