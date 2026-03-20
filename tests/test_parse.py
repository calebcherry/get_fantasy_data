from __future__ import annotations

from pathlib import Path

from espn_keeper_export.parse import parse_keeper_html, parse_keeper_html_text


FIXTURE_PATH = Path("tests/fixtures/sample_keeper_page.html")


def test_parse_keeper_html_reads_all_roster_rows() -> None:
    records = parse_keeper_html(FIXTURE_PATH)

    assert len(records) == 4
    assert [record.player_name for record in records] == [
        "Drake Baldwin",
        "Carlos Correa",
        "Kyle Finnegan",
        "MacKenzie Gore",
    ]


def test_parse_keeper_html_maps_projection_headers_and_values() -> None:
    records = parse_keeper_html(FIXTURE_PATH)

    batter = records[0]
    pitcher = records[2]

    assert batter.player_type == "batter"
    assert batter.mlb_team == "ATL"
    assert batter.eligible_positions == "C"
    assert batter.keeper_dollar == "$1"
    assert batter.projection_stats["h_per_ab"] == "129/471"
    assert batter.projection_stats["ops"] == ".795"
    assert batter.projection_stats["pctrost"] == "91.2"

    assert pitcher.player_type == "pitcher"
    assert pitcher.roster_slot == "RP"
    assert pitcher.projection_stats["ip"] == "66.0"
    assert pitcher.projection_stats["era"] == "2.59"
    assert pitcher.projection_stats["whip"] == "1.00"


def test_parse_player_with_multiple_eligible_positions() -> None:
    html = FIXTURE_PATH.read_text(encoding="utf-8")
    records = parse_keeper_html_text(html)

    correa = next(record for record in records if record.player_name == "Carlos Correa")
    assert correa.eligible_positions == "SS, 3B"
    assert correa.mlb_team == "HOU"
