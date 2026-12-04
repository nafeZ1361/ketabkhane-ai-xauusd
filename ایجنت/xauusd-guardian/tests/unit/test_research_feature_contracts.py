from datetime import datetime, timedelta, timezone

import pytest

from guardian.domain.research_features import (
    FeatureContractError, FeatureObservation, FeatureRow, validate_feature_rows,
)


def test_feature_row_accepts_closed_past_data_and_normalizes_output():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    row = FeatureRow(t + timedelta(minutes=5), (
        FeatureObservation("ema_gap", 1.25, t, "M5"),
    ), "features-v1")
    assert row.as_dict()["features"]["ema_gap"]["value"] == 1.25


def test_rejects_future_forming_duplicate_and_nonfinite_features():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(FeatureContractError, match="future"):
        FeatureRow(t, (FeatureObservation("future", 1.0, t + timedelta(seconds=1), "M5"),), "v1")
    with pytest.raises(FeatureContractError, match="forming"):
        FeatureRow(t, (FeatureObservation("forming", 1.0, t, "M5", False),), "v1")
    with pytest.raises(FeatureContractError, match="duplicate"):
        FeatureRow(t + timedelta(minutes=5), (FeatureObservation("x", 1, t, "M5"),
                       FeatureObservation("x", 2, t + timedelta(minutes=4), "M1")), "v1")
    with pytest.raises(FeatureContractError):
        FeatureObservation("nan", float("nan"), t, "M1")


def test_rows_require_strict_time_and_stable_feature_schema():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    a = FeatureRow(t + timedelta(minutes=1), (FeatureObservation("x", 1, t, "M1"),), "v1")
    b = FeatureRow(t + timedelta(minutes=2), (FeatureObservation("y", 1, t, "M1"),), "v1")
    with pytest.raises(FeatureContractError, match="schema"):
        validate_feature_rows((a, b))
    with pytest.raises(FeatureContractError, match="increasing"):
        validate_feature_rows((a, a))


def test_rows_require_stable_feature_version():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    a = FeatureRow(t + timedelta(minutes=1), (FeatureObservation("x", 1, t, "M1"),), "v1")
    b = FeatureRow(t + timedelta(minutes=2), (FeatureObservation("x", 2, t, "M1"),), "v2")
    with pytest.raises(FeatureContractError, match="version"):
        validate_feature_rows((a, b))

def test_rejects_non_datetime_timestamp_inputs():
    with pytest.raises(FeatureContractError):
        FeatureObservation("bad-time", 1.0, "2026-01-01", "M1")  # type: ignore[arg-type]
    with pytest.raises(FeatureContractError):
        FeatureRow("2026-01-01", (), "v1")  # type: ignore[arg-type]


def test_source_timeframe_must_be_closed_by_decision_time():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    with pytest.raises(FeatureContractError, match="not closed"):
        FeatureRow(
            t + timedelta(minutes=5),
            (FeatureObservation("m5", 1.0, t + timedelta(minutes=1), "M5"),),
            "v1",
        )
    with pytest.raises(FeatureContractError, match="timeframe"):
        FeatureObservation("unknown", 1.0, t, "M2")
