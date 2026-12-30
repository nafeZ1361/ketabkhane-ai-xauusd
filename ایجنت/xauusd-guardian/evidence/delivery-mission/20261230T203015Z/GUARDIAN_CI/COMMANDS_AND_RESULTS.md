# COMMANDS_AND_RESULTS

1. Copy guardian-ci.yml from candidate 409a5fcf via contents API (blob 58d88a35…) — identical to prior fetch.
2. `git commit 4964dd0` (single explicit file) + push — exit 0, ls-remote match.
3. Poll runs for head 4964dd0 — guardian-ci x2 success, root CI success; step-level API all success.
4. No merge issued.
