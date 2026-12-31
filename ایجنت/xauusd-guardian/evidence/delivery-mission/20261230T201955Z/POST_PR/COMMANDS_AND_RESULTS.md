# COMMANDS_AND_RESULTS

1. `gh pr create --base main --head arena/0facbec5-ketabkhane-ai-xauusd --body-file` — exit 0 — PR #48.
2. `gh pr view/checks 48` + jobs API — mergeable, BLOCKED state, both test jobs failure at "Run test suite".
3. `gh run view --log` / artifact download — EOF (recorded verbatim in session; step API used).
4. No merge command issued.
