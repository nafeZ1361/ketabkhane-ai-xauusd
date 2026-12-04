from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from guardian.domain.research_splits import TemporalSplitError, chronological_split


def stamps(count: int) -> list[datetime]:
    start = datetime(2020, 1, 1, tzinfo=timezone.utc)
    return [start + timedelta(minutes=i) for i in range(count)]


def test_chronological_split_is_ordered_disjoint_and_deterministic() -> None:
    values = stamps(100)
    first = chronological_split(values)
    second = chronological_split(values)
    assert first == second
    assert (first.train_start, first.train_stop) == (0, 60)
    assert (first.validation_start, first.validation_stop) == (60, 80)
    assert (first.test_start, first.test_stop) == (80, 100)
    assert first.train_stop <= first.validation_start
    assert first.validation_stop <= first.test_start


def test_embargo_excludes_observations_between_partitions() -> None:
    result = chronological_split(stamps(100), embargo_bars=3)
    assert result.validation_start - result.train_stop == 3
    assert result.test_start - result.validation_stop == 3
    assert result.test_stop == 100


def test_timezone_offsets_are_normalized_for_order_validation() -> None:
    utc = datetime(2024, 1, 1, tzinfo=timezone.utc)
    plus_one = timezone(timedelta(hours=1))
    values = [utc + timedelta(minutes=i) for i in range(10)]
    values[1] = (utc + timedelta(minutes=1)).astimezone(plus_one)
    assert chronological_split(values).total_bars == 10


@pytest.mark.parametrize(
    "values",
    [
        [datetime(2020, 1, 1), datetime(2020, 1, 2)],
        [datetime(2020, 1, 2, tzinfo=timezone.utc), datetime(2020, 1, 1, tzinfo=timezone.utc)],
        [datetime(2020, 1, 1, tzinfo=timezone.utc)] * 2,
    ],
)
def test_rejects_naive_duplicate_and_out_of_order_timestamps(values: list[datetime]) -> None:
    with pytest.raises(TemporalSplitError):
        chronological_split(values)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"train_fraction": 0.7, "validation_fraction": 0.2, "test_fraction": 0.2},
        {"train_fraction": 0, "validation_fraction": 0.5, "test_fraction": 0.5},
        {"embargo_bars": -1},
        {"embargo_bars": True},
    ],
)
def test_rejects_invalid_split_configuration(kwargs: dict[str, object]) -> None:
    with pytest.raises(TemporalSplitError):
        chronological_split(stamps(100), **kwargs)


def test_rejects_too_small_series_or_empty_partitions() -> None:
    with pytest.raises(TemporalSplitError):
        chronological_split([])
    with pytest.raises(TemporalSplitError):
        chronological_split(stamps(5), embargo_bars=2)
    with pytest.raises(TemporalSplitError):
        chronological_split(stamps(3), train_fraction=0.98, validation_fraction=0.01, test_fraction=0.01)
