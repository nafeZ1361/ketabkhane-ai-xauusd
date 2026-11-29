import json

import pytest

from scripts import worker_supervisor as supervisor_cli

from guardian.firewall.launcher import WorkerHandle
import guardian.firewall.supervisor as supervisor_module
from guardian.firewall.ipc import AuthenticatedSession
from guardian.firewall.supervisor import (
    WorkerSupervisorError,
    publish_worker_state,
    send_authenticated_heartbeat,
)


def _handle():
    return WorkerHandle(
        process=object(),
        session=AuthenticatedSession(b"k" * 32, b"n" * 16),
        socket=object(),
        pid=900,
        worker_pid=901,
        integrity_rid=8192,
    )


def _install_fake_exchange(monkeypatch, response):
    peer = AuthenticatedSession(b"k" * 32, b"n" * 16)
    received = []

    def fake_send(_sock, frame):
        received.append(peer.decode(frame[4:]))

    def fake_recv(_sock):
        return peer.encode(response)[4:]

    monkeypatch.setattr(supervisor_module, "send_frame", fake_send)
    monkeypatch.setattr(supervisor_module, "recv_frame", fake_recv)
    return received


def test_authenticated_heartbeat_requires_worker_no_execution_ack(monkeypatch):
    handle = _handle()
    received = _install_fake_exchange(monkeypatch, {
        "type": "denied",
        "reason_code": "F4_WORKER_NO_EXECUTION_CAPABILITY",
    })
    send_authenticated_heartbeat(handle)
    assert received == [{"type": "heartbeat"}]


def test_heartbeat_rejects_unexpected_worker_response(monkeypatch):
    handle = _handle()
    received = _install_fake_exchange(monkeypatch, {"type": "executed"})
    with pytest.raises(WorkerSupervisorError, match="no-execution contract"):
        send_authenticated_heartbeat(handle)
    assert received == [{"type": "heartbeat"}]


def test_supervisor_publishes_verified_worker_pid_not_launcher_pid(tmp_path):
    handle = _handle()
    path = tmp_path / "worker-state.json"
    payload = publish_worker_state(handle, path)
    persisted = json.loads(path.read_text(encoding="utf-8"))
    assert payload == persisted
    assert persisted["pid"] == 901
    assert persisted["pid"] != handle.pid
    assert persisted["integrity_rid"] == 8192
    assert persisted["restricted"] is True
    assert persisted["ipc_authenticated"] is True

def test_supervisor_authenticates_before_publishing_running_state(monkeypatch, tmp_path):
    events = []

    class FakeLauncher:
        def start(self):
            events.append("start")
            return object()

        def shutdown(self, handle):
            events.append("shutdown")

    def heartbeat(handle):
        events.append("heartbeat")

    def publish(handle, path, *, state="RUNNING"):
        events.append("publish:" + state)

    def interrupt_sleep(_seconds):
        events.append("sleep")
        raise KeyboardInterrupt

    monkeypatch.setattr(supervisor_cli, "RestrictedWorkerLauncher", FakeLauncher)
    monkeypatch.setattr(supervisor_cli, "send_authenticated_heartbeat", heartbeat)
    monkeypatch.setattr(supervisor_cli, "publish_worker_state", publish)
    monkeypatch.setattr(supervisor_cli.time, "sleep", interrupt_sleep)
    monkeypatch.setattr(supervisor_cli.sys, "platform", "win32")

    result = supervisor_cli.main(["--state", str(tmp_path / "worker-state.json")])

    assert result == 0
    assert events == [
        "start", "heartbeat", "publish:RUNNING",
        "heartbeat", "publish:RUNNING", "sleep",
        "shutdown", "publish:STOPPED",
    ]

