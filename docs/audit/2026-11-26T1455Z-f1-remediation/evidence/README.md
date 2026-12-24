# Audit evidence — F1 remediation and gate, 2026-11-26

Scope: Developer-side remediation of F1-COV-1 on commit `58878fd`, candidate freeze, mutation
reconciliation, external-report verification, and the Phase 3 BOM reconciliation. No inspection
verdict is claimed here; the gate verdict is `INDEPENDENCE_NOT_ESTABLISHED`, recorded in
`docs/PHASE5-F1-REMEDIATION-AND-GATE-20261126.md`.

## Instrument

| File | Purpose | SHA-256 |
|---|---|---|
| `harness/manifest.py` | deterministic tree manifest; convention validated by reproducing the prior audit's `bb2af419…2316a` | `9d966365…4ece` |
| `harness/mutate_f1.py` | single-point mutation sweep over a disposable copy; restores and re-hashes the module after every mutant | `c8acba28…1d52` |

## Evidence

| File | Purpose |
|---|---|
| `evidence/candidate.patch` | the only change in the candidate: three negative tests, one file |
| `evidence/cand-freeze-before.files.sha256` | candidate listing before the verification run (410 entries) |
| `evidence/cand-freeze-after.files.sha256` | same after — byte-identical to the before file |
| `evidence/cand-freeze-*.manifest.sha256` | aggregate: count, listing bytes, `80ef41b0…318a0` |
| `mutation-results-pristine.json` | sweep against the pristine 66-test suite → 3/6 killed |
| `mutation-results.json` | sweep against the remediated 72-test suite → 6/6 killed |
| `evidence/external-report-verification.md` | recomputation of the external F1 report and all 11 claimed artifacts |
| `evidence/phase3-bom-reconciliation.md` | byte-level root cause of the Phase 3 evidence digest mismatch |
| `evidence/publication-banner.md` | the Developer banner under which the inspector's sealed entry was published |

Per-mutant pytest logs (`M1…M6.pytest.log`) live in the disposable copy `C:\GuardianF1\mut-20261126`,
which is outside the repository; their summaries are embedded in the two JSON result files.

## Superseded — do not cite

`evidence/cand-before.*` and `evidence/cand-after.*` were produced with a first, self-invented manifest
convention (`hash  path`, digest of the normalised text). That convention could not be validated against
the project's published manifest value, so it was replaced by the tab-separated file listing format whose
digest reproduces `bb2af419…2316a` exactly. The superseded files are retained, not deleted, and carry no
claim. `evidence/crosscheck-wt58878fd.*` is the unfiltered listing of `C:\GuardianF1\wt-58878fd`
(480 entries, including 70 `.pyc` files left by a previous `compileall`); the validated cross-check is the
410-entry `__pycache__`-free reconstruction recorded in the report.

## Reproduce

```powershell
$py = 'C:\Users\icFixer.ir\Desktop\پروژه ایجنت\ایجنت\xauusd-guardian\.venv\Scripts\python.exe'
$aud = 'docs\audit\2026-11-26T1455Z-f1-remediation'
& $py "$aud\harness\manifest.py" 'C:\GuardianF1\cand-f1cov-20261126' "$aud\evidence\repro-freeze"
& $py "$aud\harness\mutate_f1.py" $aud 'C:\GuardianF1\cand-f1cov-20261126\ایجنت\xauusd-guardian' 'repro-mutation.json'
```

The sweep is destructive only inside `C:\GuardianF1\mut-20261126`, which it rebuilds from the source
each run; it never writes to the candidate worktree.
