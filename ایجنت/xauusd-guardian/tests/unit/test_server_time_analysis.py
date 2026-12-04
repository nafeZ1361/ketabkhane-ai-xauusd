from pathlib import Path

from scripts import analyze_server_time


def test_mt5_utc_export_is_not_used_to_infer_broker_dst(tmp_path: Path):
    source = tmp_path / "bars.tsv"
    source.write_text(
        "<DATE>\t<TIME>\t<OPEN>\n"
        "2026.12.01\t00:00:00\t1\n"
        "2026.12.02\t00:00:00\t1\n",
        encoding="utf-8",
    )
    result = analyze_server_time.analyse(source)
    assert result["timestamp_semantics"]["state"] == "UTC_BY_MT5_PYTHON_API_CONTRACT"
    assert result["broker_wall_clock"]["state"] == "REQUIRES_MQL5_PROBE"
    assert result["broker_wall_clock"]["historical_dst"] == "NOT_INFERABLE_FROM_UTC_BAR_TIMESTAMPS_ALONE"
