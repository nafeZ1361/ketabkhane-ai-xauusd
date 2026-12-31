"""Tests for the Phase 12 deterministic artifact/risk manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scripts import phase12_manifest as manifest


def seed(root: Path) -> None:
    for relative in manifest.ARTIFACTS:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"stub {relative}\n", encoding="utf-8", newline="\n")


def test_manifest_is_deterministic(tmp_path: Path) -> None:
    seed(tmp_path)
    first = manifest.render(manifest.build_manifest(tmp_path))
    second = manifest.render(manifest.build_manifest(tmp_path))
    assert first == second
    assert "generated_at" not in first
    assert first.endswith("\n")


def test_manifest_pins_every_artifact(tmp_path: Path) -> None:
    seed(tmp_path)
    body = manifest.build_manifest(tmp_path)
    assert set(body["artifacts"]) == set(manifest.ARTIFACTS)
    assert "MISSING" not in body["artifacts"].values()


def test_missing_artifact_is_recorded_not_omitted(tmp_path: Path) -> None:
    body = manifest.build_manifest(tmp_path)
    assert set(body["artifacts"]) == set(manifest.ARTIFACTS)
    assert set(body["artifacts"].values()) == {"MISSING"}


def test_write_then_check_passes(tmp_path: Path) -> None:
    seed(tmp_path)
    digest = manifest.write_manifest(tmp_path)
    assert len(digest) == 64
    ok, problems = manifest.check_manifest(tmp_path)
    assert ok is True, problems


def test_digest_ignores_line_endings(tmp_path: Path) -> None:
    """A CRLF checkout of the same content must verify against the manifest."""

    seed(tmp_path)
    manifest.write_manifest(tmp_path)
    target = tmp_path / "scripts" / "phase12_boundary.py"
    target.write_bytes(target.read_bytes().replace(b"\n", b"\r\n"))
    ok, problems = manifest.check_manifest(tmp_path)
    assert ok is True, problems


def test_drift_is_detected(tmp_path: Path) -> None:
    seed(tmp_path)
    manifest.write_manifest(tmp_path)
    target = tmp_path / "scripts" / "phase12_boundary.py"
    target.write_text("changed\n", encoding="utf-8")
    ok, problems = manifest.check_manifest(tmp_path)
    assert ok is False
    assert "drift:artifacts" in problems


def test_manifest_status_stays_blocked_without_risk_record(tmp_path: Path) -> None:
    seed(tmp_path)
    body = manifest.build_manifest(tmp_path)
    assert body["status"] == "BLOCKED"
    assert body["risk_path"]["a04"] == "ABSENT"
    assert body["risk_path"]["fixed_volume_contract"] == "NOT_ACCEPTED"


def test_sidecar_digest_matches_the_manifest(tmp_path: Path) -> None:
    import hashlib

    seed(tmp_path)
    digest = manifest.write_manifest(tmp_path)
    path = manifest.manifest_path(tmp_path)
    normalised = path.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(normalised).hexdigest() == digest
    sidecar = path.with_suffix(".json.sha256")
    assert sidecar.read_text(encoding="ascii").startswith(digest)


def test_repository_manifest_matches_the_tree_when_present() -> None:
    """If a manifest is committed, it must describe the current tree exactly."""

    root = Path(__file__).resolve().parents[2]
    if not manifest.manifest_path(root).is_file():
        return
    ok, problems = manifest.check_manifest(root)
    digest = hashlib.sha256(
        manifest.manifest_path(root).read_bytes().replace(b"\r\n", b"\n")
    ).hexdigest()
    assert ok is True, "\n".join(problems + [f"manifest-sha256:{digest}"])


def test_repository_status_is_blocked_and_honest() -> None:
    root = Path(__file__).resolve().parents[2]
    body = manifest.build_manifest(root)
    assert body["status"] == "BLOCKED"
    assert body["phase"] == 12
    assert body["schema"] == manifest.SCHEMA
    assert body["notes"]
    json.dumps(body)  # serialisable


def test_print_mode_writes_nothing(tmp_path: Path, capsys) -> None:
    seed(tmp_path)
    code = manifest.main(["--print", "--root", str(tmp_path)])
    assert code == 0
    assert "artifact_manifest" in capsys.readouterr().out
    assert not manifest.manifest_path(tmp_path).is_file()


def test_valid_a04_is_reported_as_owner_authenticity_unverified(tmp_path: Path) -> None:
    from phase12_support import chain

    approvals, _risk = chain()
    for record in approvals:
        path = tmp_path / "approvals" / f"{record['approval_id']}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record), encoding="utf-8")
    state = manifest.risk_path_state(tmp_path)
    assert state["a04"] == "PRESENT"
    assert state["status"] == "OWNER_AUTHENTICITY_UNVERIFIED"
