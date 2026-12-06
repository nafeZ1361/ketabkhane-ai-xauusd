"""Evidence-record verification: parsing, classification, baseline and CLI."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import verify_evidence as ve  # noqa: E402

PAYLOAD_CRLF = b"payload\r\n"
PAYLOAD_LF = b"payload\n"
NEW_LF = b"new\n"
DOC_LF = b"doc\n"
ABC_LF = b"abc\n"
A_LF = b"a\n"
B_LF = b"b\n"
X_BYTE = b"x"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_record(root: Path, name: str, lines: list[str], bom: bool = False) -> Path:
    record = root / "evidence" / name
    record.parent.mkdir(parents=True, exist_ok=True)
    payload = ("\n".join(lines) + "\n").encode("utf-8")
    record.write_bytes((b"\xef\xbb\xbf" if bom else b"") + payload)
    return record


def entry(name: str, declared: str) -> ve.Entry:
    return ve.Entry(record=f"evidence/{name}.sha256", declared=declared, target=name, bom=False)


def test_record_with_bom_star_prefix_and_comment(tmp_path):
    record = make_record(
        tmp_path,
        "a.txt.sha256",
        ["# generated on the broker host", f"{digest(X_BYTE)} *a.txt"],
        bom=True,
    )

    entries = ve.read_entries(record, tmp_path)

    assert len(entries) == 1
    assert entries[0].declared == digest(X_BYTE)
    assert entries[0].target == "a.txt"
    assert entries[0].bom is True


@pytest.mark.parametrize("name", ["../secrets.txt", "/etc/passwd", "C:/Windows/win.ini", ""])
def test_record_target_cannot_escape_the_root(name):
    with pytest.raises(ValueError):
        ve.normalise(name)


def test_committed_blob_match_is_ok(tmp_path):
    record = make_record(tmp_path, "a.txt.sha256", [f"{digest(PAYLOAD_CRLF)}  a.txt"])

    result = ve.classify(entry("a.txt", digest(PAYLOAD_CRLF)), tmp_path, record, lambda _: PAYLOAD_CRLF)

    assert result.status == ve.OK


def test_crlf_rendering_of_the_blob_is_legacy_not_verified(tmp_path):
    declared = digest(PAYLOAD_CRLF)
    record = make_record(tmp_path, "a.txt.sha256", [f"{declared}  a.txt"])

    result = ve.classify(entry("a.txt", declared), tmp_path, record, lambda _: PAYLOAD_LF)

    assert result.status == ve.LEGACY_CRLF
    assert result.actual == digest(PAYLOAD_LF)
    assert ve.exit_code([result], fail_on_legacy=False) == 0
    assert ve.exit_code([result], fail_on_legacy=True) == 1


def test_disagreeing_record_is_a_failure(tmp_path):
    record = make_record(tmp_path, "a.txt.sha256", [f"{'0' * 64}  a.txt"])

    result = ve.classify(entry("a.txt", "0" * 64), tmp_path, record, lambda _: PAYLOAD_LF)

    assert result.status == ve.MISMATCH
    assert ve.exit_code([result], fail_on_legacy=False) == 1


def test_absent_target_is_missing(tmp_path):
    record = make_record(tmp_path, "a.txt.sha256", [f"{digest(X_BYTE)}  a.txt"])

    result = ve.classify(entry("a.txt", digest(X_BYTE)), tmp_path, record, lambda _: None)

    assert result.status == ve.MISSING
    assert ve.exit_code([result], fail_on_legacy=False) == 1


def test_uncommitted_target_is_a_warning(tmp_path):
    (tmp_path / "evidence").mkdir()
    (tmp_path / "evidence" / "a.txt").write_bytes(NEW_LF)
    record = make_record(tmp_path, "a.txt.sha256", [f"{digest(NEW_LF)}  a.txt"])

    result = ve.classify(entry("a.txt", digest(NEW_LF)), tmp_path, record, lambda _: None)

    assert result.status == ve.UNTRACKED
    assert "match" in result.detail
    assert ve.exit_code([result], fail_on_legacy=False) == 0


def test_unparsed_line_fails_the_gate(tmp_path):
    record = make_record(tmp_path, "broken.sha256", ["not a hash line"])

    result = ve.classify(ve.Entry("evidence/broken.sha256", "", "not a hash line", False), tmp_path, record, lambda _: None)

    assert result.status == ve.UNPARSED
    assert ve.exit_code([result], fail_on_legacy=False) == 1


def test_record_name_resolves_from_the_root_as_a_fallback(tmp_path):
    handoff = tmp_path / "HANDOFF"
    handoff.mkdir()
    (handoff / "doc.md").write_bytes(DOC_LF)
    record = make_record(tmp_path, "doc.md.sha256", [f"{digest(DOC_LF)}  HANDOFF/doc.md"])

    result = ve.classify(
        ve.Entry("evidence/doc.md.sha256", digest(DOC_LF), "HANDOFF/doc.md", False),
        tmp_path,
        record,
        lambda _: DOC_LF,
    )

    assert result.status == ve.OK
    assert result.target == "HANDOFF/doc.md"


def test_cli_without_git_reports_ok_then_mismatch(tmp_path, capsys):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "a.txt").write_bytes(ABC_LF)
    make_record(tmp_path, "a.txt.sha256", [f"{digest(ABC_LF)}  a.txt"])

    assert ve.main(["--root", str(tmp_path), "--no-git"]) == 0
    assert "ok=1" in capsys.readouterr().out

    (evidence / "a.txt").write_bytes(b"changed")

    assert ve.main(["--root", str(tmp_path), "--no-git"]) == 1
    assert "MISMATCH" in capsys.readouterr().out


def test_cli_writes_a_json_report(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "a.txt").write_bytes(ABC_LF)
    make_record(tmp_path, "a.txt.sha256", [f"{digest(ABC_LF)}  a.txt"])
    report = tmp_path / "out" / "report.json"

    assert ve.main(["--root", str(tmp_path), "--no-git", "--json", str(report)]) == 0

    payload = json.loads(report.read_text(encoding="utf-8"))
    assert payload["mode"] == "worktree"
    assert payload["summary"]["total"] == 1
    assert payload["summary"]["OK"] == 1
    assert payload["results"][0]["target"] == "evidence/a.txt"


def test_cli_checks_an_extra_manifest(tmp_path):
    handoff = tmp_path / "HANDOFF"
    handoff.mkdir()
    (handoff / "a.md").write_bytes(A_LF)
    (handoff / "b.md").write_bytes(B_LF)
    manifest = handoff / "MANIFEST.sha256"
    manifest.write_text(
        "".join([f"{digest(A_LF)}  a.md\n", f"{digest(B_LF)}  b.md\n"]),
        encoding="utf-8",
    )

    assert ve.main(["--root", str(tmp_path), "--no-git", "--manifest", str(manifest)]) == 0
    (handoff / "b.md").write_bytes(b"tampered")
    assert ve.main(["--root", str(tmp_path), "--no-git", "--manifest", str(manifest)]) == 1


def test_missing_record_file_is_a_usage_error(tmp_path):
    assert ve.main(["--root", str(tmp_path), "--manifest", "HANDOFF/nope.sha256"]) == 2


def _baseline(tmp_path, entries):
    path = tmp_path / "baseline.json"
    path.write_text(json.dumps({"schema_version": 1, "entries": entries}), encoding="utf-8")
    return path


def test_baseline_turns_known_legacy_into_baselined(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "a.txt").write_bytes(ABC_LF)
    declared = digest(ABC_LF.replace(b"\n", b"\r\n"))
    make_record(tmp_path, "a.txt.sha256", [f"{declared}  a.txt"])
    baseline = _baseline(tmp_path, [{"target": "evidence/a.txt", "declared": declared, "status": ve.LEGACY_CRLF}])

    assert ve.main(["--root", str(tmp_path), "--no-git", "--baseline", str(baseline), "--fail-on-legacy"]) == 0


def test_new_legacy_record_not_in_baseline_fails(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "a.txt").write_bytes(ABC_LF)
    declared = digest(ABC_LF.replace(b"\n", b"\r\n"))
    make_record(tmp_path, "a.txt.sha256", [f"{declared}  a.txt"])
    baseline = _baseline(tmp_path, [])

    assert ve.main(["--root", str(tmp_path), "--no-git", "--baseline", str(baseline), "--fail-on-legacy"]) == 1


def test_baselined_mismatch_passes_but_changed_declared_fails(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "a.txt").write_bytes(ABC_LF)
    declared = "0" * 64
    make_record(tmp_path, "a.txt.sha256", [f"{declared}  a.txt"])
    baseline = _baseline(tmp_path, [{"target": "evidence/a.txt", "declared": declared, "status": ve.MISMATCH}])

    assert ve.main(["--root", str(tmp_path), "--no-git", "--baseline", str(baseline)]) == 0

    changed = _baseline(tmp_path, [{"target": "evidence/a.txt", "declared": "1" * 64, "status": ve.MISMATCH}])
    assert ve.main(["--root", str(tmp_path), "--no-git", "--baseline", str(changed)]) == 1


def test_invalid_baseline_is_a_usage_error(tmp_path):
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    (evidence / "a.txt").write_bytes(ABC_LF)
    make_record(tmp_path, "a.txt.sha256", [f"{digest(ABC_LF)}  a.txt"])
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"entries": [{"target": "evidence/a.txt", "declared": "x", "status": ve.LEGACY_CRLF}]}), encoding="utf-8")

    assert ve.main(["--root", str(tmp_path), "--no-git", "--baseline", str(bad)]) == 2
