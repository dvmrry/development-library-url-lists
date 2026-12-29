#!/usr/bin/env python3
"""Report approved hosts that no longer exist in public DNS (advisory)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from url_lists.catalog import load_catalog
from url_lists.host_check import find_unresolvable


def main() -> int:
    entries = load_catalog(ROOT)["entries"]
    report = find_unresolvable(entries)
    lines = [
        "### Approved hosts missing from DNS",
        "",
        "Review each one and set its status to `retired` if the service is gone.",
        "",
    ]
    lines += [f"- `{target}`" for target in report["missing"]] or ["None."]
    if report["unsure"]:
        lines += ["", f"Lookup inconclusive for {len(report['unsure'])} host(s):", ""]
        lines += [f"- `{target}`" for target in report["unsure"]]
    content = "\n".join(lines) + "\n"
    print(content)
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as stream:
            stream.write(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
