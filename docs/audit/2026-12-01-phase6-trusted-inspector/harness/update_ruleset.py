"""Change only required_approving_review_count on ruleset 28492416.

Everything else is echoed back verbatim from the live ruleset so no other rule,
condition or bypass setting can drift.
"""

from __future__ import annotations

import json
import pathlib
import subprocess

REPO = "nafeZ1361/ketabkhane-ai-xauusd"
RULESET_ID = "28492416"
OUT = pathlib.Path(r"C:\GuardianP6")


def gh(*args: str) -> bytes:
    return subprocess.run(["gh", *args], capture_output=True, check=True).stdout


def main() -> int:
    live = json.loads(gh("api", f"repos/{REPO}/rulesets/{RULESET_ID}"))
    (OUT / "ruleset-live.json").write_bytes(
        json.dumps(live, indent=2, sort_keys=True).encode("utf-8")
    )

    body = {
        "name": live["name"],
        "target": live["target"],
        "enforcement": live["enforcement"],
        "conditions": live["conditions"],
        "rules": live["rules"],
        "bypass_actors": live["bypass_actors"],
    }
    for rule in body["rules"]:
        if rule["type"] == "pull_request":
            rule["parameters"]["required_approving_review_count"] = 0

    payload = OUT / "ruleset-put.json"
    payload.write_text(json.dumps(body, indent=2, sort_keys=True), encoding="utf-8")

    result = subprocess.run(
        ["gh", "api", "-X", "PUT", f"repos/{REPO}/rulesets/{RULESET_ID}", "--input", str(payload)],
        capture_output=True,
    )
    print("put_exit", result.returncode)
    print(result.stdout.decode("utf-8", "replace")[:800])
    print(result.stderr.decode("utf-8", "replace")[:800])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
