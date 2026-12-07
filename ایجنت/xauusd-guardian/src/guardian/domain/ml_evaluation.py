"""Pre-registered model-evaluation protocol contracts; no model training here."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re


class MLEvaluationContractError(ValueError):
    pass


_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_COST_PROVENANCE_KEYS = {
    "status", "reason", "source_id", "document_sha256", "effective_from",
    "effective_to", "instrument", "account_type", "currency",
    "spread_basis", "spread_unit", "commission_basis", "commission_unit",
    "slippage_basis", "slippage_unit",
}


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
    cost_provenance: dict[str, str]
    final_oos_evaluations: int = 1
    preprocessing_fit_scope: str = "TRAIN_ONLY"

    def __post_init__(self) -> None:
        for name in ("protocol_id", "baseline_id", "feature_version"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise MLEvaluationContractError(f"{name} is required as a non-empty string")
        if not isinstance(self.dataset_sha256, str) or not _SHA256_RE.fullmatch(self.dataset_sha256):
            raise MLEvaluationContractError("dataset_sha256 must be a lowercase 64-character SHA-256 string")
        self._validate_cost_provenance()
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

    def _validate_cost_provenance(self) -> None:
        evidence = self.cost_provenance
        if not isinstance(evidence, dict) or any(
            not isinstance(key, str) or not isinstance(value, str) or not value.strip()
            for key, value in evidence.items()
        ):
            raise MLEvaluationContractError("cost_provenance must be an object of non-empty string fields")
        if set(evidence) - _COST_PROVENANCE_KEYS:
            raise MLEvaluationContractError("cost_provenance contains unsupported fields")
        status = evidence.get("status")
        if status == "UNVERIFIED":
            if not evidence.get("reason"):
                raise MLEvaluationContractError("UNVERIFIED cost provenance requires a reason")
            return
        if status != "VERIFIED":
            raise MLEvaluationContractError("cost_provenance.status must be VERIFIED or UNVERIFIED")
        required = _COST_PROVENANCE_KEYS - {"status", "reason"}
        missing = required - set(evidence)
        if missing:
            raise MLEvaluationContractError(
                "VERIFIED cost provenance is missing: " + ", ".join(sorted(missing))
            )
        if not _SHA256_RE.fullmatch(evidence["document_sha256"]):
            raise MLEvaluationContractError("cost provenance document_sha256 must be lowercase SHA-256")
        try:
            effective_from = date.fromisoformat(evidence["effective_from"])
            effective_to = date.fromisoformat(evidence["effective_to"])
        except ValueError as exc:
            raise MLEvaluationContractError("cost provenance effective dates must use YYYY-MM-DD") from exc
        if effective_from > effective_to:
            raise MLEvaluationContractError("cost provenance effective date range is reversed")

    def as_dict(self) -> dict[str, object]:
        return {
            "protocol_id": self.protocol_id, "baseline_id": self.baseline_id,
            "dataset_sha256": self.dataset_sha256, "feature_version": self.feature_version,
            "train_stop": self.train_stop, "validation_start": self.validation_start,
            "validation_stop": self.validation_stop, "oos_start": self.oos_start,
            "oos_stop": self.oos_stop, "embargo_bars": self.embargo_bars,
            "cost_provenance": dict(self.cost_provenance),
            "final_oos_evaluations": self.final_oos_evaluations,
            "preprocessing_fit_scope": self.preprocessing_fit_scope,
        }
