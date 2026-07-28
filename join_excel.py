"""
join_excel.py — Join two spreadsheets by a key column (like VLOOKUP / SQL JOIN).

Matches rows between a LEFT and RIGHT file on a key column and combines their
columns side by side — the automation of VLOOKUP / XLOOKUP across a whole file.

Join types (--how):
    left   keep every left row, add matching right columns (default; VLOOKUP-style)
    inner  keep only rows that match in both files
    right  keep every right row
    outer  keep all rows from both files

Usage:
    python join_excel.py <left> <right> --on KEY [-o out] [--how TYPE] [--columns COLS]
    python join_excel.py <left> <right> --left-on L --right-on R [options]

Examples:
    python join_excel.py orders.csv customers.csv --on customer_id -o joined.xlsx
    python join_excel.py orders.xlsx people.xlsx --left-on cust_id --right-on id --how inner
    python join_excel.py orders.csv customers.csv --on customer_id --columns name,city

Author: Synth88Labs
License: MIT
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd


def read_data(path: Path, sheet: str | None) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path, dtype=str, keep_default_na=False)
    sheet_arg = sheet if sheet is not None else 0
    return pd.read_excel(path, sheet_name=sheet_arg, dtype=str, na_filter=False)


def join(
    left: pd.DataFrame,
    right: pd.DataFrame,
    left_on: str,
    right_on: str,
    how: str,
    right_columns: list[str] | None,
) -> tuple[pd.DataFrame, dict]:
    """Join *left* and *right*; return (result, stats)."""
    if left_on not in left.columns:
        raise ValueError(f"Key '{left_on}' not found in the left file. "
                         f"Available: {', '.join(map(str, left.columns))}")
    if right_on not in right.columns:
        raise ValueError(f"Key '{right_on}' not found in the right file. "
                         f"Available: {', '.join(map(str, right.columns))}")

    # Optionally keep only selected columns from the right (always keep its key).
    if right_columns:
        keep = [right_on] + [c for c in right_columns if c != right_on]
        missing = [c for c in keep if c not in right.columns]
        if missing:
            raise ValueError(f"Right column(s) not found: {', '.join(missing)}")
        right = right[keep]

    merged = left.merge(
        right,
        how=how,
        left_on=left_on,
        right_on=right_on,
        suffixes=("", "_right"),
        indicator=True,
    )

    stats = {
        "rows": len(merged),
        "matched": int((merged["_merge"] == "both").sum()),
        "left_only": int((merged["_merge"] == "left_only").sum()),
        "right_only": int((merged["_merge"] == "right_only").sum()),
    }
    merged = merged.drop(columns="_merge")
    # Fill NaN (unmatched) with empty strings for clean output.
    merged = merged.fillna("")
    return merged, stats


def write_output(df: pd.DataFrame, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() == ".csv":
        df.to_csv(out_path, index=False)
    else:
        df.to_excel(out_path, index=False, sheet_name="Joined")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Join two spreadsheets by a key column (like VLOOKUP / SQL JOIN).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("left", type=Path, help="Left (main) file.")
    p.add_argument("right", type=Path, help="Right (lookup) file.")
    p.add_argument("--on", help="Key column present in BOTH files.")
    p.add_argument("--left-on", help="Key column in the left file (with --right-on).")
    p.add_argument("--right-on", help="Key column in the right file (with --left-on).")
    p.add_argument("--how", choices=["left", "inner", "right", "outer"], default="left",
                   help="Join type. Default: left (VLOOKUP-style).")
    p.add_argument("--columns", default=None,
                   help="Only bring in these columns from the right file (comma-separated).")
    p.add_argument("-o", "--output", type=Path, default=Path("joined.xlsx"),
                   help="Output path (.xlsx or .csv). Default: joined.xlsx")
    p.add_argument("--sheet", default=None, help="For Excel input: sheet name (default: first).")
    return p.parse_args(argv)


def resolve_keys(args: argparse.Namespace) -> tuple[str, str]:
    if args.on:
        return args.on, args.on
    if args.left_on and args.right_on:
        return args.left_on, args.right_on
    raise ValueError("Provide --on, or both --left-on and --right-on.")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    for path in (args.left, args.right):
        if not path.is_file():
            print(f"Error: '{path}' is not a file.", file=sys.stderr)
            return 1

    try:
        left_on, right_on = resolve_keys(args)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    try:
        left = read_data(args.left, args.sheet)
        right = read_data(args.right, args.sheet)
        right_columns = [c.strip() for c in args.columns.split(",")] if args.columns else None
        result, stats = join(left, right, left_on, right_on, args.how, right_columns)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    write_output(result, args.output)

    print(f"{args.how.capitalize()} join on "
          f"{left_on if left_on == right_on else f'{left_on}={right_on}'}:")
    print(f"  Left rows:  {len(left)}")
    print(f"  Right rows: {len(right)}")
    print(f"  Result:     {stats['rows']} rows ({stats['matched']} matched, "
          f"{stats['left_only']} left-only, {stats['right_only']} right-only)")
    print(f"\nSaved: {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
