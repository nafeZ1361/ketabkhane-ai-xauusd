import pytest

from guardian.domain.ml_evaluation import MLEvaluationContractError, MLEvaluationProtocol


def protocol(**changes):
    values = dict(
        protocol_id="protocol-001", baseline_id="ema-baseline-v1",
        dataset_sha256="a" * 64, feature_version="features-v1",
        train_stop=600, validation_start=610, validation_stop=800,
        oos_start=810, oos_stop=1000, embargo_bars=10,
        cost_provenance={
            "status": "UNVERIFIED",
            "reason": "Scenario-only costs; no independently verified broker schedule",
        },
    )
    values.update(changes)
    return MLEvaluationProtocol(**values)


def test_protocol_accepts_ordered_splits_and_train_only_preprocessing():
    assert protocol().as_dict()["final_oos_evaluations"] == 1
    assert protocol().as_dict()["cost_provenance"]["status"] == "UNVERIFIED"


@pytest.mark.parametrize("changes", [
    {"validation_start": 605},
    {"oos_start": 805},
    {"final_oos_evaluations": 2},
    {"preprocessing_fit_scope": "ALL_DATA"},
    {"dataset_sha256": "bad"},
    {"train_stop": 700, "validation_start": 600},
    {"cost_provenance": "UNVERIFIED_SCENARIO_ONLY"},
])
def test_protocol_rejects_leakage_or_invalid_provenance(changes):
    with pytest.raises(MLEvaluationContractError):
        protocol(**changes)
