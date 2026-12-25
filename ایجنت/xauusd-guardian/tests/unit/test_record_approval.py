from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import record_approval as writer  # noqa: E402


def test_previous_hash_uses_numeric_order(tmp_path, monkeypatch):
    monkeypatch.setattr(writer, "APPROVALS", tmp_path)
    (tmp_path / "A-09.json").write_text(json.dumps({"record_sha256": "sha256:nine"}), encoding="utf-8")
    (tmp_path / "A-10.json").write_text(json.dumps({"record_sha256": "sha256:ten"}), encoding="utf-8")
    assert writer._previous_hash() == "sha256:ten"


def test_approval_sort_key_is_numeric(tmp_path):
    assert writer._approval_sort_key(tmp_path / "A-10.json") > writer._approval_sort_key(tmp_path / "A-09.json")


def test_backfilled_approval_id_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(writer, "APPROVALS", tmp_path)
    (tmp_path / "A-08.json").write_text(json.dumps({"record_sha256": "sha256:eight"}), encoding="utf-8")
    assert writer._is_append_id("A-09") is True
    assert writer._is_append_id("A-04") is False
    assert writer._is_append_id("A-100") is False
