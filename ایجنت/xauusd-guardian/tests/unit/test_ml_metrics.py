import pytest

from guardian.domain.ml_metrics import MLMetricsError, evaluate_binary_predictions


def test_binary_metrics_are_deterministic_and_include_calibration():
    result = evaluate_binary_predictions(
        [0, 1, 1, 0], [0.1, 0.9, 0.8, 0.2], threshold=0.5,
    )
    assert result.observations == 4
    assert result.positives == result.negatives == 2
    assert (result.true_positive, result.false_positive, result.true_negative, result.false_negative) == (2, 0, 2, 0)
    assert result.accuracy == 1.0
    assert result.balanced_accuracy == 1.0
    assert result.brier_score == pytest.approx(0.025)
    assert result.expected_calibration_error == pytest.approx(0.15)
    assert result.as_dict() == evaluate_binary_predictions(
        [0, 1, 1, 0], [0.1, 0.9, 0.8, 0.2], threshold=0.5,
    ).as_dict()


def test_metrics_handle_missing_predicted_classes_without_division_errors():
    result = evaluate_binary_predictions([0, 0, 1], [0.1, 0.2, 0.4], threshold=0.9)
    assert result.true_positive == result.false_positive == 0
    assert result.recall == 0.0
    assert result.precision == 0.0
    assert 0.0 <= result.expected_calibration_error <= 1.0


@pytest.mark.parametrize("labels, probabilities, threshold, bins", [
    ([], [], 0.5, 10),
    ([0, 1], [0.2], 0.5, 10),
    ([0, 2], [0.2, 0.8], 0.5, 10),
    ([False, 1], [0.2, 0.8], 0.5, 10),
    ([0, 1], [0.2, float("nan")], 0.5, 10),
    ([0, 1], [0.2, 1.1], 0.5, 10),
    ([0, 1], [0.2, 0.8], float("inf"), 10),
    ([0, 1], [0.2, 0.8], 0.5, 1),
])
def test_metrics_reject_invalid_inputs(labels, probabilities, threshold, bins):
    with pytest.raises(MLMetricsError):
        evaluate_binary_predictions(
            labels, probabilities, threshold=threshold, calibration_bins=bins,
        )
