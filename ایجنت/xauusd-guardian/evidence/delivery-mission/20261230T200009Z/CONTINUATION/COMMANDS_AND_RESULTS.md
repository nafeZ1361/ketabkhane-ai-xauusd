# COMMANDS_AND_RESULTS — continuation 2026-12-30T20:00:09Z

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | `date -u` + live `gh api` branches/pulls/runs | 0 | heads unchanged; PR matrix refreshed; run `52825009021` latest relevant |
| 2 | manifest re-verification of runs `20261230T194045Z` + `20261230T195739Z` | 0 | 45 + 50 entries, 0 errors |
| 3 | `gh api git/trees/ff075936…` recursive + subtree lookups | 0 | 783 blobs; Guardian subtree `c992f946…`; 4 typo-path files |
| 4 | `gh api compare/<candidate>...<PR40 head>` | 0 | diverged +2/-21, exactly 3 files |
| 5 | `gh api --paginate pulls/<38,39,40,41,43,44,45,46,47>/files` | 0 | overlap matrix computed |
| 6 | candidate exact-HEAD tests | NOT_RUN | source absent on active branch; Windows/Python 3.11.8 unavailable; EXECUTION_AUTHORITY=NONE |
