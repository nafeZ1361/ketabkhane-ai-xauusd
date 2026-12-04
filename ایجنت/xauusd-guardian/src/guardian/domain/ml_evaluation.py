"""Pre-registered model-evaluation protocol contracts; no model training here."""
from __future__ import annotations

from dataclasses import dataclass


class MLEvaluationContractError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class MLEvaluationProtocol:
    protocol_id: str
    baseline_id: str
    dataset_sha256: str
    feature_version: str
    train_stop: int
    validation_start: int
    validation_stop: int
    oos_start: int
    oos_stop: int
    embargo_bars: int
    cost_provenance: str
    final_oos_evaluations: int = 1
    preprocessing_fit_scope: str = "TRAIN_ONLY"

    def __post_init__(self) -> None:
        for name in ("protocol_id", "baseline_id", "feature_version", "cost_provenance"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise MLEvaluationContractError(f"{name} is required as a non-empty string")
        if not isinstance(self.dataset_sha256, str) or len(self.dataset_sha256) != 64:
            raise MLEvaluationContractError("dataset_sha256 must be a 64-character SHA-256 string")
        try:
            int(self.dataset_sha256, 16)
        except ValueError as exc:
            raise MLEvaluationContractError("dataset_sha256 must be hexadecimal") from exc
        indices = (self.train_stop, self.validation_start, self.validation_stop,
                   self.oos_start, self.oos_stop, self.embargo_bars)
        if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in indices):
            raise MLEvaluationContractError("split indices and embargo must be non-negative integers")
        if self.train_stop == 0:
            raise MLEvaluationContractError("training window must be non-empty")
        if not (self.train_stop <= self.validation_start < self.validation_stop
                <= self.oos_start < self.oos_stop):
            raise MLEvaluationContractError("train/validation/OOS windows must be ordered and non-empty")
        if self.validation_start - self.train_stop < self.embargo_bars:
            raise MLEvaluationContractError("train-validation embargo is too short")
        if self.oos_start - self.validation_stop < self.embargo_bars:
            raise MLEvaluationContractError("validation-OOS embargo is too short")
        if (isinstance(self.final_oos_evaluations, bool)
                or not isinstance(self.final_oos_evaluations, int)
                or self.final_oos_evaluations != 1):
            raise MLEvaluationContractError("final OOS evaluation must be pre-registered exactly once")
        if self.preprocessing_fit_scope != "TRAIN_ONLY":
            raise MLEvaluationContractError("preprocessing must be fitted on training data only")

    def as_dict(self) -> dict[str, object]:
        return {
            "protocol_id": self.protocol_id, "baseline_id": self.baseline_id,
            "dataset_sha256": self.dataset_sha256, "feature_version": self.feature_version,
            "train_stop": self.train_stop, "validation_start": self.validation_start,
            "validation_stop": self.validation_stop, "oos_start": self.oos_start,
            "oos_stop": self.oos_stop, "embargo_bars": self.embargo_bars,
            "cost_provenance": self.cost_provenance,
            "final_oos_evaluations": self.final_oos_evaluations,
            "preprocessing_fit_scope": self.preprocessing_fit_scope,
        }
