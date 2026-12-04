from datetime import datetime, timedelta, timezone

import pytest

from guardian.domain.research_splits import TemporalSplitError
from guardian.domain.walk_forward import expanding_walk_forward


def times(n: int):
    start = datetime(2020, 1, 1, tzinfo=timezone.utc)
    return [start + timedelta(minutes=i) for i in range(n)]


def test_expanding_walk_forward_is_chronological_and_deterministic():
    result = expanding_walk_forward(times(1000), max_folds=3)
    assert result == expanding_walk_forward(times(1000), max_folds=3)
    assert len(result) == 3
    assert result[0].train_start == result[1].train_start == 0
    assert result[1].train_stop > result[0].train_stop
    for fold in result:
        assert fold.train_stop <= fold.validation_start
        assert fold.validation_stop <= fold.test_start
        assert fold.test_stop <= 1000


def test_walk_forward_embargo_is_applied_between_every_partition():
    folds = expanding_walk_forward(times(1000), embargo_bars=7, max_folds=1)
    fold = folds[0]
    assert fold.validation_start - fold.train_stop == 7
    assert fold.test_start - fold.validation_stop == 7


def test_walk_forward_rejects_bad_time_order_and_short_series():
    with pytest.raises(TemporalSplitError):
        expanding_walk_forward(times(1000)[::-1])
    with pytest.raises(TemporalSplitError):
        expanding_walk_forward(times(10), initial_train_fraction=.8,
                               validation_fraction=.1, test_fraction=.5)


@pytest.mark.parametrize("kwargs", [
    {"step_fraction": 0}, {"validation_fraction": 1.0},
    {"embargo_bars": -1}, {"max_folds": 0},
])
def test_walk_forward_rejects_invalid_configuration(kwargs):
    with pytest.raises(TemporalSplitError):
        expanding_walk_forward(times(1000), **kwargs)

def test_walk_forward_rejects_nonfinite_fractions():
    with pytest.raises(TemporalSplitError):
        expanding_walk_forward(times(1000), step_fraction=float("nan"))


def test_walk_forward_rejects_overlapping_oos_test_windows():
    with pytest.raises(TemporalSplitError, match="overlapping OOS"):
        expanding_walk_forward(
            times(1000), test_fraction=0.20, step_fraction=0.10,
        )


def test_walk_forward_oos_windows_do_not_overlap():
    folds = expanding_walk_forward(times(1000), test_fraction=0.10, step_fraction=0.10)
    for previous, current in zip(folds, folds[1:]):
        assert previous.test_stop <= current.test_start
