"""Mirror launcher.start() and print the worker hello payload verbatim.

Diagnostic only: uses the same production functions, but reports which handshake
condition fails instead of raising a single opaque error.
"""

from __future__ import annotations

import base64
import json
import msvcrt
import os
import socket
import sys


def main() -> int:
    src = os.path.abspath(sys.argv[1])
    python = os.path.abspath(sys.argv[2])
    sys.path.insert(0, src)
    from guardian.firewall.ipc import AuthenticatedSession, recv_frame
    from guardian.firewall.worker_security import (
        close_process_handles,
        create_restricted_worker,
        exit_code,
        terminate_process,
        wait_process,
    )

    session = AuthenticatedSession(key=os.urandom(32), session_nonce=os.urandom(16))
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    server.settimeout(10.0)
    port = server.getsockname()[1]
    bootstrap = json.dumps(
        {
            "host": "127.0.0.1",
            "port": port,
            "key": base64.b64encode(session.key).decode("ascii"),
            "nonce": session.session_nonce.hex(),
        },
        separators=(",", ":"),
    ).encode("utf-8")

    read_fd, write_fd = os.pipe()
    os.set_inheritable(read_fd, True)
    os.set_inheritable(write_fd, False)
    pi = None
    try:
        pi = create_restricted_worker(
            application_name=python,
            command_line='"%s" -m guardian.firewall.worker' % python,
            stdin_handle=msvcrt.get_osfhandle(read_fd),
            working_directory=src,
        )
        os.close(read_fd)
        read_fd = -1
        with os.fdopen(write_fd, "wb", closefd=True) as pipe:
            pipe.write(bootstrap)
            pipe.flush()
        write_fd = -1
        conn, _ = server.accept()
        conn.settimeout(10.0)
        hello = session.decode(recv_frame(conn))
        print("child_pid=%d" % int(pi.dwProcessId))
        print("hello=%s" % json.dumps(hello, sort_keys=True))
        print("type_ok=%s" % (hello.get("type") == "worker_hello"))
        print("restricted_is_true=%s (value=%r)" % (hello.get("restricted") is True, hello.get("restricted")))
        print("integrity_is_int=%s (value=%r)" % (type(hello.get("integrity_rid")) is int, hello.get("integrity_rid")))
        print("pid_matches=%s" % (hello.get("pid") == int(pi.dwProcessId)))
        conn.close()
    finally:
        if read_fd >= 0:
            os.close(read_fd)
        if write_fd >= 0:
            os.close(write_fd)
        server.close()
        if pi is not None:
            if not wait_process(pi, 0):
                terminate_process(pi)
                wait_process(pi, 3000)
            print("child_exit=%s" % exit_code(pi))
            close_process_handles(pi)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
