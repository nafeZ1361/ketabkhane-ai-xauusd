"""Disable only require_last_push_approval on ruleset 28492416.

Every other field is echoed from the live ruleset. The comparison is computed
from the saved files, with the single intended field normalised on both sides.
"""

from __future__ import annotations

import copy
import json
import pathlib
import subprocess
import sys

REPO = "nafeZ1361/ketabkhane-ai-xauusd"
RULESET_ID = "28492416"
OUT = pathlib.Path(sys.argv[1])


def gh(*args: str) -> bytes:
    return subprocess.run(["gh", *args], capture_output=True, check=True).stdout


def norm(d: dict) -> dict:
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


def pr_params(d: dict) -> dict:
    for rule in d["rules"]:
        if rule["type"] == "pull_request":
            return rule["parameters"]
    raise SystemExit("no pull_request rule")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    before_bytes = gh("api", f"repos/{REPO}/rulesets/{RULESET_ID}")
    (OUT / "ruleset-before.json").write_bytes(before_bytes)

    live = json.loads(before_bytes)
    body = norm(live)
    for rule in body["rules"]:
        if rule["type"] == "pull_request":
            rule["parameters"]["require_last_push_approval"] = False
    (OUT / "ruleset-request.json").write_text(
        json.dumps(body, indent=2, sort_keys=True), encoding="utf-8"
    )

    result = subprocess.run(
        ["gh", "api", "-X", "PUT", f"repos/{REPO}/rulesets/{RULESET_ID}",
         "--input", str(OUT / "ruleset-request.json")],
        capture_output=True,
    )
    print("put_exit", result.returncode)
    if result.returncode != 0:
        print(result.stderr.decode("utf-8", "replace")[:1200])
        return 1

    after_bytes = gh("api", f"repos/{REPO}/rulesets/{RULESET_ID}")
    (OUT / "ruleset-after.json").write_bytes(after_bytes)

    before = json.loads((OUT / "ruleset-before.json").read_text(encoding="utf-8"))
    after = json.loads((OUT / "ruleset-after.json").read_text(encoding="utf-8"))

    a, b = norm(before), norm(after)
    # Normalise the one intended difference on both sides, then compare.
    for rule in b["rules"]:
        if rule["type"] == "pull_request":
            rule["parameters"]["require_last_push_approval"] = pr_params(before)["require_last_push_approval"]

    report = {
        "ruleset": RULESET_ID,
        "last_push_approval_before": pr_params(before)["require_last_push_approval"],
        "last_push_approval_after": pr_params(after)["require_last_push_approval"],
        "approvals_before": pr_params(before)["required_approving_review_count"],
        "approvals_after": pr_params(after)["required_approving_review_count"],
        "all_other_fields_identical": a == b,
        "rule_types_before": [r["type"] for r in before["rules"]],
        "rule_types_after": [r["type"] for r in after["rules"]],
        "enforcement_before": before["enforcement"],
        "enforcement_after": after["enforcement"],
        "bypass_before": before["bypass_actors"],
        "bypass_after": after["bypass_actors"],
        "updated_at_before": before["updated_at"],
        "updated_at_after": after["updated_at"],
        "current_user_can_bypass": after.get("current_user_can_bypass"),
    }
    (OUT / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
