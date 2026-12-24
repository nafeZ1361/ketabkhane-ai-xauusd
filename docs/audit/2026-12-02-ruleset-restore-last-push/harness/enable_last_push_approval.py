"""Re-enable require_last_push_approval on ruleset 28492416, nothing else.

Reads the live ruleset, changes exactly one field, writes it back, reads it
again, and compares the two saved snapshots with only that field normalised.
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


def params(d: dict) -> dict:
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
            rule["parameters"]["require_last_push_approval"] = True
    (OUT / "ruleset-request.json").write_text(
        json.dumps(body, indent=2, sort_keys=True), encoding="utf-8"
    )

    result = subprocess.run(
        ["gh", "api", "-X", "PUT", f"repos/{REPO}/rulesets/{RULESET_ID}",
         "--input", str(OUT / "ruleset-request.json")],
        capture_output=True,
    )
    print("put_exit", result.returncode)
    print("put_response", result.stdout.decode("utf-8", "replace")[:400].replace("\n", " "))
    if result.returncode != 0:
        print("put_error", result.stderr.decode("utf-8", "replace")[:800])
        return 1

    after_bytes = gh("api", f"repos/{REPO}/rulesets/{RULESET_ID}")
    (OUT / "ruleset-after.json").write_bytes(after_bytes)

    before = json.loads((OUT / "ruleset-before.json").read_text(encoding="utf-8"))
    after = json.loads((OUT / "ruleset-after.json").read_text(encoding="utf-8"))

    a, b = norm(before), norm(after)
    for rule in b["rules"]:
        if rule["type"] == "pull_request":
            rule["parameters"]["require_last_push_approval"] = params(before)["require_last_push_approval"]

    report = {
        "ruleset": RULESET_ID,
        "require_last_push_approval_before": params(before)["require_last_push_approval"],
        "require_last_push_approval_after": params(after)["require_last_push_approval"],
        "required_approving_review_count_after": params(after)["required_approving_review_count"],
        "all_other_fields_identical": a == b,
        "rule_types": [r["type"] for r in after["rules"]],
        "enforcement": after["enforcement"],
        "bypass_actors": after["bypass_actors"],
        "current_user_can_bypass": after.get("current_user_can_bypass"),
        "updated_at_before": before["updated_at"],
        "updated_at_after": after["updated_at"],
    }
    (OUT / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
