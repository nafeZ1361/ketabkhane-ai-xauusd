"""Capture the F4 worker child's real startup error.

Runs the exact command line the launcher uses, but with inherited pipes instead
of a restricted token, so the child's stderr is visible. Read-only with respect
to the project: it never writes inside the source tree.

Usage:
  python probe_child.py <project_or_src_dir> <interpreter>
"""

from __future__ import annotations

import base64
import json
import os
import socket
import subprocess
import sys
import time


def main() -> int:
    project = os.path.abspath(sys.argv[1])
    python = os.path.abspath(sys.argv[2])
    src = project if os.path.isdir(os.path.join(project, "guardian")) else os.path.join(project, "src")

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

    print("src=" + src)
    print("python=" + python)
    child = subprocess.Popen(
        [python, "-m", "guardian.firewall.worker"],
        cwd=src,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    try:
        child.stdin.write(bootstrap)
        child.stdin.close()
    except Exception as exc:  # pragma: no cover - diagnostic only
        print("stdin write failed: %r" % (exc,))

    connected = False
    try:
        conn, _ = server.accept()
        connected = True
        conn.close()
        print("CHILD_CONNECTED=yes")
    except Exception as exc:
        print("CHILD_CONNECTED=no (%s)" % type(exc).__name__)

    try:
        child.wait(timeout=5)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait()
        print("child had to be killed")
    print("child_exit=%s" % child.returncode)
    err = child.stderr.read().decode("utf-8", "replace")
    out = child.stdout.read().decode("utf-8", "replace")
    print("---- stdout ----")
    print(out[-2000:])
    print("---- stderr ----")
    print(err[-4000:])
    server.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
