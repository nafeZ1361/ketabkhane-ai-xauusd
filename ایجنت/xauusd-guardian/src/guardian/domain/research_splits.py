"""Leakage-resistant chronological split primitives for research datasets.

This module is deliberately independent of market data, MT5, and model libraries.
All windows use half-open positional indices into an already UTC-normalized series.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import isclose, isfinite
from typing import Sequence


class TemporalSplitError(ValueError):
    """Raised when a time series cannot be split safely."""


@dataclass(frozen=True, slots=True)
class TemporalSplit:
    train_start: int
    train_stop: int
    validation_start: int
    validation_stop: int
    test_start: int
    test_stop: int
    embargo_bars: int
    total_bars: int

    def as_dict(self) -> dict[str, int]:
        return {
            "train_start": self.train_start,
            "train_stop": self.train_stop,
            "validation_start": self.validation_start,
            "validation_stop": self.validation_stop,
            "test_start": self.test_start,
            "test_stop": self.test_stop,
            "embargo_bars": self.embargo_bars,
            "total_bars": self.total_bars,
        }


def chronological_split(
    timestamps: Sequence[datetime],
    *,
    train_fraction: float = 0.60,
    validation_fraction: float = 0.20,
    test_fraction: float = 0.20,
    embargo_bars: int = 0,
) -> TemporalSplit:
    """Return ordered train/validation/test windows without shuffling.

    Fractions apply to the number of observations after reserving two embargo
    gaps. Any integer-rounding remainder is assigned to the final test window.
    The input must already be ordered and every timestamp must be timezone-aware.
    """
    if not timestamps:
        raise TemporalSplitError("timestamps must not be empty")
    if isinstance(embargo_bars, bool) or not isinstance(embargo_bars, int) or embargo_bars < 0:
        raise TemporalSplitError("embargo_bars must be a non-negative integer")

    fractions = (train_fraction, validation_fraction, test_fraction)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not isfinite(v) or v <= 0 for v in fractions):
        raise TemporalSplitError("split fractions must be positive finite numbers")
    if not isclose(sum(fractions), 1.0, rel_tol=0.0, abs_tol=1e-9):
        raise TemporalSplitError("split fractions must sum to 1")

    previous: datetime | None = None
    for index, stamp in enumerate(timestamps):
        if not isinstance(stamp, datetime) or stamp.tzinfo is None or stamp.utcoffset() is None:
            raise TemporalSplitError(f"timestamp at index {index} must be timezone-aware")
        normalized = stamp.astimezone(timezone.utc)
        if previous is not None and normalized <= previous:
            raise TemporalSplitError("timestamps must be strictly increasing")
        previous = normalized

    usable = len(timestamps) - 2 * embargo_bars
    if usable < 3:
        raise TemporalSplitError("not enough observations after embargo")
    train_count = int(usable * train_fraction)
    validation_count = int(usable * validation_fraction)
    test_count = usable - train_count - validation_count
    if min(train_count, validation_count, test_count) < 1:
        raise TemporalSplitError("each split must contain at least one observation")

    train_stop = train_count
    validation_start = train_stop + embargo_bars
    validation_stop = validation_start + validation_count
    test_start = validation_stop + embargo_bars
    test_stop = len(timestamps)
    if test_stop - test_start != test_count:
        raise TemporalSplitError("internal split allocation mismatch")

    return TemporalSplit(
        train_start=0,
        train_stop=train_stop,
        validation_start=validation_start,
        validation_stop=validation_stop,
        test_start=test_start,
        test_stop=test_stop,
        embargo_bars=embargo_bars,
        total_bars=len(timestamps),
    )
