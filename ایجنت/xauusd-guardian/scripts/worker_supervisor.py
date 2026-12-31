"""Run the restricted F4 worker and publish authenticated Phase 7 heartbeats.

This supervisor has no broker, account, or order capability. The worker's
bounded IPC contract permits 32 requests per process; it rotates workers after
31 heartbeat requests and uses the final request for an authenticated shutdown.
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.firewall.launcher import RestrictedWorkerLauncher, WorkerHandle  # noqa: E402
from guardian.firewall.supervisor import publish_worker_state, send_authenticated_heartbeat  # noqa: E402

WORKER_REQUEST_LIMIT = 32
HEARTBEATS_PER_WORKER = WORKER_REQUEST_LIMIT - 1

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the restricted Guardian worker and write read-only monitor state."
    )
    parser.add_argument("--state", type=Path, required=True,
                        help="Worker-state JSON path consumed by scripts/monitor.py")
    parser.add_argument("--heartbeat-interval-seconds", type=float, default=5.0)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    interval = args.heartbeat_interval_seconds
    if not math.isfinite(interval) or not 0.5 <= interval <= 60:
        print("heartbeat interval must be between 0.5 and 60 seconds", file=sys.stderr)
        return 2
    if sys.platform != "win32":
        print("restricted worker supervisor requires Windows", file=sys.stderr)
        return 2

    launcher = RestrictedWorkerLauncher()
    handle: WorkerHandle | None = None
    try:
        while True:
            handle = launcher.start()
            # Do not publish RUNNING/authenticated until the worker proves the
            # authenticated no-execution heartbeat contract at least once.
            send_authenticated_heartbeat(handle)
            publish_worker_state(handle, args.state)
            for _ in range(HEARTBEATS_PER_WORKER - 1):
                send_authenticated_heartbeat(handle)
                publish_worker_state(handle, args.state)
                time.sleep(interval)
            # The 32nd and final request is the authenticated shutdown.
            launcher.shutdown(handle)
            handle = None
    except KeyboardInterrupt:
        if handle is not None:
            try:
                launcher.shutdown(handle)
                publish_worker_state(handle, args.state, state="STOPPED")
            except Exception:
                return 2
        return 0
    except Exception as exc:
        if handle is not None:
            try:
                launcher.shutdown(handle)
                publish_worker_state(handle, args.state, state="STOPPED")
            except Exception:
                pass
        print(f"worker supervisor blocked: {type(exc).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
