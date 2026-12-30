# PR_RECONCILIATION — Stage 5 (live, read-only)

Head check-runs queried live (PR_MATRIX.json): #38 4/4, #39 15/15, #40 5/5 (DRAFT), #41 2/2 (DRAFT), #43 6/6 (15 reviews), #44 5/5, #45 0/0 (depends on #44), #46 0/3 RED (DRAFT), #47 2/2 (independent mt5-ea, EXCLUDE from Guardian).
Candidate-relative compare (INTEGRATION_PLAN.md): most PR lines diverge from candidate at merge-base `1dad9588…` (1111 behind). #40 is closest (+2/-21 vs candidate, base `19a19fde36` integrated line) → first F5 reconciliation target. #44↔#45 and #46 dependencies recorded; none merged/closed (no authorization).
Decisions: INCLUDE=none yet; EXCLUDE=#46 head, #47 (Guardian scope); REWORK-CHECK=#40, phase12-gate; DEFER=#38,#39,#41,#43,#44,#45; BLOCKED=typo-path files.
Gate 5: `BLOCKED` pending Gate 0/1 owner decisions. No PR was merged, closed, or deleted.
