# A2.5 experiment-ledger integrity — 2026-12-11

## Scope

This change is independent of unavailable market data. It adds verification for
the JSONL experiment ledger and uses only temporary synthetic records.

## Pre-registered acceptance criteria

`DEC-2026-034` froze these criteria before implementation:

1. payload or record-hash tampering must fail verification;
2. tail deletion must fail when an externally persisted count or tail-hash
   anchor is supplied;
3. append must refuse a corrupted chain;
4. the tests must use no market data.

## Implementation

- `validation.ledger.verify()` verifies every `prev_hash` and recomputed
  `record_hash`, and accepts optional `expected_count` / `expected_tail_hash`
  anchors.
- `LedgerIntegrityError` identifies malformed JSON, malformed records, broken
  predecessor links, invalid hashes, and anchor mismatches.
- `append()` verifies the existing chain before it appends a record.

Tail deletion is not detectable from an unanchored hash chain; the explicit
anchors are required rather than silently over-claiming that property.

## Evidence

| Command | Result |
|---|---|
| `PYTHONPATH=src python -m unittest tests.test_ledger tests.test_a4_pipeline -v` | 6 passed, exit 0 |
| `PYTHONPATH=src python -m unittest discover -s tests -v` | 133 passed, exit 0 |
| `python scripts/check_encoding.py` | `files with mojibake: 0`, exit 0 |
| `python -m compileall -q validation tests` | exit 0 |

## Verdict

`PASS` for the scoped synthetic ledger-integrity deliverable. A2.5 as a whole
remains `IN_PROGRESS`: PSR, DSR, PBO, bootstrap metrics and independent
inspection have not been completed by this change.
