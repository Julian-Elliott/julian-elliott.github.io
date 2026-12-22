#!/usr/bin/env python3
"""Refresh src/data/spine.json: the last 365 days of GB grid carbon intensity, daily mean, from DS-001.

DS-001 is this notebook's own dataset (https://databased.business/datasheets/ds-001/), rebuilt from NESO's Carbon
Intensity API (CC BY 4.0) every morning. Its report lists whole days only and leaves out impossible values. It's read
from the repository rather than the site, because GitHub's own runners can always reach it.
Run by .github/workflows/spine.yml daily, or by hand: python3 scripts/refresh_spine.py
"""
import json, pathlib, sys, urllib.request

REPORT = "https://raw.githubusercontent.com/Julian-Elliott/databased.business/main/public/data/ds001/report.json"
OUT = pathlib.Path(__file__).resolve().parents[1] / "src/data/spine.json"


def main():
    with urllib.request.urlopen(REPORT, timeout=60) as r:
        days = json.load(r)["daily"]
    if len(days) < 300:
        sys.exit(f"only {len(days)} days in DS-001's report; keeping the existing file")
    OUT.write_text(json.dumps(days, separators=(",", ":")))
    print(f"wrote {len(days)} days {days[0]['d']} → {days[-1]['d']} to {OUT}")


if __name__ == "__main__":
    main()
