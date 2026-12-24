# T-015 — APPROVAL SCHEMA AND READ-ONLY VALIDATOR

Date: 2026-12-09 · `2026-12-09T18:58:13Z` / `22:28+03:30` (Asia/Tehran) · HEAD `fa642b7` (unchanged)
No commit, push, merge, rebase, branch switch. **No approval record was modified** (hashes below).

## 1. The authoritative contract, and what it is not

| Source | What it contributes |
|---|---|
| `scripts/record_approval.py` (implementation) | the **written** contract: the exact 10 fields the writer emits and the hash formula |
| `approvals/README.md` | chain semantics (`prev_sha256` → `record_sha256`), append-only rule, and the explicit warning that a hash chain is **not** a signature |
| six existing records `A-01 … A-08` | empirical confirmation: all six carry exactly the same 10 keys |
| the owner directive's approval protocol | the **authorization** profile: 12 fields a record must carry before it may authorize a protected action |

These are two different contracts, and conflating them is how a project talks itself into thinking it
has approvals it does not have. The schema therefore models both, as two tiers.

**Nothing was invented.** Tier 1 comes from the writer and the records. Tier 2 is quoted from the
directive, not from this repository's history.

## 2. Artifacts

| Path | Bytes | SHA-256 |
|---|---|---|
| `approvals/APPROVAL_RECORD.schema.json` | 3530 | `9b5ece69ac73f94e1740bc3a108a57580ae1fd791113c7724b7796e426df80f7` |
| `scripts/validate_approvals.py` | 9402 | `d49c126f622f51ab8b1ad7abb7b23733b1ce697bd2163b5e50e5b806b03602e0` |
| `tests/unit/test_validate_approvals.py` | 5751 | `bf6ee9dc4630ad02d43e68b65e97b7b182c3eaf234f4e9169e339c6c898ed887` |

Schema dialect: `https://json-schema.org/draft/2020-12/schema`.
The validator implements a deliberately small subset (`type`, `required`, `properties`, `pattern`,
`minLength`, `enum`, `format: date-time`, `additionalProperties: false`) with the **standard library
only**, because `jsonschema` is not installed and installing a package is not authorized. The subset
is stated here rather than implied: a keyword the schema uses but the validator ignores would be a
silent hole, so the schema uses only the implemented subset.

## 3. The two tiers, and why the split matters

**Tier 1 (required, enforced as schema):** `approval_id, action, scope, phase, granted_utc,
approver, expires, note, prev_sha256, record_sha256`.

**Tier 2 (`x-authorization-required`, reported not enforced):** `owner_identity,
authentication_method, repository, branch, commit_sha, allowed_actions, prohibited_actions,
issued_at, expires_at, evidence_link, signature_or_verification_reference, revocation_status`.

A tier-1 record proves its body was not edited after writing. It authorizes nothing. Reporting a
tier-2 gap as a "schema violation" would be false — the JSON is well formed; the *evidence* is
missing. Reporting it as nothing at all would be worse.

## 4. Results on the real records

Command: `python scripts/validate_approvals.py` (Python 3.11.8, project venv).

```
records       : 6 checked, 6 structurally valid, 0 invalid
hash chain    : intact
authorization : 6 record(s) lack the authorization profile
exit          : 0
```

| Record | Schema errors | `record_sha256` | `prev_sha256` | Missing for authorization |
|---|---|---|---|---|
| `approvals/A-01.json` | 0 | match | ok | all 12 |
| `approvals/A-02.json` | 0 | match | ok | all 12 |
| `approvals/A-03.json` | 0 | match | ok | all 12 |
| `approvals/A-06.json` | 0 | match | ok | all 12 |
| `approvals/A-07.json` | 0 | match | ok | all 12 |
| `approvals/A-08.json` | 0 | match | ok | all 12 |

So: **zero malformed records, zero broken chain links, and zero records that could authorize a
protected action.** The chain is honest; the authority it carries is limited, exactly as
`approvals/README.md` already warned.

