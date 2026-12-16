# Phase 12 Trusted Attestation: implementation boundary

Status: **CONTRACT TESTS PASS / CRYPTOGRAPHIC VERIFIER NOT INTEGRATED / GATE BLOCKED**

## Trusted verification design

A trusted consumer must use GitHub CLI `gh attestation verify` on the exact
evidence package, enforcing all of:
- `--repo nafeZ1361/ketabkhane-ai-xauusd`
- exact signer workflow path
  `github.com/nafeZ1361/ketabkhane-ai-xauusd/.github/workflows/guardian-phase12-independent-inspector.yml`
- predicate type `https://slsa.dev/provenance/v1`
- successful process exit and exactly one verified attestation
- SHA-256 subject digest equal to the downloaded evidence package
- authenticated certificate identity and verified transparency timestamp
- source commit, Guardian tree, run ID and attempt matched to independently
  obtained expected values.

GitHub CLI emits a JSON array with `attestation` and `verificationResult`.
The verified certificate and transparency timestamps carry cryptographically
authenticated values. Predicate metadata can be controlled by the originating
workflow and must not be treated as cryptographic proof. GitHub recommends a
trusted builder whose execution cannot be influenced by its caller.

## Required workflow trust boundary

The current inspector workflow has a pull-request trigger and lives in the same
repository as candidate code. It must not be allowed to attest its own
candidate-controlled workflow definition. Before minting attestations:
1. Remove the pull-request trigger from the attesting workflow.
2. Permit attestation only from an owner-dispatched run using the protected
   default-branch workflow definition.
3. Require an exact candidate commit SHA and freeze the Guardian tree SHA.
4. Package the final inspector reports and digest manifest into one immutable
   subject, then attest that package.
5. Verify the subject using the exact signer workflow identity above.
6. Prefer moving the signing job into a protected reusable trusted-builder
   workflow; do not infer independence from a PR-owned workflow.

## Contract module and tests

`scripts/phase12_attestation_contract.py` validates verifier-normalized claims
only. It does not verify DSSE/Sigstore signatures. It must only receive data
after the trusted GitHub CLI verification and certificate-policy checks.
Candidate-controlled JSON must never be allowed to assert
`cryptographically_verified=true`.

Local isolated pytest execution: **21 passed** for the contract tests. This is
not a full Guardian test run and not a GitHub Actions result.

## Explicit non-claims

- No cryptographic attestation has yet been minted or verified.
- No workflow trust-boundary change has yet been merged into the protected
  default branch.
- `inspector_pass()` remains fail-closed and Phase 12 remains BLOCKED.
- No owner approval, A-04 account-data authorization, risk-policy decision,
  DEMO execution permission, or LIVE permission is created.
- No MT5 connection, account read, order check, order construction, order
  submission, or trade has occurred.
