from __future__ import annotations

import pytest

from guardian.domain.ml_evaluation import MLEvaluationContractError, MLEvaluationProtocol


def valid_protocol(**overrides: object) -> MLEvaluationProtocol:
    values: dict[str, object] = {
        "protocol_id": "exp-001",
        "baseline_id": "ema-reference",
        "dataset_sha256": "a" * 64,
        "feature_version": "closed-bars-v1",
        "train_stop": 60,
        "validation_start": 65,
        "validation_stop": 80,
        "oos_start": 85,
        "oos_stop": 100,
        "embargo_bars": 5,
        "cost_provenance": {"status": "UNVERIFIED", "reason": "Broker schedule not independently documented"},
    }
    values.update(overrides)
    return MLEvaluationProtocol(**values)  # type: ignore[arg-type]


def verified_cost_provenance() -> dict[str, str]:
    return {
        "status": "VERIFIED",
        "source_id": "broker-document-001",
        "document_sha256": "b" * 64,
        "effective_from": "2026-01-01",
        "effective_to": "2026-12-31",
        "instrument": "XAUUSD.",
        "account_type": "DEMO-Standard",
        "currency": "USD",
        "spread_basis": "documented floating-spread method",
        "spread_unit": "price units",
        "commission_basis": "documented per-lot round-turn schedule",
        "commission_unit": "USD per lot per round turn",
        "slippage_basis": "explicitly modelled from measured execution data",
        "slippage_unit": "price units",
    }


def test_valid_protocol_is_accepted_and_serializable() -> None:
    result = valid_protocol().as_dict()
    assert result["final_oos_evaluations"] == 1
    assert result["preprocessing_fit_scope"] == "TRAIN_ONLY"
    assert result["cost_provenance"]["status"] == "UNVERIFIED"  # type: ignore[index]


@pytest.mark.parametrize("value", [123, None, ""])
def test_dataset_hash_requires_a_sha256_string(value: object) -> None:
    with pytest.raises(MLEvaluationContractError, match="SHA-256"):
        valid_protocol(dataset_sha256=value)


@pytest.mark.parametrize("value", [True, 1.0, 0, 2, "1"])
def test_final_oos_evaluation_count_must_be_exact_integer_one(value: object) -> None:
    with pytest.raises(MLEvaluationContractError, match="exactly once"):
        valid_protocol(final_oos_evaluations=value)


def test_training_window_must_be_nonempty() -> None:
    with pytest.raises(MLEvaluationContractError, match="training window"):
        valid_protocol(train_stop=0, validation_start=5, validation_stop=20,
                       oos_start=25, oos_stop=40, embargo_bars=5)


@pytest.mark.parametrize("field", ["protocol_id", "baseline_id", "feature_version"])
def test_required_identity_fields_must_be_nonblank_strings(field: str) -> None:
    with pytest.raises(MLEvaluationContractError, match=field):
        valid_protocol(**{field: "   "})


@pytest.mark.parametrize("value", [
    "documented-standard-schedule",
    None,
    [],
    {"status": "UNKNOWN", "reason": "not classified"},
    {"status": "UNVERIFIED"},
    {"status": "VERIFIED", "source_id": "source-only"},
    {"status": "VERIFIED", **{**verified_cost_provenance(), "document_sha256": "z" * 64}},
    {"status": "VERIFIED", **{**verified_cost_provenance(), "unexpected": "field"}},
    {"status": "VERIFIED", **{**verified_cost_provenance(), "commission_unit": "  "}},
])
def test_cost_provenance_rejects_unverifiable_or_malformed_values(value: object) -> None:
    with pytest.raises(MLEvaluationContractError, match="cost_provenance|cost provenance|UNVERIFIED|VERIFIED"):
        valid_protocol(cost_provenance=value)


def test_verified_cost_provenance_requires_document_identity_scope_and_units() -> None:
    protocol = valid_protocol(cost_provenance=verified_cost_provenance())
    assert protocol.as_dict()["cost_provenance"]["status"] == "VERIFIED"  # type: ignore[index]


@pytest.mark.parametrize("field,value", [
    ("effective_from", "2026-1-1"),
    ("effective_to", "not-a-date"),
])
def test_verified_cost_provenance_requires_iso_dates(field: str, value: str) -> None:
    evidence = verified_cost_provenance()
    evidence[field] = value
    with pytest.raises(MLEvaluationContractError, match="effective dates"):
        valid_protocol(cost_provenance=evidence)


def test_verified_cost_provenance_rejects_reversed_effective_dates() -> None:
    evidence = verified_cost_provenance()
    evidence["effective_from"] = "2027-01-01"
    with pytest.raises(MLEvaluationContractError, match="date range"):
        valid_protocol(cost_provenance=evidence)


def test_cost_provenance_rejects_non_string_and_blank_fields() -> None:
    with pytest.raises(MLEvaluationContractError, match="non-empty string"):
        valid_protocol(cost_provenance={"status": "UNVERIFIED", "reason": "ok", "source_id": 7})
    with pytest.raises(MLEvaluationContractError, match="non-empty string"):
        valid_protocol(cost_provenance={"status": "UNVERIFIED", "reason": "  "})
