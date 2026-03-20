from __future__ import annotations

import argparse
from pathlib import Path

from espn_keeper_export.capture import capture_keeper_page
from espn_keeper_export.export import write_records_to_csv
from espn_keeper_export.parse import parse_keeper_html


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="espn_keeper_export",
        description="Export ESPN fantasy baseball keepers from saved HTML to CSV.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    extract_parser = subparsers.add_parser(
        "extract",
        help="Parse a saved ESPN keeper page and write a CSV.",
    )
    extract_parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Path to a saved keeper page HTML file.",
    )
    extract_parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Path to the CSV file to write.",
    )

    capture_parser = subparsers.add_parser(
        "capture",
        help="Open the live ESPN keeper page and save rendered HTML.",
    )
    capture_parser.add_argument(
        "--url",
        required=True,
        help="Keeper page URL for your ESPN team.",
    )
    capture_parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Path to the HTML file to write.",
    )
    capture_parser.add_argument(
        "--timeout-ms",
        type=int,
        default=30000,
        help="How long to wait for the keeper tables to load.",
    )
    capture_parser.add_argument(
        "--headless",
        action="store_true",
        help="Run Chrome headlessly instead of opening a visible browser.",
    )
    capture_parser.add_argument(
        "--channel",
        default="chrome",
        help="Playwright browser channel to launch. Defaults to installed Chrome.",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "extract":
        records = parse_keeper_html(args.input)
        write_records_to_csv(records, args.output)
        print(f"Wrote {len(records)} keeper rows to {args.output}")
        return 0

    if args.command == "capture":
        capture_keeper_page(
            url=args.url,
            output_path=args.output,
            timeout_ms=args.timeout_ms,
            headless=args.headless,
            channel=args.channel,
        )
        print(f"Saved rendered keeper page HTML to {args.output}")
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2

