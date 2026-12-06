"""Check GitHub check-runs for one exact SHA (read-only, requires gh auth)."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default="nafeZ1361/ketabkhane-ai-xauusd")
    parser.add_argument("--sha", required=True)
    args = parser.parse_args()
    gh = shutil.which("gh")
    if not gh:
        print(json.dumps({"status": "BLOCKED", "error": "gh not found"}))
        return 2
    proc = subprocess.run(
        [gh, "api", f"repos/{args.repo}/commits/{args.sha}/check-runs", "--jq", "{total: .total_count, runs: [.check_runs[] | {name, status, conclusion}]}"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(json.dumps({"status": "BLOCKED", "error": proc.stderr.strip()}))
        return 2
    data = json.loads(proc.stdout)
    bad = [r for r in data["runs"] if r["conclusion"] not in ("success", "skipped", None)]
    print(json.dumps({"sha": args.sha, "total": data["total"], "failing": bad}, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
