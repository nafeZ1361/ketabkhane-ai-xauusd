"""Diagnose the F4 restricted child process directly.

Two questions:
  1. Can a DISABLE_MAX_PRIVILEGE restricted child execute the anchored Python at
     all? (side-channel: the child writes a marker file)
  2. Does the non-ASCII project path change the outcome?

Uses the project's own worker_security.create_restricted_worker so the token,
inheritance and working-directory handling are identical to production.

Usage:
  python probe_restricted.py <src_dir> <interpreter> <marker_path>
"""

from __future__ import annotations

import os
import pathlib
import sys
import time


def main() -> int:
    src = os.path.abspath(sys.argv[1])
    python = os.path.abspath(sys.argv[2])
    marker = os.path.abspath(sys.argv[3])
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

    read_fd, write_fd = os.pipe()
    os.set_inheritable(read_fd, True)
    os.set_inheritable(write_fd, False)
    code = (
        "import os,pathlib,sys;"
        "pathlib.Path(%r).write_text('cwd:'+os.getcwd()+'|exe:'+sys.executable"
        "+'|pid:'+str(os.getpid())+'|ppid:'+str(os.getppid()))" % marker
    )
    command_line = '"%s" -c "%s"' % (python, code)
    print("cwd=" + src)
    print("python=" + python)
    pi = None
    try:
        pi = create_restricted_worker(
            application_name=python,
            command_line=command_line,
            stdin_handle=read_fd,
            working_directory=src,
        )
        print("dwProcessId=%d" % int(pi.dwProcessId))
        os.close(read_fd)
        read_fd = -1
        os.close(write_fd)
        write_fd = -1
        finished = wait_process(pi, 15000)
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
    print("marker_exists=%s" % os.path.exists(marker))
    if os.path.exists(marker):
        print("marker=" + pathlib.Path(marker).read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
