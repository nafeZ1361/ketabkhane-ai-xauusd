from __future__ import annotations

from dataclasses import replace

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
        "cost_provenance": "documented-standard-schedule",
    }
    values.update(overrides)
    return MLEvaluationProtocol(**values)  # type: ignore[arg-type]


def test_valid_protocol_is_accepted_and_serializable() -> None:
    protocol = valid_protocol()
    assert protocol.as_dict()["final_oos_evaluations"] == 1
    assert protocol.as_dict()["preprocessing_fit_scope"] == "TRAIN_ONLY"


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


@pytest.mark.parametrize("field", ["protocol_id", "baseline_id", "feature_version", "cost_provenance"])
def test_required_identity_and_provenance_fields_must_be_nonblank_strings(field: str) -> None:
    with pytest.raises(MLEvaluationContractError, match=field):
        valid_protocol(**{field: "   "})
