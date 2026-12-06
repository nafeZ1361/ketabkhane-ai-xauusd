"""Verify evidence SHA-256 records against the bytes the repository stores.

The project pins every evidence file with a ``*.sha256`` sidecar. On Windows the
working copy is checked out with CRLF while the commit stores LF, so a digest
taken over the working copy cannot be reproduced from a fresh clone. This tool
hashes the committed blob first and uses the CRLF rendering only to *classify* a
legacy record; it never reports a legacy record as verified.

Statuses
--------
OK           digest matches the committed bytes
LEGACY_CRLF  digest matches the CRLF rendering of the committed bytes, i.e. the
             record was written before the file was committed with LF
MISMATCH     neither form matches: the record and the bytes disagree
MISSING      target is absent from the commit and from the working tree
UNTRACKED    target exists only in the working tree (not committed yet)
UNPARSED     the record has no ``<sha256>  <name>`` line

Exit codes: 0 = no MISMATCH/MISSING/UNPARSED, 1 = at least one, 2 = usage.
``--fail-on-legacy`` also fails on LEGACY_CRLF.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, replace
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
BOM = b"\xef\xbb\xbf"
HASH_LINE = re.compile(r"^([0-9a-fA-F]{64})[ \t]+\*?(.+?)\s*$")

OK = "OK"
LEGACY_CRLF = "LEGACY_CRLF"
MISMATCH = "MISMATCH"
MISSING = "MISSING"
UNTRACKED = "UNTRACKED"
UNPARSED = "UNPARSED"
BASELINED = "BASELINED"

FAILING = frozenset({MISMATCH, MISSING, UNPARSED})
WARNING = frozenset({LEGACY_CRLF, UNTRACKED})


@dataclass(frozen=True)
class Entry:
    """One ``<sha256>  <name>`` line from a record file."""

    record: str
    declared: str
    target: str
    bom: bool


@dataclass(frozen=True)
class Result:
    record: str
    target: str
    status: str
    declared: str
    actual: str
    detail: str = ""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalise(name: str) -> str:
    """A record name is POSIX-relative; reject anything that escapes the root."""
    cleaned = name.strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    pure = PurePosixPath(cleaned)
    has_drive = re.match(r"^[A-Za-z]:", cleaned) is not None
    if not cleaned or pure.is_absolute() or ".." in pure.parts or has_drive:
        raise ValueError(f"record target escapes the project root: {name!r}")
    return cleaned


def read_entries(path: Path, root: Path) -> list[Entry]:
    """Parse one record file; a malformed line becomes an UNPARSED entry."""
    raw = path.read_bytes()
    bom = raw.startswith(BOM)
    if bom:
        raw = raw[3:]
    record = relative(path, root)
    entries: list[Entry] = []
    for line in raw.decode("utf-8", "replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = HASH_LINE.match(line)
        if match is None:
            entries.append(Entry(record=record, declared="", target=line[:120], bom=bom))
            continue
        entries.append(
            Entry(
                record=record,
                declared=match.group(1).lower(),
                target=normalise(match.group(2)),
                bom=bom,
            )
        )
    return entries


def relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def resolve_target(root: Path, record_path: Path, name: str) -> Path:
    """Names are relative to the record file; fall back to the project root."""
    candidates = [record_path.parent / name, root / name]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def collect_entries(root: Path, manifests: list[Path]) -> list[Entry]:
    records = sorted((root / "evidence").rglob("*.sha256"))
    records.extend(manifests)
    entries: list[Entry] = []
    for record in records:
        if not record.is_file():
            raise FileNotFoundError(f"record not found: {record}")
        entries.extend(read_entries(record, root))
    return entries


def git_blob_reader(root: Path):
    """Return ``bytes`` for the committed blob, or ``None`` if it is not in HEAD.

    ``None`` is also returned when git is unavailable; the caller then falls
    back to working-tree verification and says so.
    """
    top = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
        capture_output=True,
    )
    if top.returncode != 0:
        return None
    toplevel = Path(top.stdout.decode("utf-8", "replace").strip())

    def read(path: Path) -> bytes | None:
        try:
            rel = path.resolve().relative_to(toplevel.resolve()).as_posix()
        except ValueError:
            return None
        proc = subprocess.run(
            ["git", "-C", str(toplevel), "cat-file", "blob", f"HEAD:{rel}"],
            capture_output=True,
        )
        return proc.stdout if proc.returncode == 0 else None

    return read


def classify(
    entry: Entry,
    root: Path,
    record_path: Path,
    blob_reader=None,
) -> Result:
    target = resolve_target(root, record_path, entry.target) if entry.declared else None
    shown = relative(target, root) if target is not None else entry.target
    if not entry.declared:
        return Result(entry.record, shown, UNPARSED, "", "", "no <sha256>  <name> line")

    assert target is not None
    if blob_reader is not None:
        blob = blob_reader(target)
        if blob is None:
            if not target.exists():
                return Result(entry.record, shown, MISSING, entry.declared, "", "absent from HEAD and worktree")
            data = target.read_bytes()
            actual = sha256(data)
            detail = "working-tree bytes match" if actual == entry.declared else "uncommitted and mismatched"
            return Result(entry.record, shown, UNTRACKED, entry.declared, actual, detail)
        actual = sha256(blob)
        if actual == entry.declared:
            return Result(entry.record, shown, OK, entry.declared, actual)
        if sha256(blob.replace(b"\n", b"\r\n")) == entry.declared:
            return Result(
                entry.record,
                shown,
                LEGACY_CRLF,
                entry.declared,
                actual,
                "record predates the LF commit",
            )
        return Result(entry.record, shown, MISMATCH, entry.declared, actual, "record and blob disagree")

    if not target.exists():
        return Result(entry.record, shown, MISSING, entry.declared, "", "absent from worktree")
    data = target.read_bytes()
    actual = sha256(data)
    if actual == entry.declared:
        return Result(entry.record, shown, OK, entry.declared, actual)
    if sha256(data.replace(b"\n", b"\r\n")) == entry.declared:
        return Result(entry.record, shown, LEGACY_CRLF, entry.declared, actual, "record computed over CRLF")
    return Result(entry.record, shown, MISMATCH, entry.declared, actual, "record and file disagree")


def load_baseline(path: Path) -> dict[tuple[str, str], dict]:
    """Hash-pinned grandfathering: only (target, declared) pairs listed here pass."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    entries = payload.get("entries")
    if not isinstance(entries, list):
        raise ValueError(f"baseline has no entries list: {path}")
    out: dict[tuple[str, str], dict] = {}
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError(f"baseline entry is not an object: {item!r}")
        target = normalise(str(item.get("target", "")))
        declared = str(item.get("declared", "")).lower()
        status = str(item.get("status", ""))
        if status not in (LEGACY_CRLF, MISMATCH):
            raise ValueError(f"baseline status must be {LEGACY_CRLF} or {MISMATCH}: {status}")
        if not re.fullmatch(r"[0-9a-f]{64}", declared):
            raise ValueError(f"baseline declared hash is not sha256: {declared}")
        out[(target, declared)] = item
    return out


