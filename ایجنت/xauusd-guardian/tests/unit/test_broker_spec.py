"""Tests for the broker-specification schema, validation and conflict rules.

These tests never touch a terminal: the collector's payload builder is pure, and
the API comparison is exercised with a plain mapping. Live MT5 access stays
outside the unit suite by design.
"""

from __future__ import annotations

import copy

from guardian.domain import broker_spec as spec

COLLECTED = "2026-12-04T08:55:15Z"


def field(value, unit="lots", state="VERIFIED", extra_sources=()):
    sources = [
        {
            "kind": "mt5_api",
            "reference": f"symbol_info(XAUUSD.): {unit}",
            "collected_utc": COLLECTED,
            "value": value,
        }
    ]
    sources.extend(extra_sources)
    return {"value": value, "unit": unit, "state": state, "sources": sources}


def payload(**overrides):
    base = {
        "schema": spec.SCHEMA,
        "collected_utc": COLLECTED,
        "identity": {"symbol": "XAUUSD.", "server": "AronMarkets-Demo", "company": "Aron Markets Ltd"},
        "fields": {
            "contract_size": field(100.0, "troy ounces per lot"),
            "tick_size": field(0.01, "price units"),
            "tick_value": field(1.0, "account currency per tick"),
            "digits": field(2, "decimal places"),
            "point": field(0.01, "price units"),
            "volume_min": field(0.01, "lots"),
            "volume_max": field(10.0, "lots"),
            "volume_step": field(0.01, "lots"),
            "stops_level": field(10, "points"),
        },
        "sources": [{"kind": "mt5_api", "reference": "symbol_info", "collected_utc": COLLECTED}],
        "commission_tiers": [],
    }
    base.update(overrides)
    return base


# --- structure ------------------------------------------------------------


def test_clean_payload_has_no_problems() -> None:
    result = spec.summary(payload())
    assert result["ok"] is True
    assert [p for p in result["problems"] if p["code"] != "EMPTY"] == []
    assert result["commission_gaps"] == 1  # the empty tier list is still a gap
    assert result["readiness"]["usd_backtest_permitted"] is True


def test_missing_section_is_reported() -> None:
    broken = payload()
    del broken["identity"]
    problems = spec.validate_structure(broken)
    assert any(p.code == "MISSING_SECTION" and p.field == "identity" for p in problems)


def test_bad_state_is_rejected() -> None:
    broken = payload()
    broken["fields"]["digits"]["state"] = "PROBABLY"
    assert any(p.code == "BAD_STATE" for p in spec.validate_structure(broken))


def test_verified_value_needs_a_unit() -> None:
    broken = payload()
    broken["fields"]["contract_size"]["unit"] = ""
    assert any(p.code == "VERIFIED_WITHOUT_UNIT" for p in spec.validate_structure(broken))


def test_verified_value_cannot_hide_disagreeing_sources() -> None:
    broken = payload()
    broken["fields"]["contract_size"]["sources"].append(
        {"kind": "broker_pdf", "reference": "spec.pdf", "collected_utc": COLLECTED, "value": 10.0}
    )
    problems = spec.validate_structure(broken)
    assert any(p.code == "VERIFIED_BUT_DISPUTED" for p in problems)


def test_every_field_needs_a_source() -> None:
    broken = payload()
    broken["fields"]["point"]["sources"] = []
    assert any(p.code == "NO_SOURCE" for p in spec.validate_structure(broken))


def test_source_needs_reference_and_time() -> None:
    broken = payload()
    broken["fields"]["point"]["sources"] = [{"kind": "mt5_api", "value": 0.01}]
    codes = {p.code for p in spec.validate_structure(broken)}
    assert "INCOMPLETE_SOURCE" in codes


# --- numeric ranges -------------------------------------------------------


def test_zero_contract_size_is_rejected() -> None:
    broken = payload()
    broken["fields"]["contract_size"]["value"] = 0
    assert any(p.code == "NOT_POSITIVE" for p in spec.numeric_problems(broken))


def test_negative_tick_value_is_rejected() -> None:
    broken = payload()
    broken["fields"]["tick_value"]["value"] = -1
    assert any(p.code == "NOT_POSITIVE" for p in spec.numeric_problems(broken))


def test_non_numeric_value_is_rejected() -> None:
    broken = payload()
    broken["fields"]["point"]["value"] = "0.01 surely"
    assert any(p.code == "NOT_NUMERIC" for p in spec.numeric_problems(broken))


def test_min_above_max_is_rejected() -> None:
    broken = payload()
    broken["fields"]["volume_min"]["value"] = 20.0
    assert any(p.code == "MIN_ABOVE_MAX" for p in spec.numeric_problems(broken))


def test_volume_off_the_grid_is_rejected() -> None:
    broken = payload()
    broken["fields"]["volume_step"]["value"] = 0.03
    codes = {p.code for p in spec.numeric_problems(broken)}
    assert "OFF_VOLUME_GRID" in codes


