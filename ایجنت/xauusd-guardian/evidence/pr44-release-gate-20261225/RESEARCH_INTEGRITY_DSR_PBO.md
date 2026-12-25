# Research integrity report: A3 grid, DSR and PBO

Audited code SHA: b52126ab81247a24fbb0ac7c26a0ca36d716bdf4
Scope: DEC-2026-031 and DEC-2026-032 are kept as historical records. Nothing below rewrites them.

## 1. Timeline (commit timestamps and trial timestamps, Git history)

| Time (UTC) | Commit / record | Event |
|---|---|---|
| 2026-10-25 18:54 | 11745bd | gates file with DSR/PBO labelled INACTIVE (DEC-2026-025); its raw digest b1ef4e34 is the value DEC-025 recorded |
| 2026-10-25 19:28 | 6760549 | gap-sensitivity pre-registration locked; sidecar 0bfb71eb is the CRLF digest, not the committed LF bytes (ERR-0012) |
| 2026-10-29 15:00:14 to 15:00:21 | docs/evidence/a3_experiments.jsonl | 23 trial records created |
| 2026-10-29 15:06:03 | d9d7914 | `docs/A3_GRID_PREREG.md`, the results, `a3_stats.json`, DSR/PBO set to ACTIVE, verdict FAIL, all committed together |
| 2026-10-29 15:32:20 | 217facf | PBO status reverted to INACTIVE_M_LESS_THAN_2; family count changed to M=1. Bundled in a commit titled "strategy generator + ML integration test" |
| 2026-10-29 15:56:36 | 1dad958 | validation/gates.yaml replaced by a DEPRECATED stub pointing to config/gates.yaml; hash_gates.py left hashing the stub |

The pre-registration text in `docs/A3_GRID_PREREG.md` itself says: "پس از اجرا ثبت شد — نقض ثبت پیش از اجرا" (registered after the run; violation of pre-registration). DEC-2026-031 records the same deviation.

## 2. Results as recorded (not recomputed in this audit)

Source: `docs/evidence/a3_stats.json`, `docs/evidence/a3_experiments.jsonl`, `docs/evidence/a3_ledger.jsonl`.

- N = 23 trials on 60,000 candles (data hash c06a6284...). Families recorded: `ma` 19 trials, `ma_filtered` 4 trials.
- Best trial (ma, fast 10, slow 20): trades 1711, net 3.44, profit factor 1.0054, max drawdown 81.21.
- DSR = 0.007103 (threshold min 0.95). FAIL.
- PBO = 0.728571 (threshold max 0.20). FAIL at the time of the run.
- Verdict recorded in d9d7914: FAIL.

## 3. Why PBO status changed, and what that changes

- DEC-2026-032 says the grid had M=1, not M=2, because the `ma_filtered` family is a variant of MA crossover, and "PBO undefined with M<2".
- The M=2 label existed when the run was made and the FAIL was recorded. The M=1 reinterpretation was written after PBO=0.729 > 0.20 was known.
- Under the project's own rule (`AI_MEMORY/00_START_HERE.md`: "تغییر پس از دیدن نتیجه ممنوع" / changes after seeing the result are forbidden), this is a post-result change. It is recorded, but it is not a clean pre-registered decision.
- Effect on acceptance: the PBO gate is removed from the verdict. The DSR gate still fails independently (0.0071 < 0.95). The negative conclusion (no statistical skill shown) holds either way. A positive conclusion cannot be drawn from this run under any reading.

## 4. Impact on statistical acceptance

STATISTICAL_ACCEPTANCE = BLOCKED (owner decision required).

Reasons:
1. The run was not pre-registered before execution (DEC-031, own admission).
2. The PBO gate was switched off after a failing result (DEC-032).
3. The pre-registration text says 20 MA combinations, but the records contain 19 MA + 4 filtered = 23. N=23 matches the records, not the text.
4. `validation/gates.sha256` and the gate-file pins do not match the committed bytes (ERR-0011), so the gate value a reader would verify is not reproducible.
5. The trial metadata says `is_retroactive: false` for all 23 records (grep count 23). That contradicts item 1 above.
6. No out-of-sample period exists: `gates.yaml` records `oos: DEFERRED_NO_VALID_OOS`, `pristine_range: null`.

## 5. Not citable as evidence

- Any positive claim about the MA family, including the best-trial net 3.44 and PF 1.0054.
- DSR/PBO values as confirmatory statistics. The run is post-hoc and in-sample.
- The "is_retroactive: false" flag, because the record contradicts the decision log.
- The cost-free result. `docs/A3_GRID_PREREG.md` says "هزینه: بدون هزینه" (no costs). The result has no transaction cost, spread or slippage, so it overstates net.
- Reproducibility of the run itself. `data/sample_300k.tsv` is not in the repository (`data/` tracks only `.gitkeep`), so the grid cannot be rerun from this tree.

## 6. Permitted next steps (none of these change the registered search space)

Each step needs the stated input and is independent of the owner decisions above unless marked.

1. Recompute DSR and PBO from the committed `a3_experiments.jsonl` with the frozen formulas. This is a reproducibility check and adds no trial. It does not need the data file.
2. Restore the data file only from an owner-supplied copy whose SHA-256 matches the recorded data hash c06a6284. It must not be regenerated or substituted.
3. Re-evaluate the same 23 trials with explicit costs as a descriptive table, labelled not confirmatory.
4. Any confirmatory test needs a NEW pre-registration, written and committed before execution, with new out-of-sample data supplied by the owner. The existing record must not be amended.
5. Changing the search space (for example, the 7 declared families in ERR-0015) changes N and requires a new pre-registration.

## 7. Items the owner must decide

- Whether DEC-2026-032's M=1 reinterpretation is accepted, or treated as a post-result change to be recorded as such.
- Whether to accept this run as a negative finding only (recommended by the evidence above), or to close it as not admissible.
- Which data source is authoritative, and whether the data file may be restored from an owner copy.

Result: this run supports a negative finding only. It does not support any statistical acceptance.
