"""Authenticated heartbeat and state publication for the restricted worker."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from guardian.firewall.ipc import recv_frame, send_frame
from guardian.firewall.launcher import WorkerHandle
from guardian.firewall.worker_state import write_worker_state


class WorkerSupervisorError(RuntimeError):
    """The worker did not prove an authenticated, no-execution heartbeat."""


def publish_worker_state(
    handle: WorkerHandle, path: str | Path, *, state: str = "RUNNING"
) -> dict[str, object]:
    if type(handle) is not WorkerHandle:
        raise WorkerSupervisorError("invalid worker handle")
    if handle.worker_pid <= 0 or handle.integrity_rid < 0:
        raise WorkerSupervisorError("verified worker identity is unavailable")
    return write_worker_state(
        path,
        pid=handle.worker_pid,
        state=state,
        heartbeat_utc=datetime.now(timezone.utc),
        restricted=True,
        integrity_rid=handle.integrity_rid,
        ipc_authenticated=True,
    )


def send_authenticated_heartbeat(handle: WorkerHandle) -> None:
    if type(handle) is not WorkerHandle:
        raise WorkerSupervisorError("invalid worker handle")
    try:
        send_frame(handle.socket, handle.session.encode({"type": "heartbeat"}))
        response = handle.session.decode(recv_frame(handle.socket))
    except Exception as exc:
        raise WorkerSupervisorError("authenticated heartbeat exchange failed") from exc
    if response != {
        "type": "denied",
        "reason_code": "F4_WORKER_NO_EXECUTION_CAPABILITY",
    }:
        raise WorkerSupervisorError("worker heartbeat response violated no-execution contract")