def test_fractional_digits_are_rejected() -> None:
    broken = payload()
    broken["fields"]["digits"]["value"] = 2.5
    assert any(p.code == "BAD_DIGITS" for p in spec.numeric_problems(broken))


def test_negative_stops_level_is_rejected() -> None:
    broken = payload()
    broken["fields"]["stops_level"]["value"] = -10
    assert any(p.code == "NEGATIVE_STOPS" for p in spec.numeric_problems(broken))


# --- conflicts ------------------------------------------------------------


def test_unmarked_conflict_is_detected() -> None:
    broken = payload()
    broken["fields"]["volume_max"]["sources"].append(
        {"kind": "screenshot", "reference": "spec.png", "collected_utc": COLLECTED, "value": 50.0}
    )
    assert any(p.code == "UNMARKED_CONFLICT" for p in spec.detect_conflicts(broken))


def test_marked_conflict_with_a_single_value_is_flagged() -> None:
    odd = payload()
    odd["fields"]["volume_max"]["state"] = "CONFLICTED"
    assert any(p.code == "CONFLICT_WITHOUT_DISPUTE" for p in spec.detect_conflicts(odd))


def test_conflict_blocks_the_usd_permission() -> None:
    broken = payload()
    broken["fields"]["contract_size"]["sources"].append(
        {"kind": "screenshot", "reference": "spec.png", "collected_utc": COLLECTED, "value": 10.0}
    )
    broken["fields"]["contract_size"]["state"] = "CONFLICTED"
    # a properly marked conflict is not a detection failure ...
    assert spec.detect_conflicts(broken) == []
    # ... but it must still block the USD permission, and it must not be VERIFIED
    readiness = spec.critical_readiness(broken)
    assert readiness["usd_backtest_permitted"] is False
    assert "contract_size" in readiness["critical_blockers"]


# --- API comparison -------------------------------------------------------


def test_api_comparison_matches_and_mismatches() -> None:
    clean = payload()
    assert spec.compare_with_api(clean, {"contract_size": 100.0, "digits": 2}) == []
    drift = spec.compare_with_api(clean, {"contract_size": 1000.0})
    assert any(p.code == "API_MISMATCH" for p in drift)
    missing = spec.compare_with_api(clean, {"swap_long": -72.5})
    assert any(p.code == "MISSING_IN_SPEC" for p in missing)


# --- commission -----------------------------------------------------------


def test_empty_commission_list_is_a_gap_not_a_zero() -> None:
    assert [p.code for p in spec.commission_problems(payload())] == ["EMPTY"]
    absent = payload()
    del absent["commission_tiers"]
    assert [p.code for p in spec.commission_problems(absent)] == ["ABSENT"]


def test_incomplete_tier_is_rejected() -> None:
    with_tier = payload(commission_tiers=[{"min": 0, "max": 1, "value": 7}])
    codes = {p.code for p in spec.commission_problems(with_tier)}
    assert "UNSPECIFIED" in codes


def test_complete_tier_is_accepted_verbatim() -> None:
    tier = {
        "min": 0,
        "max": 1,
        "value": 7,
        "currency": "USD",
        "unit": "per lot per side",
        "direction": "charge on open and on close",
    }
    assert spec.commission_problems(payload(commission_tiers=[tier])) == []


def test_inverted_tier_range_is_rejected() -> None:
    tier = {
        "min": 10,
        "max": 1,
        "value": 5,
        "currency": "USD",
        "unit": "per lot",
        "direction": "charge",
    }
    assert any(p.code == "INVERTED_RANGE" for p in spec.commission_problems(payload(commission_tiers=[tier])))


# --- readiness ------------------------------------------------------------


def test_missing_critical_field_blocks_a_usd_backtest() -> None:
    partial = payload()
    del partial["fields"]["tick_value"]
    readiness = spec.critical_readiness(partial)
    assert readiness["usd_backtest_permitted"] is False
    assert "tick_value" in readiness["critical_blockers"]


def test_unverified_state_blocks_even_when_the_value_exists() -> None:
    partial = payload()
    partial["fields"]["contract_size"]["state"] = "UNVERIFIED"
    readiness = spec.critical_readiness(partial)
    assert readiness["usd_backtest_permitted"] is False


def test_overnight_holding_also_needs_swap() -> None:
    readiness = spec.critical_readiness(payload())
    assert readiness["usd_backtest_permitted"] is True
    assert readiness["holds_overnight_permitted"] is False
    assert set(readiness["rollover_blockers"]) == set(spec.ROLLOVER_FIELDS)


def test_readiness_with_swap_verified() -> None:
    complete = payload()
    complete["fields"].update(
        {
            "swap_long": field(-72.523, "points"),
            "swap_short": field(22.83, "points"),
            "swap_mode": field(0, "MT5 enum"),
        }
    )
    readiness = spec.critical_readiness(complete)
    assert readiness["holds_overnight_permitted"] is True


def test_summary_does_not_mutate_the_payload() -> None:
    data = payload()
    before = copy.deepcopy(data)
    spec.summary(data)
    assert data == before
