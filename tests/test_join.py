"""Tests for join_excel. Run with:  python -m pytest"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from join_excel import join  # noqa: E402


def _orders() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["1001", "1002", "1003", "1005"],
            "customer_id": ["C1", "C2", "C1", "C9"],
            "amount": ["250", "180", "320", "410"],
        }
    )


def _customers() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "customer_id": ["C1", "C2", "C3"],
            "name": ["Acme", "Beta", "Gamma"],
            "city": ["London", "Paris", "Berlin"],
        }
    )


def test_left_join_keeps_all_left_rows():
    out, stats = join(_orders(), _customers(), "customer_id", "customer_id", "left", None)
    assert len(out) == 4               # all order rows
    assert stats["matched"] == 3       # C1, C2, C1 match
    assert stats["left_only"] == 1     # C9 has no customer
    # unmatched row has empty name
    c9 = out[out["customer_id"] == "C9"].iloc[0]
    assert c9["name"] == ""


def test_left_join_brings_in_columns():
    out, _ = join(_orders(), _customers(), "customer_id", "customer_id", "left", None)
    row = out[out["order_id"] == "1001"].iloc[0]
    assert row["name"] == "Acme"
    assert row["city"] == "London"


def test_inner_join_only_matches():
    out, stats = join(_orders(), _customers(), "customer_id", "customer_id", "inner", None)
    assert len(out) == 3               # C9 dropped
    assert stats["left_only"] == 0


def test_column_selection():
    out, _ = join(_orders(), _customers(), "customer_id", "customer_id", "left", ["name"])
    assert "name" in out.columns
    assert "city" not in out.columns


def test_missing_left_key_raises():
    try:
        join(_orders(), _customers(), "nope", "customer_id", "left", None)
    except ValueError:
        return
    raise AssertionError("Expected ValueError for missing left key")


def test_different_key_names():
    left = _orders().rename(columns={"customer_id": "cid"})
    out, stats = join(left, _customers(), "cid", "customer_id", "inner", None)
    assert stats["matched"] == 3
