"""Set required_approving_review_count to 0 on ruleset 28492416.

Every other field is echoed from the live ruleset. The comparison is computed
from the files on disk, not from in-memory objects, so the reported "before"
cannot be contaminated by the request body.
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


def count(d: dict) -> int:
    for rule in d["rules"]:
        if rule["type"] == "pull_request":
            return rule["parameters"]["required_approving_review_count"]
    raise SystemExit("no pull_request rule")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    before_bytes = gh("api", f"repos/{REPO}/rulesets/{RULESET_ID}")
    (OUT / "ruleset-before.json").write_bytes(before_bytes)

    live = json.loads(before_bytes)
    body = norm(live)
    for rule in body["rules"]:
        if rule["type"] == "pull_request":
            rule["parameters"]["required_approving_review_count"] = 0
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
            rule["parameters"]["required_approving_review_count"] = count(before)
    identical = a == b

    report = {
        "ruleset": RULESET_ID,
        "approvals_before": count(before),
        "approvals_after": count(after),
        "all_other_fields_identical": identical,
        "enforcement_before": before["enforcement"],
        "enforcement_after": after["enforcement"],
        "bypass_before": before["bypass_actors"],
        "bypass_after": after["bypass_actors"],
        "rule_types_before": [r["type"] for r in before["rules"]],
        "rule_types_after": [r["type"] for r in after["rules"]],
        "updated_at_before": before["updated_at"],
        "updated_at_after": after["updated_at"],
        "current_user_can_bypass": after.get("current_user_can_bypass"),
    }
    (OUT / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
