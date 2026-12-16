# Phase 12 Trusted Attestation: implementation boundary

Status: **CONTRACT TESTS ONLY / NOT A CRYPTOGRAPHIC VERIFIER / PHASE 12 REMAINS BLOCKED**

This change introduces a strict validator for claims returned by a separately
trusted GitHub attestation verifier. It does not parse DSSE, verify Sigstore
bundles, validate a Fulcio certificate, or query GitHub's attestation service.
A caller-controlled JSON file is not trusted input.

## Required trusted verification chain

1. Freeze the exact candidate commit and Guardian tree SHA.
2. Run the independent inspector from its separately pinned harness.
3. Produce an attested subject digest from the inspector evidence package.
4. Verify the attestation cryptographically using GitHub's trusted verifier,
   requiring repository, workflow path, predicate type, source commit, and
   subject digest to match the frozen candidate and evidence.
5. Extract run ID, attempt, event, conclusion, and inspector verdict from the
   authenticated workflow/run and attested subject, not from candidate files.
6. Pass only verifier-normalized claims to
   `validate_verified_attestation`.
7. Keep Phase 12 BLOCKED unless the full cryptographic verification chain is
   configured and the approval, risk, account-data, boundary, and manifest
   gates independently pass.

## Security properties of this contract

- Candidate-supplied verdicts cannot set `cryptographically_verified` unless
  the trusted caller is already enforcing the verification chain above.
- Repository and workflow identity are exact-match allowlisted.
- Commit and Guardian tree are bound to independently expected SHAs.
- Run ID and attempt are bound to independently expected values to prevent
  replay across runs/attempts.
- Only successful `workflow_dispatch` or `pull_request` inspector runs qualify.
- A PASS only means eligible for owner review. It is not owner approval,
  account-data authorization, DEMO execution permission, or LIVE permission.

## Explicit non-claims

No signature verification is implemented by this module. No GitHub workflow
has been changed to mint attestations. No gate has been changed to consume this
contract. No MT5 connection, account read, order construction, order check,
order submission, or trade has occurred.

The next implementation step is the trusted GitHub workflow and verifier
integration, followed by adversarial integration tests on GitHub Actions.
