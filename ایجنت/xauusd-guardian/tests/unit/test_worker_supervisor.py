import json
import socket
import threading

import pytest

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
