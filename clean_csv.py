#!/usr/bin/env python3
"""Clean a CSV file: trim whitespace, drop empty rows, remove duplicate rows.

Usage:
    python clean_csv.py input.csv -o cleaned.csv
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def clean_csv(src: Path, dst: Path) -> tuple[int, int]:
    """Return (rows_in, rows_out)."""
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        dst.write_text("", encoding="utf-8")
        return 0, 0

    header = [h.strip() for h in rows[0]]
    seen: set[tuple[str, ...]] = set()
    cleaned: list[list[str]] = []

    for row in rows[1:]:
        row = [c.strip() for c in row]
        if not any(row):  # skip empty rows
            continue
        # pad/trim to header length
        if len(row) < len(header):
            row += [""] * (len(header) - len(row))
        row = row[: len(header)]
        key = tuple(row)
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(row)

    with dst.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(cleaned)

    return len(rows) - 1, len(cleaned)


def main() -> int:
    ap = argparse.ArgumentParser(description="Clean a CSV file.")
    ap.add_argument("input", type=Path)
    ap.add_argument("-o", "--output", type=Path, required=True)
    args = ap.parse_args()

    if not args.input.exists():
        print(f"error: {args.input} not found", file=sys.stderr)
        return 1

    rows_in, rows_out = clean_csv(args.input, args.output)
    print(f"rows in: {rows_in} -> rows out: {rows_out} (written to {args.output})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
