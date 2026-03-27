"""CLI entry point for QBR slide generation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from qbr.auth import get_credentials, get_slides_service
from qbr.models import QBRData
from qbr.slides import create_presentation


SAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "sample_data.json"


def load_data(path: Path) -> QBRData:
    with open(path) as f:
        return QBRData(**json.load(f))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate QBR Google Slides presentation")
    parser.add_argument(
        "--data",
        type=Path,
        default=SAMPLE_DATA_PATH,
        help="Path to QBR data JSON file (default: sample_data.json)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Custom presentation title",
    )
    args = parser.parse_args()

    if not args.data.exists():
        print(f"Error: data file not found: {args.data}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading QBR data from {args.data} ...")
    data = load_data(args.data)

    print("Authenticating with Google ...")
    creds = get_credentials()
    slides_service = get_slides_service(creds)

    print("Creating presentation ...")
    presentation_id = create_presentation(slides_service, data, title=args.title)

    url = f"https://docs.google.com/presentation/d/{presentation_id}/edit"
    print(f"\nPresentation created successfully!")
    print(f"Open it here: {url}")


if __name__ == "__main__":
    main()
