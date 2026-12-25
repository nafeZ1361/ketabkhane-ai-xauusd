## Phase 6 — trusted Inspector acceptance, aligned with criterion 11

Implements the remaining requirement of `ایجنت/xauusd-guardian/PHASE6_PLAN.md` criterion 11 —
“Independent read-only Inspector PASS on a frozen snapshot” — without inventing extra gates and
without loosening the ones that exist.

### What this changes

**1. Workload identity is now cryptographic, not self-asserted.**
The harness requests this run's OIDC token (`id-token: write`), verifies its RS256 signature against
GitHub's public JWKS (`https://token.actions.githubusercontent.com/.well-known/jwks`, PKCS#1 v1.5
implemented in stdlib — no new dependency), and binds the claims `iss`, `aud`, `repository`, `ref`,
`sha`, `workflow_ref`, `exp`, `iat`. Nothing is inferred from runner name, run id, or environment
strings. The token is held in memory for one step: never written to `GITHUB_ENV`, never printed,
never stored in an artifact.

**2. The human-review blocker is removed, with the reason recorded.**
Criterion 11 requires an independent read-only Inspector PASS; it does not require a human reviewer.
The report now carries `human_reviewer_note` stating that fact, instead of a waiver asserted in code.

**3. Acceptance gate = trusted source ref + verified workload identity + technical checks.**
Anything missing yields `NOT_ESTABLISHED`. The gate can no longer be satisfied by the workflow
vouching for itself.

**4. CI fixture fix (carried over).** `tests/test_a4_pipeline.py` uses the tracked synthetic fixture
instead of the gitignored `data/sample_300k.tsv`, which is what made `test (3.10)` / `test (3.12)`
green.

### Validation on this branch (ref deliberately not trusted)

Run [46716760468](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46716760468):

```
signature_verified : true
claims             : issuer ✓ audience ✓ repository ✓ sha ✓ exp ✓ iat ✓
                     ref ✗ workflow_ref ✗      (branch = work/phase6-inspector-acceptance-…)
reason             : CLAIM_MISMATCH:ref,workflow_ref
acceptance_gate    : NOT_ESTABLISHED
```

That is the verifier working: a genuine GitHub token validates cryptographically, and a run that did
not come from `refs/heads/inspector/trusted-20261201` is refused. Technical checks in the same run:
focused **21**, full **570**, `compileall` **0**, M4/M5/M9 each killed, manifest
`9263b53e…` and archive `eea489…` unchanged, target `cebb6e75…`.

### What is blocked, and why

This PR targets `inspector/trusted-20261201`, which is protected by ruleset `protect-trusted-inspector-source`
(approvals = 1, `bypass_actors: []`, `current_user_can_bypass: never`). Self-approval is not possible and
bypassing the ruleset is out of scope. **Until an authorized reviewer approves this PR, the trusted branch
keeps the previous harness and no ACCEPTED verdict can be produced.** That is the only remaining blocker.

### Evidence

| Item | Value |
|---|---|
| Validation run | https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46716760468 |
| `report.json` | `42dc37d13bbcde43e54d4012bb6b46cb6fb3858a59afeeff139185c6bf6d7bf2` |
| `evidence-index.json` | `1b37249e3b266f0c30da6f527cd1787f66efdf96d7e6f5719246506c7ad1e04f` |
| harness script | `bf3a295b60218adcad9dbcd5d92af56b12fbaa6db61acfabb3e19866ba66d76d` |
| CI (3.10 / 3.12) | run [46716591636](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46716591636) — success |
