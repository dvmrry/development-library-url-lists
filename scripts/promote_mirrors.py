#!/usr/bin/env python3
"""Promote reviewed distribution mirrors in bulk.

A mirror qualifies when a distribution's own directory lists it and its
hostname is dedicated to mirroring. Everything else stays in the review queue.
The scheduled workflow never runs this command.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from url_lists.catalog import load_catalog, read_json, write_json_atomic
from url_lists.host_check import find_unresolvable
from url_lists.mirror_promotion import official_mirror_sources, promotable_mirrors
from url_lists.outputs import refresh_outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--minimum-lists",
        type=int,
        default=1,
        help="how many distributions must list the mirror (default: 1)",
    )
    parser.add_argument(
        "--check-dns", action="store_true", help="skip hosts missing from DNS"
    )
    parser.add_argument(
        "--apply", action="store_true", help="write the catalog instead of listing"
    )
    arguments = parser.parse_args()

    candidates_path = ROOT / "data" / "candidates.json"
    document = read_json(candidates_path)
    selected = promotable_mirrors(
        document["candidates"], minimum_lists=arguments.minimum_lists
    )
    entries = {
        candidate["target"]: {
            "target": candidate["target"],
            "match": "exact",
            "categories": ["linux_mirrors"],
            "kind": "mirror",
            "status": "approved",
            "evidence": sorted(
                {source["source"] for source in official_mirror_sources(candidate)}
            ),
        }
        for candidate in selected
    }
    if arguments.check_dns:
        for target in find_unresolvable(entries.values())["missing"]:
            print(f"Skipped, missing from DNS: {target}", file=sys.stderr)
            del entries[target]
    if not arguments.apply:
        print("\n".join(sorted(entries)))
        print(f"{len(entries)} mirror(s) qualify; use --apply", file=sys.stderr)
        return 0

    catalog = load_catalog(ROOT)
    existing = {
        entry["target"]: entry
        for entry in catalog["entries"]
        if entry["match"] == "exact"
    }
    for target, entry in entries.items():
        current = existing.get(target)
        if current is None:
            catalog["entries"].append(entry)
            continue
        if current["status"] != "approved":
            continue
        for field in ("categories", "evidence"):
            current[field] = sorted(set(current[field]) | set(entry[field]))
    catalog["entries"].sort(
        key=lambda item: (item["target"].lstrip("."), item["match"])
    )
    write_json_atomic(ROOT / "data" / "catalog.json", catalog)

    remaining = []
    for candidate in document["candidates"]:
        if candidate["target"] in entries:
            candidate["categories"].remove("linux_mirrors")
            if not candidate["categories"]:
                continue
        remaining.append(candidate)
    document["candidates"] = remaining
    write_json_atomic(candidates_path, document)
    refresh_outputs(ROOT)
    print(f"Promoted {len(entries)} mirror(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
