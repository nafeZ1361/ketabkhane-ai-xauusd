# ATTESTATION_TEST_MATRIX — Stage 4

| Negative case (§8) | Expected | Status |
|---|---|---|
| Wrong repository / workflow path-ref / invalid event | fail-closed | NOT_RUN |
| Wrong harness SHA / candidate SHA / Guardian tree SHA | fail-closed | NOT_RUN |
| Tampered report / package / duplicate evidence | fail-closed | NOT_RUN |
| Replay run / attempt mismatch | fail-closed | NOT_RUN |
| Verifier/network outage; missing trust root | fail-closed | NOT_RUN (by-design False) |
| Fake inspector | fail-closed | NOT_RUN |
| Candidate writes harness/report | denied + detected | NOT_RUN |
| Kill during finalization | no partial PASS | NOT_RUN |

Reason for all NOT_RUN: candidate source + Windows trusted runner unavailable under current authority/runtime. No case is claimed PASS.
