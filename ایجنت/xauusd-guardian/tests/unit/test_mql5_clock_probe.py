from pathlib import Path

from scripts.analyze_mql5_clock_probe import analyse


def write_probe(path: Path, offsets: list[int]) -> None:
    lines = [
        "sample,time_trade_server,time_current_last_quote,time_gmt_pc_derived,time_local_pc,server_minus_gmt_seconds,local_minus_gmt_seconds,server_minus_local_seconds"
    ]
    for i, offset in enumerate(offsets, 1):
        lines.append(f'{i},2026.12.04 13:00:00,2026.12.04 13:00:00,2026.12.04 11:00:00,2026.12.04 12:00:00,{offset},3600,{offset-3600}')
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_stable_server_offset_is_observed_not_historically_proven(tmp_path):
    source = tmp_path / "probe.csv"
    write_probe(source, [7200, 7200, 7200])
    result = analyse(source)
    assert result["verdict"] == "CURRENT_OFFSET_OBSERVED"
    assert result["server_minus_gmt_seconds"]["median"] == 7200
    assert any("historical" in item for item in result["limitations"])


def test_unstable_server_offset_is_flagged(tmp_path):
    source = tmp_path / "probe.csv"
    write_probe(source, [7200, 7200, 10800])
    result = analyse(source)
    assert result["verdict"] == "OFFSET_UNSTABLE_REVIEW_CLOCK_SYNC"
