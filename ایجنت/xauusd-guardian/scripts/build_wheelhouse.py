"""Build the D-008 offline wheelhouse (requires network, installs nothing).

    python scripts/build_wheelhouse.py --out C:\\GuardianD008\\wheelhouse

Downloads the exact Guardian dependency closure as wheels from PyPI, then writes
``WHEELHOUSE.sha256`` (one ``<sha256>  <file>`` line per wheel) and
``requirements-hashed.lock`` next to the wheelhouse directory.

The wheelhouse is then used **offline**:

    pip install --no-index --find-links <wheelhouse> --require-hashes \\
        -r requirements-hashed.lock
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

PYPI = "https://pypi.org/simple"

#: Exact closure for Python 3.11 win_amd64 (direct + transitive), D-008.
PACKAGES = [
    "MetaTrader5==5.0.6231",
    "numpy==2.4.6",
    "pytest==9.2.0",
    "pluggy==1.7.0",
    "iniconfig==2.3.1",
    "packaging==25.0",
    "colorama==0.4.6",
    "Pygments==2.21.0",
]

HEADER = [
    "# D-008 hashed lock — Python 3.11.8 win_amd64",
    "# install: pip install --no-index --find-links <wheelhouse> --require-hashes -r requirements-hashed.lock",
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="build the D-008 offline wheelhouse")
    parser.add_argument("--out", required=True, help="wheelhouse directory (created if missing)")
    parser.add_argument("--python", default=sys.executable, help="interpreter whose pip downloads")
    args = parser.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    command = [
        args.python, "-m", "pip", "download", *PACKAGES,
        "--only-binary=:all:", "--index-url", PYPI, "-d", str(out),
    ]
    print("+", " ".join(command))
    subprocess.run(command, check=True)

    wheels = sorted(out.glob("*.whl"))
    if not wheels:
        raise SystemExit("no wheels were downloaded")

    manifest: list[str] = []
    locked: list[str] = []
    for wheel in wheels:
        digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
        manifest.append(f"{digest}  {wheel.name}")
        name, version = wheel.name.split("-")[:2]
        locked.append(f"{name}=={version} --hash=sha256:{digest}")

    (out.parent / "WHEELHOUSE.sha256").write_text("\n".join(manifest) + "\n", encoding="ascii")
    (out.parent / "requirements-hashed.lock").write_text(
        "\n".join(HEADER + locked) + "\n", encoding="ascii"
    )
    print(f"wheels: {len(wheels)} · manifest: {out.parent / 'WHEELHOUSE.sha256'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
