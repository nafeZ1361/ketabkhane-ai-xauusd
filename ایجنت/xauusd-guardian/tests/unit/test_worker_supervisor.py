import json
import socket
import threading

import pytest

from scripts import worker_supervisor as supervisor_cli

from guardian.firewall.ipc import AuthenticatedSession, recv_frame, send_frame
from guardian.firewall.launcher import WorkerHandle
from guardian.firewall.supervisor import (
    WorkerSupervisorError,
    publish_worker_state,
    send_authenticated_heartbeat,
)


def _handle(left):
    return WorkerHandle(
        process=object(),
        session=AuthenticatedSession(b"k" * 32, b"n" * 16),
        socket=left,
        pid=900,
        worker_pid=901,
        integrity_rid=8192,
    )


def test_authenticated_heartbeat_requires_worker_no_execution_ack():
    left, right = socket.socketpair()
    handle = _handle(left)
    peer = AuthenticatedSession(b"k" * 32, b"n" * 16)
    errors = []

    def respond():
        try:
            message = peer.decode(recv_frame(right))
            if message != {"type": "heartbeat"}:
                errors.append("unexpected request")
            send_frame(right, peer.encode({
                "type": "denied",
                "reason_code": "F4_WORKER_NO_EXECUTION_CAPABILITY",
            }))
        except Exception as exc:
            errors.append(type(exc).__name__)

    thread = threading.Thread(target=respond)
    try:
        thread.start()
        send_authenticated_heartbeat(handle)
        thread.join(timeout=3)
        assert not thread.is_alive()
        assert errors == []
    finally:
        left.close()
        right.close()


def test_heartbeat_rejects_unexpected_worker_response():
    left, right = socket.socketpair()
    handle = _handle(left)
    peer = AuthenticatedSession(b"k" * 32, b"n" * 16)

    def respond():
        peer.decode(recv_frame(right))
        send_frame(right, peer.encode({"type": "executed"}))

    thread = threading.Thread(target=respond)
    try:
        thread.start()
        with pytest.raises(WorkerSupervisorError, match="no-execution contract"):
            send_authenticated_heartbeat(handle)
        thread.join(timeout=3)
        assert not thread.is_alive()
    finally:
        left.close()
        right.close()


def test_supervisor_publishes_verified_worker_pid_not_launcher_pid(tmp_path):
    left, right = socket.socketpair()
    handle = _handle(left)
    path = tmp_path / "worker-state.json"
    try:
        payload = publish_worker_state(handle, path)
        persisted = json.loads(path.read_text(encoding="utf-8"))
        assert payload == persisted
        assert persisted["pid"] == 901
        assert persisted["pid"] != handle.pid
        assert persisted["integrity_rid"] == 8192
        assert persisted["restricted"] is True
        assert persisted["ipc_authenticated"] is True
    finally:
        left.close()
        right.close()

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

