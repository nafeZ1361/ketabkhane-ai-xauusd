# COMMANDS_AND_RESULTS

1. Read `.github/workflows/ci.yml` — steps: install pytest==8.3.4, `python -m pytest`, quality.py, encoding guard.
2. Reproduce: local root pytest — exit 1, FAILED test_at_a4_03/04 (SchemaError: input file not found: data/sample_300k.tsv).
3. Port PR #9 test file (head 29ba5fcc834eb669cbee62284daa0ccb02f71314) — single-file change.
4. Local verify: pytest exit 0 (120 passed); quality.py exit 0 PASS 95.77%; encoding 0. Side-effect evidence files reverted.
5. `git commit 6ff6b9e` +push — exit 0; ls-remote match.
6. Poll `gh pr checks 48` — run 52833294385 both jobs pass. No merge issued.
