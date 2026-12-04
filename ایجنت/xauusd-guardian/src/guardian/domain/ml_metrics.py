"""Dependency-free binary classification metrics for pre-registered research.

Threshold selection must happen on validation data and be frozen before OOS.
This module scores supplied labels/probabilities only; it does not train models,
select features, tune thresholds, or authorize a trading decision.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log
from typing import Sequence


class MLMetricsError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class BinaryClassificationMetrics:
    observations: int
    positives: int
    negatives: int
    true_positive: int
    false_positive: int
    true_negative: int
    false_negative: int
    threshold: float
    accuracy: float
    precision: float
    recall: float
    specificity: float
    f1: float
    balanced_accuracy: float
    brier_score: float
    log_loss: float
    expected_calibration_error: float

    def as_dict(self) -> dict[str, int | float]:
        return {
            "observations": self.observations,
            "positives": self.positives,
            "negatives": self.negatives,
            "true_positive": self.true_positive,
            "false_positive": self.false_positive,
            "true_negative": self.true_negative,
            "false_negative": self.false_negative,
            "threshold": self.threshold,
            "accuracy": self.accuracy,
            "precision": self.precision,
            "recall": self.recall,
            "specificity": self.specificity,
            "f1": self.f1,
            "balanced_accuracy": self.balanced_accuracy,
            "brier_score": self.brier_score,
            "log_loss": self.log_loss,
            "expected_calibration_error": self.expected_calibration_error,
        }


def evaluate_binary_predictions(
    y_true: Sequence[int],
    positive_probabilities: Sequence[float],
    *,
    threshold: float,
    calibration_bins: int = 10,
) -> BinaryClassificationMetrics:
    """Score one frozen binary prediction set without fitting or tuning anything."""
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not isfinite(threshold) or not 0 <= threshold <= 1:
        raise MLMetricsError("threshold must be a finite number in [0, 1]")
    if isinstance(calibration_bins, bool) or not isinstance(calibration_bins, int) or calibration_bins < 2:
        raise MLMetricsError("calibration_bins must be an integer >= 2")
    if len(y_true) == 0 or len(y_true) != len(positive_probabilities):
        raise MLMetricsError("labels and probabilities must be non-empty and have equal length")

    labels: list[int] = []
    probabilities: list[float] = []
    for index, (label, probability) in enumerate(zip(y_true, positive_probabilities)):
        if isinstance(label, bool) or not isinstance(label, int) or label not in (0, 1):
            raise MLMetricsError(f"label at index {index} must be integer 0 or 1")
        if isinstance(probability, bool) or not isinstance(probability, (int, float)) or not isfinite(probability) or not 0 <= probability <= 1:
            raise MLMetricsError(f"probability at index {index} must be finite and in [0, 1]")
        labels.append(label)
        probabilities.append(float(probability))

    tp = fp = tn = fn = 0
    brier_total = 0.0
    loss_total = 0.0
    bin_counts = [0] * calibration_bins
    bin_probability = [0.0] * calibration_bins
    bin_outcome = [0.0] * calibration_bins
    epsilon = 1e-15
    for label, probability in zip(labels, probabilities):
        predicted = int(probability >= threshold)
        if label == 1 and predicted == 1:
            tp += 1
        elif label == 0 and predicted == 1:
            fp += 1
        elif label == 0 and predicted == 0:
            tn += 1
        else:
            fn += 1
        brier_total += (probability - label) ** 2
        clipped = min(1.0 - epsilon, max(epsilon, probability))
        loss_total -= label * log(clipped) + (1 - label) * log(1.0 - clipped)
        bucket = min(int(probability * calibration_bins), calibration_bins - 1)
        bin_counts[bucket] += 1
        bin_probability[bucket] += probability
        bin_outcome[bucket] += label

    total = len(labels)
    positives = sum(labels)
    negatives = total - positives
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / positives if positives else 0.0
    specificity = tn / negatives if negatives else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    accuracy = (tp + tn) / total
    balanced = (recall + specificity) / 2.0
    ece = 0.0
    for count, probability_sum, outcome_sum in zip(bin_counts, bin_probability, bin_outcome):
        if count:
            ece += count / total * abs(probability_sum / count - outcome_sum / count)

    return BinaryClassificationMetrics(
        observations=total, positives=positives, negatives=negatives,
        true_positive=tp, false_positive=fp, true_negative=tn, false_negative=fn,
        threshold=float(threshold), accuracy=accuracy, precision=precision,
        recall=recall, specificity=specificity, f1=f1,
        balanced_accuracy=balanced, brier_score=brier_total / total,
        log_loss=loss_total / total, expected_calibration_error=ece,
    )