`--strict-authorization` returns exit 1 on this directory; the default returns 0. Both are asserted
in the tests, so the distinction cannot silently collapse.

### Record hashes before and after every run (read-only proof)

```
A-01 2aa3528cd478b6f387f94357eab5cc29fad9f9b5faa25a4b1ad9900ffc3f7674
A-02 020352bdb8d27df2a1af00205b38a06d5b48052139fe1dadf43cff3b796675ad
A-03 7d00400e630dbc8877189f97a28bd70d965d2fdbb5d1dd8c71ba6dffecd7aaef
A-06 37059a17fe0cbf3501df6150bfe497d8c4d6beb821c3e96b0db37acd1118b934
A-07 06d4682fbf9f9fa167b88fca55da448b17fc7a4f3f6e509adb1582a652d8da35
A-08 9bde3bff6f700393ede1822dcc1149a0f402ade8e0cf342927050a587b7d9106
```

Identical before and after (`records_unchanged=True`), and `test_all_existing_records_validate_and_stay_untouched`
asserts it on every run.

## 5. Tests

Command: `python -m pytest tests/unit/test_validate_approvals.py --tb=short -p no:cacheprovider`
Result: **12 passed**, 0 failed, 0 skipped, 4.98 s, exit 0.

| Test | Asserts |
|---|---|
| `test_valid_record_passes` | a conforming record yields 0 errors, intact chain, and a reported authorization gap |
| `test_missing_required_field_is_reported` | `record.scope: required field is missing` |
| `test_wrong_type_is_reported` | `record.action: expected string, got integer` |
| `test_invalid_enum_is_reported` | `MAYBE` rejected against the status enum |
| `test_additional_property_is_reported` | `additional property not allowed` |
| `test_tampered_record_fails_the_hash_check` | editing `action` after writing flips `hash_ok` to False |
| `test_broken_chain_is_reported` | a wrong `prev_sha256` sets `chain_intact=False` |
| `test_all_existing_records_validate_and_stay_untouched` | 6/6 valid, bytes unchanged, chain intact |
| `test_output_is_deterministic` | two `--json` runs are byte-identical |
| `test_exit_code_is_one_when_a_record_is_invalid` | invalid → exit 1 |
| `test_strict_authorization_flips_the_exit_code_on_real_records` | 0 without the flag, 1 with it |
| `test_missing_directory_is_a_usage_error` | exit 2 |

Independent tamper check outside pytest: a copy of `A-01` with `scope` edited produced
`1 checked, 0 structurally valid, 1 invalid`, `record_sha256 : MISMATCH`, exit 1.

## 6. The four states, kept separate (§3.6)

| State | Result |
|---|---|
| **Implementation** | **COMPLETE** — schema + validator + 12 tests, deterministic, read-only, non-zero exit on invalid |
| **Record compliance** | 6/6 structurally valid, chain intact — **compliant with tier 1 only** |
| **External evidence** | **ABSENT** — all six records lack all twelve authorization fields; no signature, no repository/branch/commit binding, no expiry |
| **Independent acceptance** | **NOT_RUN** — this session wrote and tested its own validator |

T-015 closes as an **implementation** task. It does not mean any approval exists, and it does not
mean any approval was granted. The owner action required is unchanged: re-issue approvals against
the tier-2 profile, or accept in writing that the existing chain is evidence of intent only.

## 7. Blockers

```
B-01 | no eligible independent inspector | acceptance of T-015 and T-012 | all engineering | owner assigns | on assignment
B-05 | approval records lack the authorization profile | any protected action | all engineering | owner re-issues approvals | on new records
B-02 | broker DST / commission / swap evidence | T-006–T-008 | engine + governance | owner supplies | on receipt
B-03 | Pine v5 source absent | Pine conversion | everything else | owner places file | on receipt
B-04 | main red, 12 consecutive drift-check failures | T-013 | everything else | read-only token | when available
```
