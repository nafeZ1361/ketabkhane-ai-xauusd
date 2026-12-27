# Model Inventory

Implementation commit: `3058c17fcab7adfb993c960a6db608d70ee86772`.

| Component | Type | Status | Evidence / limitation |
|---|---|---|---|
| `RegimeDecisionEngine` | Heuristic regime classifier | PRESENT / UNVALIDATED | `ml_engine/regime_tree.py`; no trained weights or calibration evidence. |
| `AdaptiveFeedbackLoop` | Post-hoc heuristic diagnosis | PRESENT / CORRECTED | Loss-only denominator regression passes; not a trained optimizer. |
| Supertrend, Squeeze, HalfTrend, SMC, WaveTrend, Donchian | Technical indicators | PRESENT / CAUSALITY PARTIAL | Supertrend prefix regression fixed; full indicator equivalence audit not completed. |
| FracDiff | Feature transform | PRESENT / CORRECTED | Prefix stability and d=1 numerical reference pass. |
| Triple Barrier | Research labeling rule | PRESENT / CORRECTED | Stop-first and explicit point size tests pass. |
| Trained classifier/regressor | Not present | NOT_STARTED | No model artifact, trainer, calibration, or versioned dataset. |

No model output is execution authorization.
