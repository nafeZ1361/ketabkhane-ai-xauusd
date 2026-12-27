"""Strict JSON serialization helpers shared by reports and interfaces."""

from __future__ import annotations

import json
import math
from typing import Any


def json_compatible(value: Any) -> Any:
    """Replace non-finite floats with null recursively.

    Python's JSON encoder otherwise emits Infinity/NaN, which are not valid
    RFC 8259 JSON and make downstream consumers parse different values.
    """
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {key: json_compatible(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_compatible(item) for item in value]
    return value


def strict_dumps(value: Any, **kwargs) -> str:
    kwargs["allow_nan"] = False
    return json.dumps(json_compatible(value), **kwargs)
