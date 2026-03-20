from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from bs4 import BeautifulSoup, Tag


PLAYER_LINE_RE = re.compile(
    r"^(?P<name>.+?)\s+(?P<team>[A-Z]{2,4}|FA)\s+(?P<positions>[A-Z0-9]{1,4}(?:,\s*[A-Z0-9]{1,4})*)$"
)


@dataclass(slots=True)
class KeeperRecord:
    player_name: str
    mlb_team: str
    eligible_positions: str
    roster_slot: str
    keeper_dollar: str
    player_type: str
    projection_stats: dict[str, str]


def parse_keeper_html(path: Path) -> list[KeeperRecord]:
    html = path.read_text(encoding="utf-8", errors="ignore")
    return parse_keeper_html_text(html)


def parse_keeper_html_text(html: str) -> list[KeeperRecord]:
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    if len(tables) < 4:
        raise ValueError(
            f"Expected at least 4 tables in keeper page HTML, found {len(tables)}."
        )

    batter_roster_table, batter_projection_table, pitcher_roster_table, pitcher_projection_table = (
        tables[:4]
    )

    batter_rows = parse_roster_table(batter_roster_table, player_type="batter")
    pitcher_rows = parse_roster_table(pitcher_roster_table, player_type="pitcher")

    batter_projections = parse_projection_table(batter_projection_table)
    pitcher_projections = parse_projection_table(pitcher_projection_table)

    attach_projection_rows(batter_rows, batter_projections)
    attach_projection_rows(pitcher_rows, pitcher_projections)

    return batter_rows + pitcher_rows


def parse_roster_table(table: Tag, *, player_type: str) -> list[KeeperRecord]:
    records: list[KeeperRecord] = []

    for row in table.find_all("tr"):
        cells = row.find_all("td")
        if len(cells) < 4:
            continue

        keeper_dollar = clean_cell_text(cells[1])
        roster_slot = clean_cell_text(cells[2])
        player_cell = cells[3]
        player_name, mlb_team, eligible_positions = parse_player_cell(player_cell)

        if not player_name:
            continue

        records.append(
            KeeperRecord(
                player_name=player_name,
                mlb_team=mlb_team,
                eligible_positions=eligible_positions,
                roster_slot=roster_slot,
                keeper_dollar=keeper_dollar,
                player_type=player_type,
                projection_stats={},
            )
        )

    return records


def parse_projection_table(table: Tag) -> list[dict[str, str]]:
    thead = table.find("thead")
    if thead is not None:
        header_rows = thead.find_all("tr")
        if not header_rows:
            return []
        stat_header_row = header_rows[-1]
        tbody = table.find("tbody")
        body_rows = tbody.find_all("tr") if tbody is not None else []
    else:
        all_rows = table.find_all("tr")
        if len(all_rows) < 2:
            return []
        stat_header_row = all_rows[0]
        body_rows = all_rows[1:]

    headers = [
        clean_text(cell.get_text(" ", strip=True))
        for cell in stat_header_row.find_all("th")
    ]
    stat_headers = [
        normalize_projection_header(header)
        for header in headers
        if header and not is_projection_metadata_header(header)
    ]

    projection_rows: list[dict[str, str]] = []
    for row in body_rows:
        cells = row.find_all("td")
        if not cells:
            continue

        values = [clean_cell_text(cell) for cell in cells]
        stat_values = values[-len(stat_headers) :] if stat_headers else []
        if len(stat_values) != len(stat_headers):
            continue

        projection_rows.append(dict(zip(stat_headers, stat_values, strict=False)))

    return projection_rows


def attach_projection_rows(
    roster_rows: list[KeeperRecord],
    projection_rows: list[dict[str, str]],
) -> None:
    for index, record in enumerate(roster_rows):
        if index < len(projection_rows):
            record.projection_stats.update(projection_rows[index])


def parse_player_cell(player_cell: Tag) -> tuple[str, str, str]:
    explicit_title = player_cell.find(attrs={"title": True})
    if explicit_title and explicit_title.get("title"):
        player_name = clean_text(explicit_title["title"])
    else:
        player_name = ""

    text = clean_cell_text(player_cell)
    text = re.sub(r"\s+", " ", text).strip()

    match = PLAYER_LINE_RE.match(text)
    if not match:
        return player_name or text, "", ""

    parsed_name = clean_text(match.group("name"))
    return (
        player_name or parsed_name,
        match.group("team"),
        normalize_positions(match.group("positions")),
    )


def is_projection_metadata_header(header: str) -> bool:
    normalized = header.strip().lower()
    return normalized == "research" or "projection" in normalized or "season" in normalized


def normalize_projection_header(header: str) -> str:
    header = header.strip()
    header = header.replace("%", "pct")
    header = header.replace("+/-", "plus_minus")
    header = header.replace("/", "_per_")
    header = re.sub(r"[^0-9A-Za-z]+", "_", header)
    header = re.sub(r"_+", "_", header).strip("_")
    return header.lower()


def normalize_positions(raw_positions: str) -> str:
    parts = [part.strip() for part in raw_positions.split(",")]
    return ", ".join(part for part in parts if part)


def clean_cell_text(cell: Tag) -> str:
    return clean_text(cell.get_text(" ", strip=True))


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()
