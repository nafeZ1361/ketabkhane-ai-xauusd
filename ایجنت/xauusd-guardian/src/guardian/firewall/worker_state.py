"""Atomic producer for the read-only Phase 7 worker-state contract."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path


class WorkerStateError(ValueError):
    """Invalid supervisor telemetry; never emit a partial state file."""


def write_worker_state(
    path: str | Path,
    *,
    pid: int,
    state: str,
    heartbeat_utc: datetime,
    restricted: bool,
    integrity_rid: int,
    ipc_authenticated: bool,
) -> dict[str, object]:
    if type(pid) is not int or pid <= 0:
        raise WorkerStateError("pid must be a positive integer")
    if state not in {"RUNNING", "STOPPED"}:
        raise WorkerStateError("state must be RUNNING or STOPPED")
    if type(restricted) is not bool or type(ipc_authenticated) is not bool:
        raise WorkerStateError("security flags must be booleans")
    if type(integrity_rid) is not int or integrity_rid < 0:
        raise WorkerStateError("integrity_rid must be a non-negative integer")
    if not isinstance(heartbeat_utc, datetime) or heartbeat_utc.tzinfo is None:
        raise WorkerStateError("heartbeat must be timezone-aware")
    if heartbeat_utc.utcoffset() is None:
        raise WorkerStateError("heartbeat must have a valid UTC offset")

    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, object] = {
        "schema_version": 1,
        "pid": pid,
        "state": state,
        "heartbeat_utc": heartbeat_utc.astimezone(timezone.utc).isoformat(),
        "restricted": restricted,
        "integrity_rid": integrity_rid,
        "ipc_authenticated": ipc_authenticated,
    }
    encoded = (json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    fd, temporary = tempfile.mkstemp(prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise
    return payload
