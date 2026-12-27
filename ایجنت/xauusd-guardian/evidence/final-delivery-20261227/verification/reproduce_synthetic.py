"""Reproduce the committed synthetic end-to-end and timing evidence.

Run from the repository root:
  python "ایجنت/xauusd-guardian/evidence/final-delivery-20261227/verification/reproduce_synthetic.py" \
    --output-dir "ایجنت/xauusd-guardian/evidence/final-delivery-20261227/verification"

This uses only the committed synthetic fixture and a provisional cost profile.
It does not connect to a broker or submit an order.
"""

from __future__ import annotations

import argparse
import hashlib
import json
try:
    import resource
except ImportError:  # Windows has no resource module; RSS is then NOT_RUN.
    resource = None
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))

from xauusd_research.cli import run_pipeline  # noqa: E402
from xauusd_research.schema import load_candles  # noqa: E402

FIXTURE = ROOT / "tests/fixtures/synthetic_500.csv"
PROFILE = ROOT / "config/scenario_s3.json"
STRATEGY = "ma_5_20"
TREND_WINDOW = 20
ITERATIONS = 20


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_once(mode: str, out: Path) -> tuple[dict, dict[str, bytes]]:
    code, payload = run_pipeline(
        str(FIXTURE), str(out), STRATEGY, mode=mode,
        broker_profile=str(PROFILE), trend_window=TREND_WINDOW,
    )
    if code != 0 or payload.get("status") != "OK":
        raise RuntimeError(f"{mode} pipeline failed: {code} {payload}")
    artifacts = {
        name: (out / name).read_bytes()
        for name in ("trades.csv", "summary.json", "manifest.json")
    }
    summary = json.loads(artifacts["summary.json"])
    return {"payload": payload, "summary": summary}, artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args()
    if not FIXTURE.is_file() or not PROFILE.is_file():
        raise SystemExit("Run from the repository root with the committed fixture and profile")
    implementation_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
    ).strip()
    fixture_sha = sha256(FIXTURE)
    fixture_rows = len(load_candles(FIXTURE))

    mode_results = {}
    mode_artifacts = {}
    for mode in ("memory", "stream"):
        with tempfile.TemporaryDirectory() as tmp:
            first, artifacts = run_once(mode, Path(tmp) / "first")
        mode_results[mode] = first
        mode_artifacts[mode] = artifacts
        timings = []
        for _ in range(ITERATIONS):
            with tempfile.TemporaryDirectory() as tmp:
                started = time.perf_counter()
                run_once(mode, Path(tmp) / "run")
                timings.append(time.perf_counter() - started)
        mode_results[mode]["timings"] = timings

    memory = mode_results["memory"]
    stream = mode_results["stream"]
    metrics = memory["summary"]["metrics"]
    byte_identical = all(
        mode_artifacts["memory"][name] == mode_artifacts["stream"][name]
        for name in ("trades.csv", "summary.json")
    )
    if not byte_identical:
        raise RuntimeError("memory/stream artifacts differ")

    end_to_end = {
        "implementation_sha": implementation_sha,
        "fixture": "tests/fixtures/synthetic_500.csv",
        "fixture_sha256": fixture_sha,
        "fixture_rows": fixture_rows,
        "strategy": STRATEGY,
        "trend_window": TREND_WINDOW,
        "broker_profile": "config/scenario_s3.json",
        "modes": ["memory", "stream"],
        "trades": metrics["trades"],
        "metrics": metrics,
        "artifact_sha256": {
            name: hashlib.sha256(mode_artifacts["memory"][name]).hexdigest()
            for name in ("trades.csv", "summary.json")
        },
        "byte_identical": byte_identical,
        "strict_json": True,
        "note": "Synthetic fixture only; not real-market or profitability evidence.",
    }
    performance = {
        "implementation_sha": implementation_sha,
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "fixture": "tests/fixtures/synthetic_500.csv",
        "fixture_sha256": fixture_sha,
        "fixture_rows": fixture_rows,
        "trades_per_run": metrics["trades"],
        "iterations_per_mode": ITERATIONS,
        "results": {
            mode: {
                "iterations": ITERATIONS,
                "median_seconds": round(statistics.median(values), 6),
                "min_seconds": round(min(values), 6),
                "max_seconds": round(max(values), 6),
            }
            for mode, values in (
                (mode, mode_results[mode]["timings"])
                for mode in ("memory", "stream")
            )
        },
        "max_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss if resource else None,
        "scope": "Synthetic 500-row fixture; not a large-data benchmark.",
        "reproduction_command": (
            "python \"ایجنت/xauusd-guardian/evidence/final-delivery-20261227/"
            "verification/reproduce_synthetic.py\" --output-dir <evidence/verification>"
        ),
    }
    if args.output_dir is not None:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for name, payload in (("end_to_end.json", end_to_end), ("performance.json", performance)):
            (args.output_dir / name).write_text(
                json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                encoding="utf-8",
            )
    print(json.dumps({"end_to_end": end_to_end, "performance": performance}, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
