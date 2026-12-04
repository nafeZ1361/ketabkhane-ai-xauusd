from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from guardian.domain.purged_splits import purged_chronological_split
from guardian.domain.research_splits import TemporalSplitError


def stamps(count: int) -> list[datetime]:
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return [start + timedelta(minutes=i) for i in range(count)]


def test_purged_split_removes_labels_crossing_validation_and_test_boundaries():
    times = stamps(100)
    ends: list[int | None] = [i + 1 if i < 99 else None for i in range(100)]
    ends[56] = 59  # training label reaches the validation boundary
    ends[77] = 80  # validation label reaches the test boundary
    result = purged_chronological_split(times, ends, embargo_bars=2)
    boundaries = result.boundaries

    assert all(ends[i] < boundaries.validation_start for i in result.train_indices)
    assert all(ends[i] < boundaries.test_start for i in result.validation_indices)
    assert all(ends[i] is not None for i in result.test_indices)
    assert result.train_boundary_purged == 1
    assert result.validation_boundary_purged == 1
    assert result.incomplete_test_dropped == 1
    assert result.test_indices[-1] == 98


def test_purged_split_handles_variable_label_horizons():
    ends: list[int | None] = [min(i + (2 if i % 2 else 5), 99) for i in range(100)]
    ends[-1] = None
    result = purged_chronological_split(stamps(100), ends)
    assert all(ends[i] < result.boundaries.validation_start for i in result.train_indices)
    assert all(ends[i] < result.boundaries.test_start for i in result.validation_indices)


def test_purged_split_is_deterministic_and_serializable():
    times = stamps(100)
    ends = [i + 1 if i < 99 else None for i in range(100)]
    first = purged_chronological_split(times, ends)
    second = purged_chronological_split(times, ends)
    assert first == second
    assert first.as_dict()["boundaries"] == first.boundaries.as_dict()


@pytest.mark.parametrize(
    "ends",
    [
        [i + 1 for i in range(99)],  # wrong length
        [i for i in range(100)],  # label does not consume a future bar
        [i + 1 for i in range(99)] + [100],  # outside dataset
        [i + 1 for i in range(99)] + [True],  # bool is not an index
        [i + 1 for i in range(99)] + [1.5],  # float is not an index
    ],
)
def test_purged_split_rejects_malformed_label_end_indices(ends):
    with pytest.raises(TemporalSplitError):
        purged_chronological_split(stamps(100), ends)


def test_purged_split_rejects_empty_partition_after_purging():
    ends = [99 if i < 60 else (i + 1 if i < 99 else None) for i in range(100)]
    with pytest.raises(TemporalSplitError, match="empty"):
        purged_chronological_split(stamps(100), ends)


def test_purged_split_rejects_non_sequence_label_indices():
    with pytest.raises(TemporalSplitError, match="ordered sequence"):
        purged_chronological_split(stamps(100), "not-an-index-sequence")


def test_purged_expanding_walk_forward_purges_every_fold_boundary():
    from guardian.domain.purged_splits import purged_expanding_walk_forward

    times = stamps(200)
    ends: list[int | None] = [i + 1 if i < 199 else None for i in range(200)]
    ends[79] = 82  # first-fold training label reaches validation boundary
    ends[101] = 104  # first-fold validation label reaches test boundary
    folds = purged_expanding_walk_forward(
        times,
        ends,
        initial_train_fraction=0.40,
        validation_fraction=0.10,
        test_fraction=0.10,
        step_fraction=0.10,
        embargo_bars=2,
    )

    assert len(folds) == 4
    for fold in folds:
        boundary = fold.boundaries
        assert all(ends[i] < boundary.validation_start for i in fold.train_indices)
        assert all(ends[i] < boundary.test_start for i in fold.validation_indices)
        assert all(ends[i] is not None for i in fold.test_indices)
        assert fold.train_indices and fold.validation_indices and fold.test_indices
    assert folds[0].train_boundary_purged == 1
    assert folds[0].validation_boundary_purged == 1
    assert folds[-1].incomplete_test_dropped == 1


def test_purged_walk_forward_rejects_empty_post_purge_partition():
    from guardian.domain.purged_splits import purged_expanding_walk_forward

    ends: list[int | None] = [199 if i < 80 else (i + 1 if i < 199 else None) for i in range(200)]
    with pytest.raises(TemporalSplitError, match="empty partition"):
        purged_expanding_walk_forward(
            stamps(200),
            ends,
            initial_train_fraction=0.40,
            validation_fraction=0.10,
            test_fraction=0.10,
            step_fraction=0.10,
        )
