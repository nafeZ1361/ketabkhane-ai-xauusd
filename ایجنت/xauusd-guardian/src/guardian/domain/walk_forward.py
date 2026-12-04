"""Deterministic expanding-window walk-forward plans for time series research."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from typing import Sequence

from guardian.domain.research_splits import TemporalSplitError, chronological_split


@dataclass(frozen=True, slots=True)
class WalkForwardFold:
    fold: int
    train_start: int
    train_stop: int
    validation_start: int
    validation_stop: int
    test_start: int
    test_stop: int
    embargo_bars: int

    def as_dict(self) -> dict[str, int]:
        return {
            "fold": self.fold, "train_start": self.train_start,
            "train_stop": self.train_stop, "validation_start": self.validation_start,
            "validation_stop": self.validation_stop, "test_start": self.test_start,
            "test_stop": self.test_stop, "embargo_bars": self.embargo_bars,
        }


def expanding_walk_forward(
    timestamps: Sequence[datetime],
    *,
    initial_train_fraction: float = 0.50,
    validation_fraction: float = 0.10,
    test_fraction: float = 0.10,
    step_fraction: float = 0.10,
    embargo_bars: int = 0,
    max_folds: int | None = None,
) -> tuple[WalkForwardFold, ...]:
    """Build expanding train windows with rolling validation and test windows.

    Each fold is strictly chronological. Training expands by step_fraction of
    the full series; validation and test windows retain fixed lengths. Embargo
    rows are excluded between each adjacent partition. OOS test windows never
    overlap: the configured step must be at least one test-window length.
    """
    n = len(timestamps)
    if n < 3:
        raise TemporalSplitError("walk-forward requires at least three timestamps")
    for name, value in (("initial_train_fraction", initial_train_fraction),
                        ("validation_fraction", validation_fraction),
                        ("test_fraction", test_fraction),
                        ("step_fraction", step_fraction)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or not 0 < value < 1:
            raise TemporalSplitError(f"{name} must be a finite number in (0, 1)")
    if initial_train_fraction + validation_fraction >= 1:
        raise TemporalSplitError("initial training and validation fractions must leave room for test windows")
    if isinstance(embargo_bars, bool) or not isinstance(embargo_bars, int) or embargo_bars < 0:
        raise TemporalSplitError("embargo_bars must be a non-negative integer")
    if max_folds is not None and (isinstance(max_folds, bool) or not isinstance(max_folds, int) or max_folds < 1):
        raise TemporalSplitError("max_folds must be a positive integer or None")

    # Reuse the canonical timestamp/fraction validation without using its windows.
    chronological_split(
        timestamps,
        train_fraction=initial_train_fraction,
        validation_fraction=validation_fraction,
        test_fraction=1.0 - initial_train_fraction - validation_fraction,
        embargo_bars=0,
    )
    train_len = int(n * initial_train_fraction)
    validation_len = int(n * validation_fraction)
    test_len = int(n * test_fraction)
    step_len = max(1, int(n * step_fraction))
    if min(train_len, validation_len, test_len) < 1:
        raise TemporalSplitError("walk-forward windows must each contain observations")
    if step_len < test_len:
        raise TemporalSplitError(
            "step_fraction produces overlapping out-of-sample test windows; "
            "step length must be at least the test-window length"
        )

    folds: list[WalkForwardFold] = []
    train_stop = train_len
    fold_no = 1
    while True:
        validation_start = train_stop + embargo_bars
        validation_stop = validation_start + validation_len
        test_start = validation_stop + embargo_bars
        test_stop = test_start + test_len
        if test_stop > n:
            break
        folds.append(WalkForwardFold(
            fold=fold_no, train_start=0, train_stop=train_stop,
            validation_start=validation_start, validation_stop=validation_stop,
            test_start=test_start, test_stop=test_stop, embargo_bars=embargo_bars,
        ))
        if max_folds is not None and len(folds) >= max_folds:
            break
        train_stop += step_len
        fold_no += 1
    if not folds:
        raise TemporalSplitError("series is too short for one complete walk-forward fold")
    return tuple(folds)
