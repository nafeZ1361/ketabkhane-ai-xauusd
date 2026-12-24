"""Restore required_approving_review_count to 1 on ruleset 28492416.

Everything else is echoed back from the live ruleset so no other rule, condition
or bypass setting can drift. Writes before/after snapshots and a field diff.
"""

from __future__ import annotations

import copy
import json
import pathlib
import subprocess

REPO = "nafeZ1361/ketabkhane-ai-xauusd"
RULESET_ID = "28492416"
OUT = pathlib.Path(r"C:\GuardianP6")
EVIDENCE = pathlib.Path(
    r"C:\Users\icFixer.ir\Desktop\پروژه ایجنت\docs\audit\2026-12-02-phase6-ruleset-restore\evidence"
)


def gh(*args: str) -> bytes:
    return subprocess.run(["gh", *args], capture_output=True, check=True).stdout


def normalise(d: dict) -> dict:
    # deepcopy: callers mutate the pull_request parameters, and a shallow
    # view would mutate the "before" snapshot used for comparison.
    return copy.deepcopy(
        {
            "name": d["name"],
            "target": d["target"],
            "enforcement": d["enforcement"],
            "conditions": d["conditions"],
            "rules": d["rules"],
            "bypass_actors": d["bypass_actors"],
        }
    )


def approvals(d: dict) -> int:
    for rule in d["rules"]:
        if rule["type"] == "pull_request":
            return rule["parameters"]["required_approving_review_count"]
    raise SystemExit("no pull_request rule")


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    pre_bytes = gh("api", f"repos/{REPO}/rulesets/{RULESET_ID}")
    pre = json.loads(pre_bytes)
    (EVIDENCE / "ruleset-28492416-pre-restore.json").write_bytes(pre_bytes)

    body = normalise(pre)
    for rule in body["rules"]:
        if rule["type"] == "pull_request":
            rule["parameters"]["required_approving_review_count"] = 1

    payload = OUT / "ruleset-restore-put.json"
    payload.write_text(json.dumps(body, indent=2, sort_keys=True), encoding="utf-8")
    (EVIDENCE / "ruleset-28492416-restore-request.json").write_bytes(
        payload.read_bytes()
    )

    result = subprocess.run(
        ["gh", "api", "-X", "PUT", f"repos/{REPO}/rulesets/{RULESET_ID}",
         "--input", str(payload)],
        capture_output=True,
    )
    print("put_exit", result.returncode)
    if result.returncode != 0:
        print(result.stderr.decode("utf-8", "replace")[:1000])
        return 1

    post_bytes = gh("api", f"repos/{REPO}/rulesets/{RULESET_ID}")
    post = json.loads(post_bytes)
    (EVIDENCE / "ruleset-28492416-post-restore.json").write_bytes(post_bytes)

    a, b = normalise(pre), normalise(post)
    print("approvals_before", approvals(pre), "approvals_after", approvals(post))
    print("all_other_fields_identical", a == b)

    # Compare against the original pre-change snapshot from 2026-12-01.
    original = json.loads(
        (OUT / "ruleset-before.json").read_text(encoding="utf-8")
    )
    print(
        "matches_original_2026_12_01",
        normalise(original) == b,
        "approvals",
        approvals(original),
        "->",
        approvals(post),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
