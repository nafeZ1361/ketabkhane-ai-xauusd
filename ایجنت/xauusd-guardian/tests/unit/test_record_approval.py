"""Governance tooling: ``scripts/record_approval.py`` hash-chain contract.

The approval chain is the backbone of every authorization decision in this
project, so the writer must (a) start from ``GENESIS``, (b) link each new
record to the previous one, and (c) never overwrite an existing record.
Tests run against a temporary directory — the real ``approvals/`` is never
touched (append-only rule).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest


@pytest.fixture()
def record_approval(project_root: Path, tmp_path: Path, monkeypatch):
    path = project_root / "scripts" / "record_approval.py"
    spec = importlib.util.spec_from_file_location("record_approval_under_test", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    approvals = tmp_path / "approvals"
    approvals.mkdir()
    monkeypatch.setattr(module, "APPROVALS", approvals)
    return module


def _run(module, monkeypatch, *argv: str) -> int:
    monkeypatch.setattr(sys, "argv", ["record_approval.py", *argv])
    return module.main()


def _record(module, approval_id: str) -> dict:
    return json.loads((module.APPROVALS / f"{approval_id}.json").read_text(encoding="utf-8"))


def _grant(module, monkeypatch, approval_id: str) -> int:
    return _run(
        module,
        monkeypatch,
        "--id",
        approval_id,
        "--action",
        "test action",
        "--scope",
        "xauusd-guardian/**",
        "--phase",
        "1",
        "--approver",
        "test (human)",
    )


def test_first_record_starts_from_genesis(record_approval, monkeypatch):
    assert _grant(record_approval, monkeypatch, "A-01") == 0
    data = _record(record_approval, "A-01")
    assert data["approval_id"] == "A-01"
    assert data["prev_sha256"] == "GENESIS"
    assert data["record_sha256"]


def test_chain_links_previous_record(record_approval, monkeypatch):
    assert _grant(record_approval, monkeypatch, "A-01") == 0
    assert _grant(record_approval, monkeypatch, "A-02") == 0
    first = _record(record_approval, "A-01")
    second = _record(record_approval, "A-02")
    assert second["prev_sha256"] == first["record_sha256"]
    assert second["record_sha256"] != first["record_sha256"]


def test_overwrite_of_existing_approval_is_refused(record_approval, monkeypatch):
    assert _grant(record_approval, monkeypatch, "A-01") == 0
    before = (record_approval.APPROVALS / "A-01.json").read_text(encoding="utf-8")
    assert _grant(record_approval, monkeypatch, "A-01") == 1
    after = (record_approval.APPROVALS / "A-01.json").read_text(encoding="utf-8")
    assert before == after, "an existing approval record must stay byte-identical"


def test_record_hash_covers_its_body(record_approval, monkeypatch):
    from guardian.audit.evidence import sha256_text

    assert _grant(record_approval, monkeypatch, "A-01") == 0
    data = _record(record_approval, "A-01")
    recorded = data.pop("record_sha256")
    assert recorded == sha256_text(json.dumps(data, sort_keys=True))
