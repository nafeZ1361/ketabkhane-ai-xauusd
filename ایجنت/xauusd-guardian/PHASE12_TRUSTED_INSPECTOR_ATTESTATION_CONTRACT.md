# Phase 12 — Trusted Inspector Attestation Contract

Status: DESIGN BASELINE ONLY · NOT IMPLEMENTED · NOT AN EXECUTION AUTHORIZATION

## Purpose

The local Phase 12 gate currently returns `False` from `inspector_pass()`. This is intentional. The independent Inspector workflow can report a PASS for an exact candidate, but the repository-local gate does not consume a cryptographically verified proof of that run. A candidate-controlled JSON verdict, even when it names the expected commit SHA, is not proof of who ran the workflow or whether the report was altered.

This contract defines the minimum evidence required before implementing a positive Inspector path. Until every requirement below is met, `INSPECTOR_PASS_MISSING` must remain a blocker.

## Trust boundaries

1. **Candidate source** — untrusted input. It may contain arbitrary reports, manifests, workflow files, and self-asserted identities.
2. **Pinned Inspector harness** — independently maintained at a commit different from the candidate. The workflow must prove the checked-out harness SHA and its script/lock digests.
3. **GitHub-hosted runner identity** — trusted only when the attestation verifier establishes the expected repository, workflow path/ref, event, and run identity from signed provenance. A report field is not an identity claim.
4. **Owner authorization** — separate from Inspector provenance. A successful Inspector attestation never proves owner identity, consent, A-04, risk-policy approval, or permission to access account data or trade.

## Required attested subject

The trusted workflow must attest a runner-owned, immutable evidence bundle containing at least:

- the exact 40-character candidate commit SHA and Guardian subtree tree SHA;
- the Inspector harness commit SHA and SHA-256 digests of the harness script and dependency lock;
- the final Inspector JSON and Markdown report digests;
- report verdict, independence state, acceptance eligibility, and complete check summary;
- the workflow run ID, attempt number, event name, repository identity, workflow path/ref, and completion conclusion;
- a manifest binding every evidence file by relative path, byte length, and SHA-256.

The bundle must be finalized only after the Inspector child process has exited, detached processes have been terminated, scratch write access has been revoked, and runner-owned copies have been made. Candidate-writable scratch files must never be attested as final evidence.

## Verification requirements

A trusted verifier, running outside candidate-controlled code, must verify the signed provenance and enforce all of the following:

- exact repository owner/name and repository identity;
- exact allowlisted workflow path and protected workflow ref;
- allowed trigger event and successful completed run;
- expected pinned Inspector harness identity;
- attested subject digest equals the downloaded evidence bundle digest;
- report target SHA equals the exact candidate SHA being evaluated;
- Guardian subtree tree SHA matches that candidate;
- verdict is exactly `PASS`, independence exactly `ESTABLISHED`, and all mandatory checks are true;
- attestation and report are within the allowed freshness window;
- run ID + attempt + subject digest have not already been consumed (anti-replay);
- no duplicate, missing, ambiguous, or unrecognized evidence files exist.

The verifier must fail closed on missing network/provenance data, malformed signatures, unavailable trust roots, unknown workflow identity, stale runs, replay, or any mismatch. Do not treat a successful CI check, artifact upload, SHA-256 sidecar, workflow output, or candidate-local JSON as an attestation.

## Gate integration rules

- Keep `inspector_pass(root)` fail-closed until a real verifier is implemented and adversarially tested.
- Do not use a candidate-provided boolean, environment variable, report field, or manifest field as the trust decision.
- The verifier must receive the expected candidate SHA from trusted runner context, not from the report being verified.
- Keep owner-authenticity verification independent; do not set `OWNER_AUTHENTICITY_VERIFIER_CONFIGURED` as part of this work.
- A verified Inspector result means only `ELIGIBLE_FOR_OWNER_REVIEW`; it never grants A-04, risk authorization, DEMO execution, order submission, or LIVE capability.
- Any future positive-path implementation requires separate tests for valid signature, wrong repository, wrong workflow/ref/event, wrong candidate SHA, altered report, altered bundle, expired provenance, replayed run, missing evidence, and verifier outage.
- The final gate must be tested with both genuine signed evidence and forged lookalikes. Tests must demonstrate that every negative case remains blocked.

## Current evidence and decision

At the reviewed base commit `56a9cb6f8fd9e2b1e57da70e4b6adaf4578a6c25`:

- `scripts/phase12_gate.py::inspector_pass()` unconditionally returns `False`.
- The independent Inspector workflow checks the exact target SHA and uploads reports, but does not publish a signed provenance attestation for the final evidence bundle.
- The PR description explicitly says the local gate does not consume a trusted-run attestation.
- Therefore the correct current verdict is `BLOCKED`, not PASS.

This document is a design baseline and does not change runtime behaviour or authorization.
