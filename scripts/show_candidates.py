#!/usr/bin/env python3
"""Print a compact, tab-separated view of the pending candidates."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from url_lists.catalog import read_json


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--category", action="append", default=[], help="limit to a category id"
    )
    arguments = parser.parse_args()
    wanted = set(arguments.category)
    for candidate in read_json(ROOT / "data" / "candidates.json")["candidates"]:
        if wanted and not wanted.intersection(candidate["categories"]):
            continue
        feeds = sorted({source.get("query_id", "") for source in candidate["sources"]})
        print(
            candidate["target"],
            ",".join(candidate["categories"]),
            candidate["confidence"],
            ",".join(feeds),
            sep="\t",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
