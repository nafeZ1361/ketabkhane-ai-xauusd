#!/usr/bin/env python3
"""Build a deterministic SHA-256 manifest for tracked Guardian files.

Run from any working directory:
    python scripts/build_release_manifest.py
    python scripts/build_release_manifest.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

MAX_TRACKED_FILE_BYTES = 5 * 1024 * 1024
OUTPUT_RELATIVE = Path(".work/guardian-completion/release-manifest.json")


def git(*args: str, cwd: Path) -> bytes:
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return result.stdout


def repository_root(start: Path) -> Path:
    raw = git("rev-parse", "--show-toplevel", cwd=start)
    return Path(raw.decode("utf-8").strip()).resolve()


def build_manifest(guardian_root: Path, repo_root: Path) -> dict[str, object]:
    relative_root = guardian_root.relative_to(repo_root).as_posix()
    dirty = git("status", "--porcelain", "--untracked-files=no", "--",
                relative_root, cwd=repo_root)
    if dirty:
        raise ValueError(
            "Guardian tracked worktree/index is dirty; commit or revert tracked changes first"
        )
    raw_paths = git("ls-files", "-z", "--", relative_root, cwd=repo_root)
    tracked_paths = sorted(
        p.decode("utf-8", errors="strict") for p in raw_paths.split(b"\\0") if p
    )
    entries: list[dict[str, object]] = []
    total_bytes = 0
    prefix = relative_root.rstrip("/") + "/"
    for repo_path in tracked_paths:
        if not repo_path.startswith(prefix):
            raise ValueError(f"Git returned a path outside Guardian root: {repo_path}")
        path = repo_root / repo_path
        if path.is_symlink():
            raise ValueError(f"Refusing symlink in release manifest: {repo_path}")
        if not path.is_file():
            raise ValueError(f"Tracked path is missing or not a regular file: {repo_path}")
        size = path.stat().st_size
        if size > MAX_TRACKED_FILE_BYTES:
            raise ValueError(f"Tracked file exceeds 5 MiB limit: {repo_path} ({size})")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        entries.append({"path": repo_path, "size_bytes": size, "sha256": digest})
        total_bytes += size
    if not entries:
        raise ValueError("No tracked files found under Guardian root")
    return {
        "schema_version": 1,
        "scope": relative_root,
        "hash_algorithm": "sha256",
        "tracked_file_count": len(entries),
        "total_bytes": total_bytes,
        "files": entries,
    }


def canonical_bytes(manifest: dict[str, object]) -> bytes:
    return (
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    # Git paths may contain Persian or other non-ASCII characters on Windows.
    # Keep diagnostics printable instead of letting the console encoding mask
    # the original result with a secondary UnicodeEncodeError.
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT_RELATIVE)
    parser.add_argument(
        "--check", action="store_true",
        help="compare existing output without writing",
    )
    args = parser.parse_args(argv)
    try:
        guardian_root = Path(__file__).resolve().parent.parent
        repo_root = repository_root(guardian_root)
        output_path = (
            args.output if args.output.is_absolute()
            else guardian_root / args.output
        )
        expected = canonical_bytes(build_manifest(guardian_root, repo_root))
        if args.check:
            if not output_path.is_file():
                print(f"BLOCKED: manifest does not exist: {output_path}", file=sys.stderr)
                return 2
            actual = output_path.read_bytes()
            if actual != expected:
                print("FAIL: manifest differs from current tracked-file state", file=sys.stderr)
                return 1
            print(f"PASS: manifest reproducible ({hashlib.sha256(actual).hexdigest()})")
            return 0
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(expected)
        print(
            f"WROTE: {output_path} "
            f"sha256={hashlib.sha256(expected).hexdigest()} bytes={len(expected)}"
        )
        return 0
    except (OSError, UnicodeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"BLOCKED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
