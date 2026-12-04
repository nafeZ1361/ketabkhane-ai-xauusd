import csv
import json
from decimal import Decimal
from pathlib import Path

import pytest

from scripts.generate_research_lot_map import generate_lot_map


def _report(tmp_path: Path, trades):
    path = tmp_path / "backtest.json"
    path.write_text(json.dumps({
        "content_sha256": "a" * 64,
        "result": {"trades": trades},
    }), encoding="utf-8")
    return path


def _read_map(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_fixed_mode_requires_explicit_lot_value_and_marks_research_only(tmp_path):
    report = _report(tmp_path, [
        {"entry_price": "2000", "stop_price": "1990"},
        {"entry_price": "2010", "stop_price": "2020"},
    ])
    output, metadata = tmp_path / "lots.csv", tmp_path / "metadata.json"

    count = generate_lot_map(
        report, output, metadata, "fixed", {"fixed_lots": Decimal("0.02")}
    )

    assert count == 2
    assert [row["volume_lots"] for row in _read_map(output)] == ["0.02", "0.02"]
    saved = json.loads(metadata.read_text(encoding="utf-8"))
    assert saved["status"] == "RESEARCH_ONLY_NOT_AN_APPROVED_TRADING_POLICY"
    assert saved["source_report_content_sha256"] == "a" * 64


def test_risk_mode_uses_explicit_stop_and_floors_to_lot_step(tmp_path):
    report = _report(tmp_path, [
        {"entry_price": "2000", "stop_price": "1990"},
        {"entry_price": "2000", "stop_price": "1980"},
    ])
    output, metadata = tmp_path / "lots.csv", tmp_path / "metadata.json"
    parameters = {
        "capital_usd": Decimal("2000"),
        "risk_percent": Decimal("1"),
        "contract_size": Decimal("100"),
        "lot_step": Decimal("0.01"),
        "min_lots": Decimal("0.01"),
        "max_lots": Decimal("1"),
    }

    assert generate_lot_map(report, output, metadata, "risk", parameters) == 2
    assert [row["volume_lots"] for row in _read_map(output)] == ["0.02", "0.01"]


def test_risk_mode_refuses_trade_without_stop(tmp_path):
    report = _report(tmp_path, [{"entry_price": "2000", "stop_price": None}])
    parameters = {
        "capital_usd": Decimal("1000"),
        "risk_percent": Decimal("1"),
        "contract_size": Decimal("100"),
        "lot_step": Decimal("0.01"),
        "min_lots": Decimal("0.01"),
        "max_lots": Decimal("1"),
    }
    with pytest.raises(ValueError, match="lacks valid entry_price/stop_price"):
        generate_lot_map(report, tmp_path / "lots.csv", tmp_path / "metadata.json", "risk", parameters)


def test_risk_mode_refuses_to_round_up_to_minimum_lot(tmp_path):
    report = _report(tmp_path, [{"entry_price": "2000", "stop_price": "1900"}])
    parameters = {
        "capital_usd": Decimal("10"),
        "risk_percent": Decimal("0.1"),
        "contract_size": Decimal("100"),
        "lot_step": Decimal("0.01"),
        "min_lots": Decimal("0.01"),
        "max_lots": Decimal("1"),
    }
    with pytest.raises(ValueError, match="below min_lots"):
        generate_lot_map(report, tmp_path / "lots.csv", tmp_path / "metadata.json", "risk", parameters)


def test_risk_mode_refuses_to_clamp_above_maximum(tmp_path):
    report = _report(tmp_path, [{"entry_price": "2000", "stop_price": "1999"}])
    parameters = {
        "capital_usd": Decimal("100000"),
        "risk_percent": Decimal("10"),
        "contract_size": Decimal("100"),
        "lot_step": Decimal("0.01"),
        "min_lots": Decimal("0.01"),
        "max_lots": Decimal("1"),
    }
    with pytest.raises(ValueError, match="above max_lots"):
        generate_lot_map(report, tmp_path / "lots.csv", tmp_path / "metadata.json", "risk", parameters)


def test_risk_mode_rejects_invalid_risk_percent(tmp_path):
    report = _report(tmp_path, [{"entry_price": "2000", "stop_price": "1990"}])
    parameters = {
        "capital_usd": Decimal("1000"),
        "risk_percent": Decimal("101"),
        "contract_size": Decimal("100"),
        "lot_step": Decimal("0.01"),
        "min_lots": Decimal("0.01"),
        "max_lots": Decimal("1"),
    }
    with pytest.raises(ValueError, match="risk_percent must be <= 100"):
        generate_lot_map(report, tmp_path / "lots.csv", tmp_path / "metadata.json", "risk", parameters)
