from __future__ import annotations

import csv
from pathlib import Path

from espn_keeper_export.parse import KeeperRecord


CORE_FIELD_ORDER = [
    "player_name",
    "mlb_team",
    "eligible_positions",
    "roster_slot",
    "keeper_dollar",
    "player_type",
]


def write_records_to_csv(records: list[KeeperRecord], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    projection_fields: list[str] = []
    seen = set(CORE_FIELD_ORDER)
    for record in records:
        for key in record.projection_stats:
            if key not in seen:
                seen.add(key)
                projection_fields.append(key)

    fieldnames = CORE_FIELD_ORDER + projection_fields

    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            row = {
                "player_name": record.player_name,
                "mlb_team": record.mlb_team,
                "eligible_positions": record.eligible_positions,
                "roster_slot": record.roster_slot,
                "keeper_dollar": record.keeper_dollar,
                "player_type": record.player_type,
            }
            row.update(record.projection_stats)
            writer.writerow(row)

