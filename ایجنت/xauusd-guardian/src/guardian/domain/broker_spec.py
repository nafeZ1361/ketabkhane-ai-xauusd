"""Broker specification schema, validation and conflict handling.

A specification is only useful if its provenance is auditable, so this module
treats every value as a *claim with a source* rather than a fact. Nothing here
converts, infers or fills a gap: a missing value stays ``UNKNOWN``, a disputed
value becomes ``CONFLICTED`` and stays disputed until a source resolves it.

Rules encoded here (they are the ones the collection task demands):

* every field carries a state, a unit and at least one source with a collection
  time and, where a file exists, its SHA-256;
* numeric ranges are checked explicitly, so a zero contract size or a negative
  tick value cannot enter the record;
* the volume grid is checked for internal consistency (min <= max, step > 0,
  min on the grid, max on the grid);
* a value produced by the API is compared with the recorded value and any
  difference is a CONFLICT, never a silent overwrite;
* commission tiers are recorded verbatim and are *not* interpreted: without a
  declared unit and currency a tier is UNKNOWN, not zero;
* a field is VERIFIED only when its state says so and it has at least one
  traceable source, and no field may claim VERIFIED while a source disagrees.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Mapping

SCHEMA = "guardian.broker_spec.v1"
STATES = ("VERIFIED", "UNVERIFIED", "UNKNOWN", "CONFLICTED")

REQUIRED_SECTIONS = ("schema", "identity", "fields", "sources", "collected_utc")

#: Fields without which no evidence-grade USD backtest may be produced.
CRITICAL_FIELDS = (
    "contract_size",
    "tick_size",
    "tick_value",
    "digits",
    "point",
    "volume_min",
    "volume_max",
    "volume_step",
    "stops_level",
)

#: Fields needed for any position that can be held across rollover.
ROLLOVER_FIELDS = ("swap_long", "swap_short", "swap_mode")

POSITIVE_NUMERIC = (
    "contract_size",
    "tick_size",
    "tick_value",
    "point",
    "volume_min",
    "volume_max",
    "volume_step",
)


class SpecError(ValueError):
    """Raised when a specification payload is structurally unusable."""


@dataclass(frozen=True, slots=True)
class FieldProblem:
    field: str
    code: str
    detail: str

    def as_dict(self) -> dict[str, str]:
        return {"field": self.field, "code": self.code, "detail": self.detail}


def _decimal(value: object) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float, str, Decimal)):
        try:
            parsed = Decimal(str(value))
        except (InvalidOperation, ValueError):
            return None
        return parsed if parsed.is_finite() else None
    return None


def validate_structure(payload: Mapping[str, Any]) -> list[FieldProblem]:
    """Schema-level checks. Returns problems instead of raising on field data."""

    problems: list[FieldProblem] = []
    if not isinstance(payload, Mapping):
        return [FieldProblem("*", "NOT_A_MAPPING", "payload must be a mapping")]
    for section in REQUIRED_SECTIONS:
        if section not in payload:
            problems.append(FieldProblem(section, "MISSING_SECTION", f"{section} is required"))
    if payload.get("schema") not in (None, SCHEMA):
        problems.append(FieldProblem("schema", "WRONG_SCHEMA", f"expected {SCHEMA}"))

    fields = payload.get("fields")
    if not isinstance(fields, Mapping) or not fields:
        problems.append(FieldProblem("fields", "MISSING_FIELDS", "fields must be a non-empty mapping"))
        return problems

    for name, entry in fields.items():
        if not isinstance(entry, Mapping):
            problems.append(FieldProblem(str(name), "MALFORMED_ENTRY", "entry must be a mapping"))
            continue
        state = entry.get("state")
        if state not in STATES:
            problems.append(
                FieldProblem(str(name), "BAD_STATE", f"state {state!r} not in {STATES}")
            )
        sources = entry.get("sources")
        if not isinstance(sources, list) or not sources:
            problems.append(FieldProblem(str(name), "NO_SOURCE", "a field needs at least one source"))
        else:
            for source in sources:
                if not isinstance(source, Mapping):
                    problems.append(FieldProblem(str(name), "BAD_SOURCE", "source must be a mapping"))
                    continue
                for key in ("kind", "reference", "collected_utc"):
                    if not source.get(key):
                        problems.append(
                            FieldProblem(str(name), "INCOMPLETE_SOURCE", f"source lacks {key}")
                        )
        if state == "VERIFIED" and not entry.get("unit"):
            problems.append(
                FieldProblem(str(name), "VERIFIED_WITHOUT_UNIT", "a verified value needs a unit")
            )
        if state == "VERIFIED" and len({str(s.get("reference")) for s in sources if isinstance(s, Mapping)}) > 1:
            values = {
                str(s.get("value"))
                for s in sources
                if isinstance(s, Mapping) and s.get("value") is not None
            }
            if len(values) > 1:
                problems.append(
                    FieldProblem(
                        str(name),
                        "VERIFIED_BUT_DISPUTED",
                        "sources disagree, so the field cannot be VERIFIED",
                    )
                )
    return problems


def numeric_problems(payload: Mapping[str, Any]) -> list[FieldProblem]:
    """Range and grid checks on the recorded values."""

    problems: list[FieldProblem] = []
    fields = payload.get("fields") or {}
    if not isinstance(fields, Mapping):
        return [FieldProblem("fields", "MALFORMED", "fields must be a mapping")]

    def value(name: str) -> Decimal | None:
        entry = fields.get(name)
        if not isinstance(entry, Mapping):
            return None
        return _decimal(entry.get("value"))

    for name in POSITIVE_NUMERIC:
        if name in fields:
            parsed = value(name)
            if parsed is None:
                problems.append(FieldProblem(name, "NOT_NUMERIC", "value is not a finite number"))
            elif parsed <= 0:
                problems.append(FieldProblem(name, "NOT_POSITIVE", f"{name} must be > 0"))

    digits = value("digits")
    if "digits" in fields and digits is not None:
        if digits < 0 or digits != int(digits):
            problems.append(FieldProblem("digits", "BAD_DIGITS", "digits must be a non-negative integer"))

    stops = value("stops_level")
    if "stops_level" in fields and stops is not None and stops < 0:
        problems.append(FieldProblem("stops_level", "NEGATIVE_STOPS", "stops_level must be >= 0"))

    volume_min, volume_max, volume_step = (
        value("volume_min"),
        value("volume_max"),
        value("volume_step"),
    )
    if None not in (volume_min, volume_max) and volume_min is not None and volume_max is not None:
        if volume_min > volume_max:
            problems.append(
                FieldProblem("volume_min", "MIN_ABOVE_MAX", "volume_min exceeds volume_max")
            )
    if volume_step is not None and volume_step > 0:
        for name, amount in (("volume_min", volume_min), ("volume_max", volume_max)):
            if amount is None:
                continue
            if amount % volume_step != 0:
                problems.append(
                    FieldProblem(
                        name,
                        "OFF_VOLUME_GRID",
                        f"{amount} is not a multiple of the volume step {volume_step}",
                    )
                )
    return problems


def detect_conflicts(payload: Mapping[str, Any]) -> list[FieldProblem]:
    """Flag every field whose sources carry different values."""

    problems: list[FieldProblem] = []
    fields = payload.get("fields") or {}
    if not isinstance(fields, Mapping):
        return problems
    for name, entry in fields.items():
        if not isinstance(entry, Mapping):
            continue
        sources = [s for s in (entry.get("sources") or []) if isinstance(s, Mapping)]
        values = {str(s.get("value")) for s in sources if s.get("value") is not None}
        if len(values) > 1 and entry.get("state") != "CONFLICTED":
            problems.append(
                FieldProblem(
                    str(name),
                    "UNMARKED_CONFLICT",
                    f"sources disagree ({sorted(values)}) but the field is not CONFLICTED",
                )
            )
        if entry.get("state") == "CONFLICTED" and len(values) <= 1:
            problems.append(
                FieldProblem(str(name), "CONFLICT_WITHOUT_DISPUTE", "CONFLICTED without a disagreement")
            )
    return problems


def compare_with_api(payload: Mapping[str, Any], api_values: Mapping[str, object]) -> list[FieldProblem]:
    """Compare recorded values with a fresh read-only API snapshot."""

    problems: list[FieldProblem] = []
    fields = payload.get("fields") or {}
    if not isinstance(fields, Mapping):
        return [FieldProblem("fields", "MALFORMED", "fields must be a mapping")]
    for name, api_value in api_values.items():
        entry = fields.get(name)
        if not isinstance(entry, Mapping):
            problems.append(FieldProblem(str(name), "MISSING_IN_SPEC", "API field not recorded"))
            continue
        recorded = _decimal(entry.get("value"))
        observed = _decimal(api_value)
        if recorded is None or observed is None:
            if str(entry.get("value")) != str(api_value):
                problems.append(
                    FieldProblem(str(name), "API_MISMATCH", f"recorded {entry.get('value')!r} vs API {api_value!r}")
                )
            continue
        if recorded != observed:
            problems.append(
                FieldProblem(str(name), "API_MISMATCH", f"recorded {recorded} vs API {observed}")
            )
    return problems


def commission_problems(payload: Mapping[str, Any]) -> list[FieldProblem]:
    """Validate commission tiers without interpreting them.

    A tier must state a range, a value, a currency and a unit, and a direction
    (charge per lot, per side, per round trip...). None of that can be inferred
    from a number, so absence is reported as a gap rather than defaulted to zero.
    """

    problems: list[FieldProblem] = []
    tiers = payload.get("commission_tiers")
    if tiers is None:
        return [FieldProblem("commission_tiers", "ABSENT", "no commission tiers recorded")]
    if not isinstance(tiers, list):
        return [FieldProblem("commission_tiers", "MALFORMED", "tiers must be a list")]
    if not tiers:
        problems.append(FieldProblem("commission_tiers", "EMPTY", "tier list is empty"))
    for index, tier in enumerate(tiers):
        label = f"commission_tiers[{index}]"
        if not isinstance(tier, Mapping):
            problems.append(FieldProblem(label, "MALFORMED", "tier must be a mapping"))
            continue
        for key in ("min", "max", "value", "currency", "unit", "direction"):
            if tier.get(key) is None:
                problems.append(FieldProblem(label, "UNSPECIFIED", f"{key} is not stated"))
        if tier.get("min") is not None and tier.get("max") is not None:
            low, high = _decimal(tier["min"]), _decimal(tier["max"])
            if low is not None and high is not None and low > high:
                problems.append(FieldProblem(label, "INVERTED_RANGE", "min exceeds max"))
    return problems


def critical_readiness(payload: Mapping[str, Any]) -> dict[str, object]:
    """Which critical inputs are verified, and what still blocks a USD backtest."""

    fields = payload.get("fields") or {}
    if not isinstance(fields, Mapping):
        fields = {}

    def state(name: str) -> str:
        entry = fields.get(name)
        return str(entry.get("state")) if isinstance(entry, Mapping) else "UNKNOWN"

    blockers = [name for name in CRITICAL_FIELDS if state(name) != "VERIFIED"]
    rollover = [name for name in ROLLOVER_FIELDS if state(name) != "VERIFIED"]
    return {
        "critical_verified": not blockers,
        "critical_blockers": blockers,
        "rollover_verified": not rollover,
        "rollover_blockers": rollover,
        "usd_backtest_permitted": not blockers,
        "holds_overnight_permitted": not blockers and not rollover,
    }


def summary(payload: Mapping[str, Any]) -> dict[str, object]:
    """One call that returns every problem class, for the collector and CI."""

    structural = validate_structure(payload)
    numeric = numeric_problems(payload)
    conflicts = detect_conflicts(payload)
    commission = commission_problems(payload)
    readiness = critical_readiness(payload)
    all_problems = structural + numeric + conflicts + commission
    return {
        "ok": not structural and not numeric and not conflicts,
        "problems": [problem.as_dict() for problem in all_problems],
        "structural": len(structural),
        "numeric": len(numeric),
        "conflicts": len(conflicts),
        "commission_gaps": len(commission),
        "readiness": readiness,
    }
