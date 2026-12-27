# Leakage Audit

Implementation commit: `3058c17fcab7adfb993c960a6db608d70ee86772`.

Status: `PARTIAL`.

Passed regressions:

- Supertrend outputs for every prefix equal the corresponding full-series prefix after causal warm-up correction.
- FracDiff outputs for every prefix equal the full-series prefix after removing total-length-dependent window width.
- Walk-forward overlapping test windows are rejected; integer parameters are enforced.
- Backtest signals use close-at-t for execution at next-bar open; batch/stream parity passes.

Remaining audit work: complete per-feature availability timestamps and provenance, indicator reference-equivalence review, forming-bar tests, purged/embargoed trainer integration, and independent leakage inspection. No claim that every possible leakage path is eliminated is made.
