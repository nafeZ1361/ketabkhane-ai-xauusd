import json

import pytest

from guardian.domain.experiment_ledger import (
    ExperimentLedgerError, append_experiment, verify_ledger,
)


def sample_record(experiment_id="exp-001"):
    return {
        "experiment_id": experiment_id,
        "dataset_sha256": "a" * 64,
        "code_commit": "b" * 40,
        "config": {"seed": 7},
        "split": {"train": [0, 60], "validation": [60, 80], "test": [80, 100]},
        "costs": {"status": "UNVERIFIED", "commission": None},
        "outputs": {"report.json": "c" * 64},
        "metrics": {"expectancy_r": "0.1"},
        "limitations": ["synthetic fixture only"],
    }


def test_ledger_appends_hash_chained_records(tmp_path):
    path = tmp_path / "experiments.jsonl"
    first = append_experiment(path, sample_record())
    second = append_experiment(path, sample_record("exp-002"))
    assert second["previous_sha256"] == first["record_sha256"]
    state = verify_ledger(path)
    assert state["valid"] and state["records"] == 2
    assert state["head_sha256"] == second["record_sha256"]


def test_ledger_detects_tampering(tmp_path):
    path = tmp_path / "experiments.jsonl"
    append_experiment(path, sample_record())
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["metrics"]["expectancy_r"] = "999"
    path.write_text(json.dumps(raw) + "\n", encoding="utf-8")
    with pytest.raises(ExperimentLedgerError, match="hash"):
        verify_ledger(path)


def test_ledger_rejects_missing_or_invalid_provenance(tmp_path):
    path = tmp_path / "experiments.jsonl"
    with pytest.raises(ExperimentLedgerError):
        append_experiment(path, {"experiment_id": "bad"})
    bad = sample_record()
    bad["dataset_sha256"] = "not-a-hash"
    with pytest.raises(ExperimentLedgerError):
        append_experiment(path, bad)

def test_ledger_rejects_duplicate_experiment_ids(tmp_path):
    path = tmp_path / "experiments.jsonl"
    append_experiment(path, sample_record())
    with pytest.raises(ExperimentLedgerError, match="already exists"):
        append_experiment(path, sample_record())
