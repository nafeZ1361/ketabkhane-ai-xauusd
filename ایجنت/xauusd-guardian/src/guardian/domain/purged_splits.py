"""Label-horizon-aware purged chronological splits for time-series ML.

Each label_end_index is the final positional bar consumed by that sample's
forward label. A sample is retained in a partition only when its full label
window ends before the next partition begins. None marks an incomplete label.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from guardian.domain.research_splits import TemporalSplit, TemporalSplitError, chronological_split
from guardian.domain.walk_forward import WalkForwardFold, expanding_walk_forward


@dataclass(frozen=True, slots=True)
class PurgedTemporalSplit:
    """Retained sample indices plus the raw chronological partition boundaries."""

    boundaries: TemporalSplit
    train_indices: tuple[int, ...]
    validation_indices: tuple[int, ...]
    test_indices: tuple[int, ...]
    train_boundary_purged: int
    validation_boundary_purged: int
    incomplete_train_dropped: int
    incomplete_validation_dropped: int
    incomplete_test_dropped: int

    def as_dict(self) -> dict[str, object]:
        return {
            "boundaries": self.boundaries.as_dict(),
            "train_indices": list(self.train_indices),
            "validation_indices": list(self.validation_indices),
            "test_indices": list(self.test_indices),
            "train_boundary_purged": self.train_boundary_purged,
            "validation_boundary_purged": self.validation_boundary_purged,
            "incomplete_train_dropped": self.incomplete_train_dropped,
            "incomplete_validation_dropped": self.incomplete_validation_dropped,
            "incomplete_test_dropped": self.incomplete_test_dropped,
        }


def purged_chronological_split(
    timestamps: Sequence,
    label_end_indices: Sequence[int | None],
    *,
    train_fraction: float = 0.60,
    validation_fraction: float = 0.20,
    test_fraction: float = 0.20,
    embargo_bars: int = 0,
) -> PurgedTemporalSplit:
    """Split chronologically and purge labels crossing the next partition.

    Label intervals are inclusive: a sample at i with label_end_indices[i] = j
    consumes future information through bar j. Therefore a train sample is
    retained only if j < validation_start, and a validation sample only if
    j < test_start. Incomplete labels (None), including tail rows, are dropped.
    """
    if isinstance(label_end_indices, (str, bytes)) or not isinstance(label_end_indices, Sequence):
        raise TemporalSplitError("label_end_indices must be an ordered sequence")
    boundaries = chronological_split(
        timestamps,
        train_fraction=train_fraction,
        validation_fraction=validation_fraction,
        test_fraction=test_fraction,
        embargo_bars=embargo_bars,
    )
    n = len(timestamps)
    if len(label_end_indices) != n:
        raise TemporalSplitError("label_end_indices length must match timestamps")

    for index, end_index in enumerate(label_end_indices):
        if end_index is None:
            continue
        if isinstance(end_index, bool) or not isinstance(end_index, int):
            raise TemporalSplitError(f"label_end_indices[{index}] must be an integer or None")
        if not index < end_index < n:
            raise TemporalSplitError(
                f"label_end_indices[{index}] must identify a future bar within the dataset"
            )

    train_candidates = range(boundaries.train_start, boundaries.train_stop)
    validation_candidates = range(boundaries.validation_start, boundaries.validation_stop)
    test_candidates = range(boundaries.test_start, boundaries.test_stop)

    train: list[int] = []
    validation: list[int] = []
    test: list[int] = []
    train_boundary_purged = validation_boundary_purged = 0
    incomplete_train = incomplete_validation = incomplete_test = 0

    for index in train_candidates:
        end_index = label_end_indices[index]
        if end_index is None:
            incomplete_train += 1
        elif end_index < boundaries.validation_start:
            train.append(index)
        else:
            train_boundary_purged += 1

    for index in validation_candidates:
        end_index = label_end_indices[index]
        if end_index is None:
            incomplete_validation += 1
        elif end_index < boundaries.test_start:
            validation.append(index)
        else:
            validation_boundary_purged += 1

    for index in test_candidates:
        if label_end_indices[index] is None:
            incomplete_test += 1
        else:
            test.append(index)

    if not train or not validation or not test:
        raise TemporalSplitError(
            "purging or incomplete labels left an empty train, validation, or test partition"
        )

    return PurgedTemporalSplit(
        boundaries=boundaries,
        train_indices=tuple(train),
        validation_indices=tuple(validation),
        test_indices=tuple(test),
        train_boundary_purged=train_boundary_purged,
        validation_boundary_purged=validation_boundary_purged,
        incomplete_train_dropped=incomplete_train,
        incomplete_validation_dropped=incomplete_validation,
        incomplete_test_dropped=incomplete_test,
    )


@dataclass(frozen=True, slots=True)
class PurgedWalkForwardFold:
    """One expanding fold with label-horizon purging applied to every partition."""

    boundaries: WalkForwardFold
    train_indices: tuple[int, ...]
    validation_indices: tuple[int, ...]
    test_indices: tuple[int, ...]
    train_boundary_purged: int
    validation_boundary_purged: int
    incomplete_train_dropped: int
    incomplete_validation_dropped: int
    incomplete_test_dropped: int

    def as_dict(self) -> dict[str, object]:
        return {
            "boundaries": self.boundaries.as_dict(),
            "train_indices": list(self.train_indices),
            "validation_indices": list(self.validation_indices),
            "test_indices": list(self.test_indices),
            "train_boundary_purged": self.train_boundary_purged,
            "validation_boundary_purged": self.validation_boundary_purged,
            "incomplete_train_dropped": self.incomplete_train_dropped,
            "incomplete_validation_dropped": self.incomplete_validation_dropped,
            "incomplete_test_dropped": self.incomplete_test_dropped,
        }


def purged_expanding_walk_forward(
    timestamps: Sequence,
    label_end_indices: Sequence[int | None],
    *,
    initial_train_fraction: float = 0.50,
    validation_fraction: float = 0.10,
    test_fraction: float = 0.10,
    step_fraction: float = 0.10,
    embargo_bars: int = 0,
    max_folds: int | None = None,
) -> tuple[PurgedWalkForwardFold, ...]:
    """Build expanding folds and purge label windows at both partition edges."""
    if isinstance(label_end_indices, (str, bytes)) or not isinstance(label_end_indices, Sequence):
        raise TemporalSplitError("label_end_indices must be an ordered sequence")
    if len(label_end_indices) != len(timestamps):
        raise TemporalSplitError("label_end_indices length must match timestamps")
    n = len(timestamps)
    for index, end_index in enumerate(label_end_indices):
        if end_index is None:
            continue
        if isinstance(end_index, bool) or not isinstance(end_index, int):
            raise TemporalSplitError(f"label_end_indices[{index}] must be an integer or None")
        if not index < end_index < n:
            raise TemporalSplitError(
                f"label_end_indices[{index}] must identify a future bar within the dataset"
            )

    raw_folds = expanding_walk_forward(
        timestamps,
        initial_train_fraction=initial_train_fraction,
        validation_fraction=validation_fraction,
        test_fraction=test_fraction,
        step_fraction=step_fraction,
        embargo_bars=embargo_bars,
        max_folds=max_folds,
    )
    result: list[PurgedWalkForwardFold] = []
    for fold in raw_folds:
        train: list[int] = []
        validation: list[int] = []
        test: list[int] = []
        train_purged = validation_purged = 0
        incomplete_train = incomplete_validation = incomplete_test = 0

        for index in range(fold.train_start, fold.train_stop):
            end_index = label_end_indices[index]
            if end_index is None:
                incomplete_train += 1
            elif end_index < fold.validation_start:
                train.append(index)
            else:
                train_purged += 1

        for index in range(fold.validation_start, fold.validation_stop):
            end_index = label_end_indices[index]
            if end_index is None:
                incomplete_validation += 1
            elif end_index < fold.test_start:
                validation.append(index)
            else:
                validation_purged += 1

        for index in range(fold.test_start, fold.test_stop):
            if label_end_indices[index] is None:
                incomplete_test += 1
            else:
                test.append(index)

        if not train or not validation or not test:
            raise TemporalSplitError(
                f"purging left an empty partition in walk-forward fold {fold.fold}"
            )
        result.append(PurgedWalkForwardFold(
            boundaries=fold,
            train_indices=tuple(train),
            validation_indices=tuple(validation),
            test_indices=tuple(test),
            train_boundary_purged=train_purged,
            validation_boundary_purged=validation_purged,
            incomplete_train_dropped=incomplete_train,
            incomplete_validation_dropped=incomplete_validation,
            incomplete_test_dropped=incomplete_test,
        ))
    return tuple(result)
