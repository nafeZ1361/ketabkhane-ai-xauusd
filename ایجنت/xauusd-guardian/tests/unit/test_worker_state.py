import json
from datetime import datetime, timedelta, timezone

import pytest

from guardian.firewall.worker_state import WorkerStateError, write_worker_state


NOW = datetime(2026, 11, 29, 17, 30, tzinfo=timezone.utc)


def _write(path, **overrides):
    values = {
        "pid": 1234,
        "state": "RUNNING",
        "heartbeat_utc": NOW,
        "restricted": True,
        "integrity_rid": 8192,
        "ipc_authenticated": True,
    }
    values.update(overrides)
    return write_worker_state(path, **values)


def test_worker_state_is_exact_schema_and_normalized_to_utc(tmp_path):
    path = tmp_path / "state" / "worker.json"
    payload = _write(path, heartbeat_utc=NOW.astimezone(timezone(timedelta(hours=4))))
    persisted = json.loads(path.read_text(encoding="utf-8"))
    assert set(persisted) == {
        "schema_version", "pid", "state", "heartbeat_utc",
        "restricted", "integrity_rid", "ipc_authenticated",
    }
    assert persisted == payload
    assert persisted["schema_version"] == 1
    assert persisted["heartbeat_utc"] == NOW.isoformat()


@pytest.mark.parametrize("overrides", [
    {"pid": True},
    {"pid": 0},
    {"integrity_rid": -1},
    {"integrity_rid": True},
    {"restricted": 1},
    {"ipc_authenticated": "true"},
    {"state": "UNKNOWN"},
    {"heartbeat_utc": datetime(2026, 11, 29, 17, 30)},
])
def test_invalid_worker_state_is_rejected_without_output(tmp_path, overrides):
    path = tmp_path / "worker.json"
    with pytest.raises(WorkerStateError):
        _write(path, **overrides)
    assert not path.exists()


def test_worker_state_replace_failure_preserves_previous_file(tmp_path, monkeypatch):
    path = tmp_path / "worker.json"
    path.write_text('{"previous":true}', encoding="utf-8")

    def fail_replace(*args, **kwargs):
        raise OSError("atomic replace failed")

    monkeypatch.setattr("guardian.firewall.worker_state.os.replace", fail_replace)
    with pytest.raises(OSError, match="atomic replace failed"):
        _write(path)
    assert json.loads(path.read_text(encoding="utf-8")) == {"previous": True}
    assert list(tmp_path.glob(".worker.json.*.tmp")) == []


def test_stopped_state_is_persisted_explicitly(tmp_path):
    path = tmp_path / "worker.json"
    payload = _write(path, state="STOPPED")
    assert payload["state"] == "STOPPED"
    assert json.loads(path.read_text(encoding="utf-8"))["state"] == "STOPPED"
