#!/usr/bin/env python3
"""Safely batch-rename files in a folder.

Usage:
    python rename_files.py ./folder --prefix photo --start 1 --dry-run
    python rename_files.py ./folder --prefix photo --start 1
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def plan_renames(files: list[Path], prefix: str, start: int) -> list[tuple[Path, Path]]:
    plan: list[tuple[Path, Path]] = []
    for i, f in enumerate(files, start=start):
        new_name = f"{prefix}_{i:03d}{f.suffix}"
        plan.append((f, f.with_name(new_name)))
    return plan


def main() -> int:
    ap = argparse.ArgumentParser(description="Batch rename files in a folder.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--prefix", default="file")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not args.folder.is_dir():
        print(f"error: {args.folder} is not a directory", file=sys.stderr)
        return 1

    files = sorted(p for p in args.folder.iterdir() if p.is_file())
    if not files:
        print("no files to rename")
        return 0

    plan = plan_renames(files, args.prefix, args.start)
    targets = {dst for _, dst in plan}
    if len(targets) != len(plan):
        print("error: target names collide; choose another prefix", file=sys.stderr)
        return 1

    for src, dst in plan:
        print(f"{src.name} -> {dst.name}")
        if not args.dry_run:
            src.rename(dst)

    print(f"{len(plan)} file(s) {'planned' if args.dry_run else 'renamed'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
