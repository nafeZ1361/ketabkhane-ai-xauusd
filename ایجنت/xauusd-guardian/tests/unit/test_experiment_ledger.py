import hashlib
import json

import pytest

from guardian.domain.experiment_ledger import (
    ExperimentLedgerError, append_experiment, verify_ledger,
)


def sample_record(experiment_id="exp-001"):
    config = {"seed": 7}
    config_sha256 = hashlib.sha256(
        json.dumps(config, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return {
        "experiment_id": experiment_id,
        "dataset_sha256": "a" * 64,
        "source_row_count": 100,
        "source_time_range": {
            "start_utc": "2020-01-01T00:00:00+00:00",
            "end_utc": "2020-01-01T01:39:00+00:00",
        },
        "code_commit": "b" * 40,
        "strategy_version": "ema-v1",
        "config": config,
        "config_sha256": config_sha256,
        "split": {"train": [0, 60], "validation": [60, 80], "test": [80, 100]},
        "costs": {"status": "UNVERIFIED", "reason": "No independently verified broker cost schedule"},
        "outputs": {"report.json": "c" * 64},
        "metrics": {"expectancy_r": "0.1"},
        "test_status": "PASS",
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


@pytest.mark.parametrize("changes", [
    {"source_row_count": 0},
    {"code_commit": "not-a-commit"},
    {"strategy_version": ""},
    {"config_sha256": "0" * 64},
    {"test_status": "UNKNOWN"},
    {"source_time_range": {"start_utc": "2020-01-01T00:00:00", "end_utc": "2020-01-01T01:00:00"}},
])
def test_ledger_requires_complete_provenance(tmp_path, changes):
    path = tmp_path / "experiments.jsonl"
    record = sample_record()
    record.update(changes)
    with pytest.raises(ExperimentLedgerError):
        append_experiment(path, record)


@pytest.mark.parametrize("value", [[], {}, None, 1])
def test_ledger_rejects_non_string_test_status_with_contract_error(tmp_path, value):
    record = sample_record()
    record["test_status"] = value
    with pytest.raises(ExperimentLedgerError, match="test_status"):
        append_experiment(tmp_path / "experiments.jsonl", record)


@pytest.mark.parametrize("raw", ["[]\n", '"text"\n', "null\n", "42\n"])
def test_verify_ledger_rejects_non_object_json_records(tmp_path, raw):
    path = tmp_path / "experiments.jsonl"
    path.write_text(raw, encoding="utf-8")
    with pytest.raises(ExperimentLedgerError, match="JSON object"):
        verify_ledger(path)


def test_verify_ledger_rejects_schema_invalid_costs_even_with_valid_hash(tmp_path):
    record = sample_record()
    record["costs"] = {"status": "UNVERIFIED"}
    record["previous_sha256"] = "0" * 64
    digest = hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    record["record_sha256"] = digest
    path = tmp_path / "experiments.jsonl"
    path.write_text(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    with pytest.raises(ExperimentLedgerError, match="UNVERIFIED costs require a reason"):
        verify_ledger(path)


@pytest.mark.parametrize("value", [None, [], "split", {"train": [0, 60]}])
def test_ledger_requires_complete_split_mapping(tmp_path, value):
    record = sample_record()
    record["split"] = value
    with pytest.raises(ExperimentLedgerError, match="split"):
        append_experiment(tmp_path / "experiments.jsonl", record)


@pytest.mark.parametrize("value", [
    {"train": [0, 60], "validation": [60, 80], "test": [80, True]},
    {"train": [0, 60], "validation": [60, 80], "test": [80, 101]},
    {"train": [0, 60], "validation": [55, 80], "test": [80, 100]},
    {"train": [0, 60], "validation": [60, 80], "test": [80, 80]},
])
def test_ledger_rejects_invalid_or_overlapping_split_ranges(tmp_path, value):
    record = sample_record()
    record["split"] = value
    with pytest.raises(ExperimentLedgerError, match="split"):
        append_experiment(tmp_path / "experiments.jsonl", record)


@pytest.mark.parametrize("value", [
    None, [], "unknown", {"status": "  "}, {"commission": None},
    {"status": "UNKNOWN", "reason": "not canonical"},
    {"status": "UNVERIFIED"},
    {"status": "UNVERIFIED", "reason": "scenario only", "unsupported": "field"},
])
def test_ledger_requires_canonical_costs_provenance(tmp_path, value):
    record = sample_record()
    record["costs"] = value
    with pytest.raises(ExperimentLedgerError, match="costs"):
        append_experiment(tmp_path / "experiments.jsonl", record)


def verified_costs(**changes):
    evidence = {
        "status": "VERIFIED",
        "source_id": "broker-schedule-2026",
        "document_sha256": "d" * 64,
        "effective_from": "2026-01-01",
        "effective_to": "2026-12-31",
        "instrument": "XAUUSD.",
        "account_type": "AronMarkets-Demo Standard",
        "currency": "USD",
        "spread_basis": "floating broker quote",
        "spread_unit": "price points",
        "commission_basis": "per lot per side",
        "commission_unit": "USD",
        "slippage_basis": "measured execution deviation",
        "slippage_unit": "price points",
    }
    evidence.update(changes)
    return evidence


def test_ledger_accepts_complete_structured_cost_provenance(tmp_path):
    record = sample_record()
    record["costs"] = verified_costs()
    result = append_experiment(tmp_path / "experiments.jsonl", record)
    assert len(result["record_sha256"]) == 64


@pytest.mark.parametrize("changes", [
    {"document_sha256": "not-a-hash"},
    {"effective_from": "2027-01-01", "effective_to": "2026-01-01"},
    {"effective_from": "20260101"},
    {"source_id": ""},
    {"commission_unit": ""},
    {"unsupported": "field"},
])
def test_ledger_rejects_incomplete_or_malformed_verified_cost_provenance(tmp_path, changes):
    record = sample_record()
    record["costs"] = verified_costs(**changes)
    with pytest.raises(ExperimentLedgerError, match="costs"):
        append_experiment(tmp_path / "experiments.jsonl", record)