def apply_baseline(result: Result, baseline: dict[tuple[str, str], dict] | None) -> Result:
    if baseline is None or result.status not in (LEGACY_CRLF, MISMATCH):
        return result
    if (result.target, result.declared) in baseline:
        return replace(result, status=BASELINED, detail=f"baselined: {result.status}")
    return result


def verify(root: Path, manifests: list[Path], blob_reader, baseline=None) -> list[Result]:
    results: list[Result] = []
    for entry in collect_entries(root, manifests):
        record_path = root / entry.record
        results.append(apply_baseline(classify(entry, root, record_path, blob_reader), baseline))
    return results


def summarise(results: list[Result]) -> dict[str, int]:
    summary = {status: 0 for status in (OK, BASELINED, LEGACY_CRLF, MISMATCH, MISSING, UNTRACKED, UNPARSED)}
    for result in results:
        summary[result.status] = summary.get(result.status, 0) + 1
    summary["total"] = len(results)
    return summary


def exit_code(results: list[Result], fail_on_legacy: bool) -> int:
    if any(result.status in FAILING for result in results):
        return 1
    if fail_on_legacy and any(result.status == LEGACY_CRLF for result in results):
        return 1
    return 0


def render(results: list[Result], summary: dict[str, int], mode: str) -> str:
    lines = []
    for result in results:
        if result.status == OK:
            continue
        suffix = f"  ({result.detail})" if result.detail else ""
        lines.append(f"{result.status:12} {result.target}{suffix}")
    lines.append(
        "mode={mode} total={total} ok={OK} baselined={BASELINED} legacy_crlf={LEGACY_CRLF} mismatch={MISMATCH} "
        "missing={MISSING} untracked={UNTRACKED} unparsed={UNPARSED}".format(mode=mode, **summary)
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT, help="project root (default: repository copy)")
    parser.add_argument(
        "--manifest",
        type=Path,
        action="append",
        default=[],
        help="additional multi-entry hash file, e.g. HANDOFF/MANIFEST.sha256",
    )
    parser.add_argument("--json", type=Path, default=None, help="write a machine-readable report here")
    parser.add_argument("--no-git", action="store_true", help="verify the working tree instead of HEAD blobs")
    parser.add_argument("--fail-on-legacy", action="store_true", help="treat LEGACY_CRLF as a failure")
    parser.add_argument("--baseline", type=Path, default=None, help="hash-pinned list of known legacy/mismatch records")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    manifests = [path if path.is_absolute() else root / path for path in args.manifest]
    blob_reader = None if args.no_git else git_blob_reader(root)
    if blob_reader is None and not args.no_git:
        print("warning: git unavailable here; falling back to working-tree verification", file=sys.stderr)

    try:
        baseline = None
        if args.baseline is not None:
            baseline_path = args.baseline if args.baseline.is_absolute() else root / args.baseline
            baseline = load_baseline(baseline_path)
        results = verify(root, manifests, blob_reader, baseline)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    mode = "git" if blob_reader is not None else "worktree"
    summary = summarise(results)
    print(render(results, summary, mode))

    if args.json is not None:
        payload = {
            "root": str(root),
            "mode": mode,
            "summary": summary,
            "results": [asdict(result) for result in results],
        }
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return exit_code(results, args.fail_on_legacy)


if __name__ == "__main__":
    raise SystemExit(main())
