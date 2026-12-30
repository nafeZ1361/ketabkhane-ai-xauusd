# COMMANDS_AND_RESULTS — 2026-12-30T20:08:01Z

1. Live `gh api` branches — exit 0 — heads unchanged. 2. sha256 typo/correct counterpart compare in /tmp/candidate — exit 0. 3. Scratch copy + PR40 3-file replacement via contents API — exit 0 (hashes recorded). 4. `gh api -H Accept:application/vnd.github.diff compare/<cand>...<pr40>` — saved `pr40_vs_candidate.diff`. 5. pytest 10-file in scratch — exit 2 (DEF-EXEC-01). 6. Prototype stub insertion in scratch only — exit 0. 7. pytest 10-file rerun — exit 0. 8. Repo mutations: none (git status shows only pre-existing untracked evidence).
