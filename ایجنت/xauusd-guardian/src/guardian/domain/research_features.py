"""Typed, no-look-ahead market feature contracts for research pipelines."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import isfinite


class FeatureContractError(ValueError):
    pass


_TIMEFRAME_MINUTES = {"M1": 1, "M5": 5, "M15": 15, "H1": 60, "H4": 240}


@dataclass(frozen=True, slots=True)
class FeatureObservation:
    """One feature; source_time_utc is the source bar's opening timestamp."""
    name: str
    value: float
    source_time_utc: datetime
    timeframe: str
    source_bar_closed: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise FeatureContractError("feature name is required")
        if not isinstance(self.timeframe, str) or self.timeframe not in _TIMEFRAME_MINUTES:
            raise FeatureContractError("timeframe must be one of M1, M5, M15, H1, or H4")
        if isinstance(self.value, bool) or not isinstance(self.value, (int, float)) or not isfinite(float(self.value)):
            raise FeatureContractError("feature value must be finite numeric")
        if not isinstance(self.source_time_utc, datetime) or self.source_time_utc.tzinfo is None or self.source_time_utc.utcoffset() is None:
            raise FeatureContractError("source_time_utc must be timezone-aware")
        if not isinstance(self.source_bar_closed, bool):
            raise FeatureContractError("source_bar_closed must be bool")


@dataclass(frozen=True, slots=True)
class FeatureRow:
    """Feature values available at one decision time, after source bars close."""

    decision_time_utc: datetime
    observations: tuple[FeatureObservation, ...]
    feature_version: str

    def __post_init__(self) -> None:
        if not isinstance(self.decision_time_utc, datetime) or self.decision_time_utc.tzinfo is None or self.decision_time_utc.utcoffset() is None:
            raise FeatureContractError("decision_time_utc must be timezone-aware")
        if not isinstance(self.feature_version, str) or not self.feature_version.strip():
            raise FeatureContractError("feature_version is required")
        if not isinstance(self.observations, tuple) or not self.observations:
            raise FeatureContractError("observations must be a non-empty tuple")
        names: set[str] = set()
        decision = self.decision_time_utc.astimezone(timezone.utc)
        for item in self.observations:
            if not isinstance(item, FeatureObservation):
                raise FeatureContractError("observations must contain FeatureObservation values")
            if item.name in names:
                raise FeatureContractError(f"duplicate feature name: {item.name}")
            names.add(item.name)
            if not item.source_bar_closed:
                raise FeatureContractError(f"feature {item.name} uses a forming bar")
            source_time = item.source_time_utc.astimezone(timezone.utc)
            if source_time > decision:
                raise FeatureContractError(f"feature {item.name} uses future data")
            bar_close = source_time + timedelta(minutes=_TIMEFRAME_MINUTES[item.timeframe])
            if bar_close > decision:
                raise FeatureContractError(f"feature {item.name} source bar was not closed at decision time")

    def as_dict(self) -> dict[str, object]:
        return {
            "decision_time_utc": self.decision_time_utc.astimezone(timezone.utc).isoformat(),
            "feature_version": self.feature_version,
            "features": {
                item.name: {
                    "value": float(item.value),
                    "source_time_utc": item.source_time_utc.astimezone(timezone.utc).isoformat(),
                    "timeframe": item.timeframe,
                }
                for item in self.observations
            },
        }


def validate_feature_rows(rows: tuple[FeatureRow, ...]) -> None:
    """Validate strict chronological decision times and stable feature schema."""
    if not rows:
        raise FeatureContractError("feature rows must not be empty")
    previous: datetime | None = None
    schema: frozenset[str] | None = None
    feature_version: str | None = None
    for row in rows:
        decision = row.decision_time_utc.astimezone(timezone.utc)
        if previous is not None and decision <= previous:
            raise FeatureContractError("decision times must be strictly increasing")
        current_schema = frozenset(item.name for item in row.observations)
        if schema is None:
            schema = current_schema
            feature_version = row.feature_version
        elif current_schema != schema:
            raise FeatureContractError("feature schema changed within dataset")
        elif row.feature_version != feature_version:
            raise FeatureContractError("feature version changed within dataset")
        previous = decision
