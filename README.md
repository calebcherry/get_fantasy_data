# ESPN Fantasy Baseball Keeper Export

Python tooling to export ESPN fantasy baseball keeper candidates into CSV.

The project is split into two parts:

- `extract`: parse a saved ESPN keeper-page HTML file into CSV
- `capture`: optionally open the live ESPN keeper page in Chrome with Playwright and save the rendered HTML

The parser is the stable core path. If ESPN changes their live page behavior, you can still save HTML and rerun extraction without changing the export logic.

## Requirements

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/)
- Google Chrome installed locally for the optional capture flow

## Setup

```bash
uv sync
```

## Extract Keepers From Saved HTML

```bash
uv run python -m espn_keeper_export extract \
  --input "League Keepers - The League - ESPN Fantasy Baseball.html" \
  --output keepers.csv
```

This writes one row per keeper-eligible player with shared columns such as:

- `player_name`
- `mlb_team`
- `eligible_positions`
- `roster_slot`
- `keeper_dollar`
- `player_type`

Projection/stat columns are discovered from the batter and pitcher projection tables and added to the CSV automatically.

## Capture Rendered HTML With Playwright

```bash
uv run python -m espn_keeper_export capture \
  --url "https://fantasy.espn.com/baseball/team/keepers?leagueId=...&teamId=..." \
  --output keeper_page.html
```

Notes:

- The capture flow launches Chrome in headed mode by default so you can complete login interactively if needed.
- It waits for the keeper tables to render, then saves the current page HTML.
- This project uses your installed Chrome via Playwright's `channel="chrome"` support.

## Development

Run tests:

```bash
uv run python -m pytest
```

