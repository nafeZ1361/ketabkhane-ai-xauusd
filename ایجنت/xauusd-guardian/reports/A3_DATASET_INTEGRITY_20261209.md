# A3 — DATASET INTEGRITY VERIFICATION

Session: `2026-12-09T19:16:34Z` → end (footer) / `22:46:34+03:30` (Asia/Tehran)
Repository HEAD: `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (`fix/w1-timezone-validation`), unchanged.
13 tracked files modified before and after; nothing in `src/` or `data/` touched.

## 1. Artifacts inspected (paths and hashes measured this session)

| Artifact | Path | Bytes | SHA-256 |
|---|---|---|---|
| Research DB | `C:\GuardianP12\wt\ایجنت\xauusd-guardian\data\research\xauusd_research_utc_corrected.sqlite3` | 1,252,122,624 | `2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26` |
| Raw source | `C:\GuardianP12\wt\ایجنت\xauusd-guardian\data\raw\aronmarkets_xauusd_m1_20171001_20261204.tsv` | 196,632,168 | `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af` |

Both hashes equal the historical references exactly, so no file was rebuilt or modified since
2026-12-04. The original DB was **never opened read-write**: every inspection used SQLite URI
`?mode=ro`.

## 2. Schema and candle identity

`sqlite_master` tables: `bars, bar_revisions, feed_runs, data_gaps, quarantined_series,
audit_events, risk_decisions, signal_runs, signals, symbol_snapshots, ticks, time_sync,
schema_migrations, schema_objects, schema_object_identity`.

```
CREATE TABLE bars (
    symbol TEXT NOT NULL, timeframe TEXT NOT NULL, time_utc TEXT NOT NULL,
    open REAL NOT NULL, high REAL NOT NULL, low REAL NOT NULL, close REAL NOT NULL,
    tick_volume INTEGER NOT NULL, spread_points INTEGER NOT NULL, real_volume REAL NOT NULL,
    content_sha256 TEXT NOT NULL, first_seen_utc TEXT NOT NULL, last_seen_utc TEXT NOT NULL,
    run_id TEXT NOT NULL,
    PRIMARY KEY (symbol, timeframe, time_utc)
)
INDEX idx_bars_tf_time; PK index sqlite_autoindex_bars_1
```

The candle identity is therefore **the schema's own primary key** — `(symbol, timeframe, time_utc)` —
not a definition invented for this audit. The duplicate test pins that DDL, so a future schema edit
that drops the key fails the test rather than silently weakening it.

## 3. Invariants (measured)

| Invariant | Result |
|---|---|
| M1 rows | **3,234,040** — equals the historical reference exactly |
| M5 rows | 647,746 (documented resample) |
| Total bars | 3,881,786 = M1 + M5 |
| Symbols | one: `XAUUSD.` |
| Duplicates under the declared identity | **0** |
| NULL timestamps | 0 |
| OHLC contract violations (low>high, low>open/close, high<open/close, non-positive prices) | **0** |
| Negative spread / negative tick volume | 0 / 0 |
| Timestamp label forms | exactly one: `+00:00` on every row |
| Weekend bars (`strftime('%w')` ∈ {0,6}) | **0** |
| Stored time range (M1) | `2017-10-02T00:00:00+00:00` … `2026-12-04T12:38:00+00:00` |
| Import runs | 1 (`research-7556a81043db`), `inserted=3,881,786`, `revised=0`, `gaps=0`, `status=OK` |

**Weekend basis, stated explicitly:** the weekday is computed from the stored `time_utc` string,
which carries the broker's server stamp *relabelled* `+00:00`. "Zero weekend bars" is therefore a
statement about the **stored clock**, not about certified UTC and not about a verified session
calendar. If the true server offset were ever established as non-zero, the weekday of a boundary bar
could move; that risk is NOT resolved here.

## 4. Source-to-database provenance

| Check | Result |
|---|---|
| Raw data rows (file lines minus header) | 3,234,041 − 1 = **3,234,040** = M1 row count |
| Raw first stamp / DB first M1 stamp | `2017.10.02 00:00` → `2017-10-02T00:00:00+00:00` |
| Raw last stamp / DB last M1 stamp | `2026.12.04 12:38` → `2026-12-04T12:38:00+00:00` |
| Sampled rows compared field-by-field (line 1, 2, 500,000, 1,000,000, 2,000,000, 3,234,040) | **6 / 6 exact** on open, high, low, close, tick_volume, spread |

### Documented transformations

1. **Date format** `YYYY.MM.DD` → `YYYY-MM-DD` (*implicit* — visible in the data and required by the
   code path, but not written down in any manifest).
2. **Time label** `+00:00` appended with **no offset applied** — documented verbatim in
   `feed_runs.reason`: *"source DATE/TIME preserved as UTC without broker offset"*.
3. **M5 resample** — documented in the run summary (`max spread, summed volume, no gap filling`).
4. **No sorting, filling or repair** — supported by equal row counts, identical first/last stamps and
   the metadata quality block; `revised=0`, `gaps=0`.

### Undocumented or unverified

- The `.`→`-` normalisation has **no written record**. It is reversible and lossless, but it is a
  transformation without a manifest entry — recorded here rather than glossed over.
- `content_sha256` per row: its derivation was **not** reproduced. `UNVERIFIED`.
- Provenance is **sampled, not exhaustive**: 6 rows plus counts and endpoints. That rules out
  sorting/filling/deletion on a large scale; it does not prove byte-equality of all 3.2 M rows.

## 5. Automated tests

`tests/unit/test_dataset_integrity.py` — 9 tests, read-only, skipped (not passed) when the dataset is
absent, because `data/` is gitignored.

| Test | Pins |
|---|---|
| `test_bars_table_declares_the_candle_identity_as_its_primary_key` | the identity definition itself |
| `test_m1_bar_count_matches_the_documented_rebuild` | 3,234,040 |
| `test_m5_bar_count_matches_the_documented_resample` | 647,746 |
| `test_no_duplicate_candles_under_the_declared_identity` | 0 duplicates |
| `test_every_timestamp_is_uniformly_labelled` | exactly `+00:00` |
| `test_no_weekend_bars_under_the_stored_clock` | 0 weekend bars, stored-clock basis |
| `test_ohlc_volume_and_spread_satisfy_the_bar_contract` | 0 violations |
| `test_the_import_is_single_run_with_no_revisions_or_gaps` | one run, 0 revised, 0 gaps |
| `test_source_timestamps_are_preserved_without_an_offset` | first and last raw rows appear verbatim |

Patch: `reports/patches/T025-dataset-integrity-tests.patch` —
`sha256 0e8b65c6b9ca98dafbb9ec091e756bba494ebd1886c1ac0d03ddd9ed77942bc2`, 7,291 bytes, 186 lines.
Verified: applies with exit 0 and reproduces the file with **0 line differences**. (git writes the
file with LF, which is the repository's stored form; the CRLF working copy is a checkout artefact.)

## 6. Mutation proof (temporary copy only)

A single copy of the 1.25 GB database was made to `%TEMP%` (2.6 s) and mutated there; the original
was never opened read-write.

| Mutation | Applied | Test result | Other tests |
|---|---|---|---|
| One M1 bar moved from `2020-08-10T16:05Z` (Mon) to `2020-08-09T16:05Z` (Sun) | 1 row changed, weekend count 0 → 1 | `test_no_weekend_bars_under_the_stored_clock` **FAILED** — `assert 1 == 0` | row-count and duplicate tests still **passed** on the same copy — the test is specific, not blunt |
| Reverted, then one bar's `low` set to `high + 5` | `bad_ohlc` 0 → 1, weekend back to 0 | `test_ohlc_volume_and_spread_satisfy_the_bar_contract` **FAILED** — `assert 1 == 0` | weekend test **passed** again |

Cleanup: temporary copy deleted. Original re-hashed afterwards:
`2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26` — **byte-for-byte unchanged**.

## 7. Commands and results

| Command | Result |
|---|---|
| `pytest tests/unit/test_dataset_integrity.py` (env: `GUARDIAN_RESEARCH_DB`, `GUARDIAN_RAW_TSV`) | **9 passed**, 34.48 s, exit 0 |
| `pytest tests/unit` (same env, full suite) | **1241 passed**, 104.45 s, exit 0 |
| mutation 1 → `pytest -k weekend` | 1 failed, exit 1 |
| mutation 2 → `pytest -k "ohlc or weekend"` | 1 failed, 1 passed, exit 1 |

Environment: Python **3.11.8**, pytest **9.2.0**, SQLite **3.43.1**, `-p no:cacheprovider`,
`PYTHONDONTWRITEBYTECODE=1`.

## 8. Status, separated

| Question | Answer |
|---|---|
| Database structural integrity | **VERIFIED** within the stated stored-clock basis |
| Source provenance | **PARTIALLY VERIFIED** — counts, endpoints and 6 sampled rows exact; not row-by-row |
| Transformation traceability | **PARTIAL** — one transformation (date separator) has no written record; `content_sha256` derivation unverified |
| Automated test verification | **PASS** — 9 tests, each invariant mutation-proven where applicable |
| Independent inspection | **NOT_RUN** |
| Formal acceptance | **none** |

**Not claimed:** broker timezone, DST rule, session calendar, commission, swap, or that a backtest on
this data is valid. `B-02` stays open. The dataset's own metadata still says
`timezone.state = UNVERIFIED`, and this audit does not change that.

## 9. Changed files

| Path | SHA-256 |
|---|---|
| `ایجنت/xauusd-guardian/tests/unit/test_dataset_integrity.py` (in the candidate snapshot; reviewable as the patch) | `0e8b65c6b9ca98dafbb9ec091e756bba494ebd1886c1ac0d03ddd9ed77942bc2` (patch) |
| `ایجنت/xauusd-guardian/reports/A3_DATASET_INTEGRITY_20261209.md` | see session log |
| `ایجنت/xauusd-guardian/TASK_REGISTRY.md` | see session log |

## 10. Blockers and next action

```
B-02 broker evidence | DST/session/commission/swap | G4, G6, G7 | A3 dataset work is done | owner supplies dated documents | on receipt
B-01 inspection      | no independent inspector | acceptance of everything | all engineering | owner assigns | on assignment
B-03 pine source     | file absent | A4/A5 | everything else | owner places the .pine | on receipt
B-04 main CI         | red, logs need a token | T-013 | everything else | read-only token | when available
```

**Next actionable:** A6 — build the reproducibility harness for a reference backtest that is
*explicitly marked non-authoritative* while `B-02` is open: fixed seeds, a manifest writer, and a test
that the same inputs produce byte-identical output hashes. That is framework work, not a performance
claim.
