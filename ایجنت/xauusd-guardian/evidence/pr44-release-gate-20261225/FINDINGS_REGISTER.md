# Findings register — PR #44 (audited code SHA b52126ab81247a24fbb0ac7c26a0ca36d716bdf4)

Severity: CRITICAL (research validity) / HIGH (control or claim unsupported) / MEDIUM / LOW.
Status: FIXED (in b52126a, with test) / BLOCKED (needs owner decision, no change made) / OPEN (not addressed in this run).
Evidence paths are relative to the repository root unless stated.

| ID | Sev | Location | Finding (evidence) | Status | Action taken or required |
|---|---|---|---|---|---|
| F-01 | CRITICAL | validation/gates.sha256 | Pin 26413711… matches no committed gates bytes. It equals the CRLF rendering of validation/gates.yaml at d9d7914 (`HASH_PROVENANCE.json`). LF blob digest is 98fb556b…; current blob bd0ea0c5…. | BLOCKED (ERR-0011) | Registered as known state in validation/PIN_MANIFEST.json; CI fails on any further change. Owner must choose re-pin or retirement by DEC. |
| F-02 | HIGH | validation/prereg/gap_sensitivity.sha256 | Pin 0bfb71eb… equals CRLF rendering of the file at 6760549. Committed LF digest is 68b25651…. Wrong from creation. | BLOCKED (ERR-0012) | Registered; CI fails on change. Owner decision on authoritative bytes. |
| F-03 | HIGH | scripts/hash_gates.py (1dad958 onward) | Code hashed validation/gates.yaml (now a DEPRECATED stub) while its docstring named config/gates.yaml. Stub reads "DEPRECATED — see config/gates.yaml". | FIXED b52126a (ERR-0013 code part) | Now hashes config/gates.yaml; default prints only; --write needs an existing DEC ref. Tests: test_hash_pins.py::HashGatesTests. ERR-0013 stays OPEN in the ledger because the ledger is append-only and cannot record a partial fix. |
| F-04 | CRITICAL | docs/A3_GRID_PREREG.md; DEC-2026-031 | Grid executed before pre-registration. Trials 15:00:14–21 UTC; prereg text and results committed together at 15:06 UTC (d9d7914). Admitted in DEC-031. | BLOCKED (owner) | Negative finding only. See RESEARCH_INTEGRITY_DSR_PBO.md. |
| F-05 | HIGH | docs/DECISION_LOG.md DEC-2026-032; commit 217facf | PBO gate switched off after FAIL (PBO 0.7286 > 0.20). Family count reinterpreted M 2→1 after the result. Done in commit 217facf, titled as a feature commit. | BLOCKED (owner) | Recorded in report; DEC entries not altered. |
| F-06 | MEDIUM | docs/evidence/a3_experiments.jsonl | All 23 records carry `is_retroactive: false`, contradicting DEC-031 (grep count 23). | OPEN | Not corrected: evidence files are not rewritten. Needs a new annotated record by owner decision. |
| F-07 | HIGH | data/ | `data/sample_300k.tsv` absent; data/ tracks only .gitkeep. A3 cannot be rerun from this tree (prereg cites this path). | BLOCKED (owner) | Owner supplies a copy matching data hash c06a6284…, or accepts irreproducibility. |
| F-08 | MEDIUM | docs/A3_GRID_PREREG.md | Cost assumption is "بدون هزینه" (no costs). Net results are overstated. | OPEN | Descriptive re-evaluation with costs is allowed; not confirmatory. |
| F-09 | HIGH | .github/workflows/gov-drift.yml (before b52126a) | Drift check verified only test counts. No hash, pin or ledger verification. Green CI did not mean hashes were checked. | FIXED b52126a | Added check_hash_pins.py and check_error_ledger.py to ci.yml and gov-drift.yml. Verified in CI run 51825042341 (steps success). |
| F-10 | MEDIUM | .gitattributes (before b52126a) | No EOL rule for hashed paths. A CRLF checkout changes SHA-256 (the mechanism behind F-01/F-02). | FIXED b52126a | `validation/** text eol=lf`, `config/gates.yaml text eol=lf`. `git check-attr` confirms; no blob changed. |
| F-11 | HIGH | validation/gates.yaml vs DEC-032 | DEC-032 calls validation/gates.yaml "current source". Commit 1dad958 later made it a deprecated stub. Records contradict each other. | BLOCKED (owner) | Canonical choice required (Option A config/gates.yaml, recommended by repository evidence; Option B restore validation/gates.yaml). |
| F-12 | HIGH | ایجنت/xauusd-guardian (branch arena/2dba1a42…) | Phase 5 entry gates unmet: D-008 ACCEPTED_PROVISIONAL, not hermetic (DEC D-008 text); redaction negative tests and nested AGENTS scope not evidenced; no firewall code on branch. | Recorded (status correct) | No change. See ACCEPTANCE_MATRIX.md. |
| F-13 | HIGH | ایجنت/xauusd-guardian/PHASE6_PLAN.md (this branch) | Cites D-029 (exists on the Guardian branch) and PROJECT_STATE.md / DECISIONS_LOG.md (absent here). ERR-0014. Plan also refers to migrations 0001–0003 and MT5 paths from another project, which this repo does not contain. | OPEN (ERR-0014) | Not reconciled. Needs owner decision on which Guardian tree is authoritative. |
| F-14 | MEDIUM | docs/errors.jsonl | Append-only ledger with a duplicate-id check cannot express a status change. ERR-0011/0012/0013 are stale after partial fixes. | OPEN (design) | Owner or next run to add successor records with a new schema field. |
| F-15 | MEDIUM | src/xauusd_research/strategy_generator.py (ERR-0015) | Declared 7 families, 3 implemented. N in reports overstates the search. Changing it changes N. | OPEN | Needs decision (pre-registration impact). |
| F-16 | MEDIUM | src/xauusd_research/ui/server.py (ERR-0016) | UI coverage about 23% (57/254 statements, from ledger). Not re-measured in this run. | OPEN | Not addressed in this run. |
| F-17 | LOW | Git history (ERR-0017, ISSUE-2026-0016) | About 18 MB of CSV/RAR blobs in history. Removal needs a force-push. | OPEN | Not performed. Requires explicit owner authorization. |
| F-18 | LOW | scripts/hash_provenance.py | Needs full history; CI clone is shallow (fetch-depth 1). Evidence tool only, not a gate. | Documented | Run locally with a full clone. |
| F-19 | MEDIUM | docs/A3_GRID_PREREG.md vs records | Prereg text says ma = 20 combinations; records contain 19 ma + 4 ma_filtered = 23. N=23 matches records, not text. | OPEN | Owner to decide which is authoritative; the record is kept as is. |
| F-20 | LOW | commit 217facf | Gate-policy change (PBO status, M) bundled into an unrelated feature commit. Weakens review traceability. | Documented | Historical; no rewrite. |
| F-21 | LOW | ci.yml / gov-drift.yml triggers | Gate-related paths were not in gov-drift triggers before b52126a. | FIXED b52126a | Paths added (validation/**, config/gates.yaml, docs/errors.jsonl). |

## Items verified as not defective in this run

- Research dependencies are separate from the Guardian core: `pyproject.toml` `dependencies = []`; `pytest.ini` `testpaths = tests`; no reference to MetaTrader5, order_send or ایجنت in src/, tests/, scripts/ or pyproject.toml. (Checked with git grep on the PR head.)
- History not rewritten: c667cdb, c9fcb29, aedc2e7 and 072a475 are all ancestors of b52126a. The fix was a fast-forward push (072a475..b52126a). main was not touched.
- Batch/stream parity on tests/fixtures/synthetic_500.csv: exit 0.
- Encoding guard, repo hygiene and legacy transfer verification: exit 0.
