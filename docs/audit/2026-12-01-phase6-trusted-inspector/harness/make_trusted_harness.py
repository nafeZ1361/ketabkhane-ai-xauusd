"""Derive the trusted-branch harness from the reviewed PR #20 harness.

Only the trust-anchor reporting block is changed. Every technical check
(tests, compileall, mutation probes, manifest and archive digests) is copied
verbatim so the trusted source performs exactly the reviewed work.
"""

from __future__ import annotations

import pathlib

SOURCE = pathlib.Path(r"C:\GuardianP6\p6_inspector_a3b.py")
DEST = pathlib.Path(
    r"C:\GuardianP6\trusted-wt\.github\scripts\guardian_phase6_trusted_inspector.py"
)

OLD = (
    '        report["harness_pin_trust"] = "SELF_ASSERTED_SAME_PR_NOT_A_SECURITY_BOUNDARY"\n'
    '        report["trusted_workflow_source"] = "UNPROTECTED_PR_HEAD_NOT_VERIFIED"\n'
    '        report["trusted_workflow_source_verified"] = False\n'
)

NEW = (
    '        trusted_ref = (\n'
    '            "nafeZ1361/ketabkhane-ai-xauusd/.github/workflows/"\n'
    '            "guardian-phase6-trusted-inspector.yml@refs/heads/inspector/trusted-20261201"\n'
    '        )\n'
    '        report["trusted_workflow_ref_expected"] = trusted_ref\n'
    '        report["trusted_workflow_ref_matched"] = report["workflow_ref"] == trusted_ref\n'
    '        report["harness_pin_trust"] = "PROTECTED_BRANCH_REF_PINNED"\n'
    '        report["trusted_workflow_source"] = (\n'
    '            "PROTECTED_REF_MATCHED"\n'
    '            if report["workflow_ref"] == trusted_ref\n'
    '            else "UNVERIFIED_WORKFLOW_REF"\n'
    '        )\n'
    '        # A ref match proves which workflow file executed; it does not by\n'
    '        # itself prove the branch rules were enforced. Protection is\n'
    '        # evidenced out of band by the ruleset record cited with this report.\n'
    '        report["trusted_workflow_source_verified"] = (\n'
    '            report["workflow_ref"] == trusted_ref\n'
    '        )\n'
    '        report["branch_protection_note"] = "OUT_OF_BAND_RULESET_RECORD_REQUIRED"\n'
)


def main() -> int:
    text = SOURCE.read_text(encoding="utf-8")
    count = text.count(OLD)
    if count != 1:
        raise SystemExit(f"anchor count {count} != 1")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(text.replace(OLD, NEW, 1), encoding="utf-8", newline="\n")
    print("written", DEST, DEST.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
