# COMMANDS_AND_RESULTS

| # | Command (exact) | Exit | Result |
|---|---|---|---|
| 1 | sha256 manifest re-verification of Stage 0–5 bundle (17 files) | 0 | 17 OK, 0 BAD |
| 2 | `gh api repos/.../branches/<name>` (mission, phase12-gate) | 0 | heads unchanged: `409a5fcf…`, `ee3e1314…` |
| 3 | `gh api repos/.../pulls/<38,40,44,45,46,47>` | 0 | heads/states unchanged vs PR_MATRIX.json |
| 4 | `gh api repos/.../actions/runs?per_page=3` | 0 | latest `52825009021` success on `409a5fcf…` |
| 5 | candidate tree blob compare (mirror pairs) | 0 | blob SHAs equal for both sampled pairs |
| 6 | candidate exact-HEAD test suites (pytest/compileall/preflight) | NOT_RUN | candidate source absent on active branch; Windows/Python 3.11.8 runner unavailable in Linux sandbox |
