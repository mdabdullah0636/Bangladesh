"""Standalone catalog builder command."""

import argparse

from .builder import build_catalog


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a Bangladesh dataset catalog")
    parser.add_argument("--source", default="datasets")
    parser.add_argument("--output", default="build/catalog")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail when catalog validation reports errors",
    )
    args = parser.parse_args()
    catalog = build_catalog(args.source, args.output, strict=args.strict)
    print(
        f"Catalog built: {catalog['dataset_count']} datasets, "
        f"{catalog['record_count']} records, {catalog['issue_count']} issues"
    )
