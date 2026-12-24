"""Test whether the stdin handle passed to the restricted child is usable.

Compares two modes:
  fd      - pass the raw os.pipe() descriptor (what the launcher does today)
  handle  - pass msvcrt.get_osfhandle(fd), i.e. a real kernel HANDLE

The child reads stdin and writes a repr of what it received to a marker file.
"""

from __future__ import annotations

import msvcrt
import os
import pathlib
import sys


def run(src: str, python: str, marker: str, mode: str) -> None:
    src = os.path.abspath(src)
    python = os.path.abspath(python)
    marker = os.path.abspath(marker)
    sys.path.insert(0, src)
    from guardian.firewall.worker_security import (
        close_process_handles,
        create_restricted_worker,
        exit_code,
        terminate_process,
        wait_process,
    )

    if os.path.exists(marker):
        os.remove(marker)
    code = (
        "import sys,pathlib;"
        "data=sys.stdin.buffer.read();"
        "pathlib.Path(%r).write_text(repr(data))" % marker
    )
    read_fd, write_fd = os.pipe()
    os.set_inheritable(read_fd, True)
    os.set_inheritable(write_fd, False)
    passed = msvcrt.get_osfhandle(read_fd) if mode == "handle" else read_fd
    print("mode=%s passed_type=%s value=%r" % (mode, type(passed).__name__, passed))
    pi = None
    try:
        pi = create_restricted_worker(
            application_name=python,
            command_line='"{}" -c "{}"'.format(python, code),
            stdin_handle=passed,
            working_directory=src,
        )
        os.close(read_fd)
        read_fd = -1
        with os.fdopen(write_fd, "wb", closefd=True) as pipe:
            pipe.write(b"HELLO-STDIN")
            pipe.flush()
        write_fd = -1
        finished = wait_process(pi, 10000)
        print("finished=%s exit=%s" % (finished, exit_code(pi) if finished else None))
    except Exception as exc:
        print("EXCEPTION %s: %s" % (type(exc).__name__, exc))
    finally:
        if read_fd >= 0:
            os.close(read_fd)
        if write_fd >= 0:
            os.close(write_fd)
        if pi is not None:
            if not wait_process(pi, 0):
                terminate_process(pi)
                wait_process(pi, 3000)
            close_process_handles(pi)
    print("marker=%s" % (pathlib.Path(marker).read_text(encoding="utf-8") if os.path.exists(marker) else "<absent>"))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
