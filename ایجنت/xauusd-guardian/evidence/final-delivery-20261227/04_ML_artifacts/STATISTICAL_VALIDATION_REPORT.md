# Statistical Validation Report

Implementation commit: `3058c17fcab7adfb993c960a6db608d70ee86772`.

Status: `BLOCKED / INSUFFICIENT_EVIDENCE`.

PSR, DSR, PBO, bootstrap confidence intervals, multiple-testing correction, independent-trial counting, and parameter-stability validation are not implemented as a complete validated module in this snapshot. Existing YAML gate labels and historical A3 negative findings are preserved; they are not new confirmation.

No numerical PSR/DSR/PBO reference cases were available to execute, and no real independent OOS sample exists. Insufficient sample size is never converted to PASS. `STATISTICAL_ACCEPTANCE=BLOCKED`; thresholds were not changed.
