#!/usr/bin/env python3
"""Quick CSV summary report: row count, sum/avg per group.

Usage:
    python csv_report.py sales.csv --group region --value amount
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path


def summarize(src: Path, group: str, value: str) -> str:
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        return "empty file"
    if group not in rows[0] or value not in rows[0]:
        cols = ", ".join(rows[0].keys())
        raise ValueError(f"column not found. available columns: {cols}")

    totals: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        try:
            v = float(r[value])
        except (ValueError, AttributeError, TypeError):
            continue
        totals[r[group].strip()].append(v)

    lines = [f"rows: {len(rows)}", "", f"{'group':<20}{'n':>6}{'sum':>14}{'avg':>14}"]
    for k in sorted(totals, key=lambda x: -sum(totals[x])):
        vals = totals[k]
        if not vals:
            continue
        lines.append(f"{k:<20}{len(vals):>6}{sum(vals):>14.2f}{sum(vals) / len(vals):>14.2f}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Summarise a CSV column by group.")
    ap.add_argument("csv_file", type=Path)
    ap.add_argument("--group", required=True)
    ap.add_argument("--value", required=True)
    args = ap.parse_args()

    if not args.csv_file.exists():
        print(f"error: {args.csv_file} not found", file=sys.stderr)
        return 1

    try:
        print(summarize(args.csv_file, args.group, args.value))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
