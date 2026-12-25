"""Restricted-token probe of the real worker entry point, with a traceback side channel.

The production worker swallows every exception and exits 70, and its stderr is
NULL under STARTF_USESTDHANDLES, so a failure is invisible. This probe runs the
same `run_worker()` under the same restricted token but records the traceback
to a file. Diagnostic only; no production behaviour is changed.
"""

from __future__ import annotations

import base64
import json
import os
import pathlib
import socket
import sys
import time

ENTRY = r'''
import pathlib
import traceback

TARGET = pathlib.Path(r"__TRACE__")
try:
    from guardian.firewall.worker import run_worker
    raise SystemExit(run_worker())
except SystemExit:
    raise
except BaseException:
    TARGET.write_text(traceback.format_exc(), encoding="utf-8")
    raise
'''


def main() -> int:
    src = os.path.abspath(sys.argv[1])
    python = os.path.abspath(sys.argv[2])
    trace_path = os.path.abspath(sys.argv[3])
    sys.path.insert(0, src)
    from guardian.firewall.worker_security import (
        close_process_handles,
        create_restricted_worker,
        exit_code,
        terminate_process,
        wait_process,
    )

    if os.path.exists(trace_path):
        os.remove(trace_path)

    entry = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diag_worker_entry_tmp.py")
    pathlib.Path(entry).write_text(ENTRY.replace("__TRACE__", trace_path), encoding="utf-8")

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    server.settimeout(8.0)
    port = server.getsockname()[1]
    bootstrap = json.dumps(
        {
            "host": "127.0.0.1",
            "port": port,
            "key": base64.b64encode(os.urandom(32)).decode("ascii"),
            "nonce": os.urandom(16).hex(),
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
            command_line='"%s" "%s"' % (python, entry),
            stdin_handle=read_fd,
            working_directory=src,
        )
        os.close(read_fd)
        read_fd = -1
        with os.fdopen(write_fd, "wb", closefd=True) as pipe:
            pipe.write(bootstrap)
            pipe.flush()
        write_fd = -1
        try:
            conn, _ = server.accept()
            print("CONNECTED=yes pid=%d" % int(pi.dwProcessId))
            conn.close()
        except Exception as exc:
            print("CONNECTED=no (%s)" % type(exc).__name__)
        finished = wait_process(pi, 10000)
        print("finished=%s exit=%s" % (finished, exit_code(pi) if finished else None))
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
            close_process_handles(pi)
    if os.path.exists(trace_path):
        print("---- TRACEBACK ----")
        print(pathlib.Path(trace_path).read_text(encoding="utf-8"))
    else:
        print("no traceback captured (no exception before connect/exit)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
