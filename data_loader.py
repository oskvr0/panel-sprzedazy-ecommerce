"""
data_loader.py
--------------
Handles loading, validation and cleaning of the e-commerce sales dataset.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS: list[str] = [
    "order_id",
    "date",
    "customer_id",
    "category",
    "product",
    "quantity",
    "unit_price",
    "discount",
    "revenue",
    "cost",
    "profit",
    "region",
    "payment_method",
]

DTYPE_MAP: dict[str, str] = {
    "order_id": "string",
    "customer_id": "string",
    "category": "category",
    "product": "category",
    "region": "category",
    "payment_method": "category",
}


def load_data(path: str | Path) -> pd.DataFrame:
    """Load, validate and clean the sales CSV.

    Args:
        path: Path to the sales_data.csv file.

    Returns:
        Cleaned DataFrame ready for analysis.

    Raises:
        FileNotFoundError: If the CSV file is not found.
        ValueError: If required columns are missing.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")

    logger.info("Loading data from %s", path)
    df = pd.read_csv(path, parse_dates=["date"])

    _validate_columns(df)
    df = _clean(df)
    logger.info("Loaded %d rows after cleaning", len(df))
    return df


def _validate_columns(df: pd.DataFrame) -> None:
    """Assert all required columns are present."""
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in dataset: {missing}")


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and coerce types in-place.

    Steps:
    1. Drop duplicate order_ids.
    2. Fill missing 'quantity' with median.
    3. Fill missing 'discount' with 0.
    4. Clip negative revenues/profits to 0.
    5. Cast categorical columns.

    Args:
        df: Raw DataFrame.

    Returns:
        Cleaned DataFrame.
    """
    before = len(df)
    df = df.drop_duplicates(subset=["order_id"]).copy()
    dupes_dropped = before - len(df)
    if dupes_dropped:
        logger.warning("Dropped %d duplicate order_ids", dupes_dropped)

    missing_qty = df["quantity"].isna().sum()
    if missing_qty:
        median_qty = df["quantity"].median()
        df["quantity"] = df["quantity"].fillna(median_qty)
        logger.info("Filled %d missing quantity values with median %.1f", missing_qty, median_qty)

    missing_disc = df["discount"].isna().sum()
    if missing_disc:
        df["discount"] = df["discount"].fillna(0.0)
        logger.info("Filled %d missing discount values with 0", missing_disc)

    # Clip non-negative numeric columns
    for col in ["revenue", "cost", "profit"]:
        df[col] = df[col].clip(lower=0)

    df["quantity"] = df["quantity"].round().astype(int)

    for col, dtype in DTYPE_MAP.items():
        if col in df.columns:
            df[col] = df[col].astype(dtype)

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    df["day_of_week"] = df["date"].dt.day_name()

    return df


def filter_data(
    df: pd.DataFrame,
    start_date: pd.Timestamp | None = None,
    end_date: pd.Timestamp | None = None,
    categories: list[str] | None = None,
    regions: list[str] | None = None,
    payment_methods: list[str] | None = None,
) -> pd.DataFrame:
    """Apply user-selected filters to the DataFrame.

    Args:
        df: Cleaned sales DataFrame.
        start_date: Inclusive start of the date range.
        end_date: Inclusive end of the date range.
        categories: List of product categories to include (None = all).
        regions: List of regions to include (None = all).
        payment_methods: List of payment methods to include (None = all).

    Returns:
        Filtered DataFrame.
    """
    mask = pd.Series(True, index=df.index)

    if start_date is not None:
        mask &= df["date"] >= pd.Timestamp(start_date)
    if end_date is not None:
        mask &= df["date"] <= pd.Timestamp(end_date)
    if categories:
        mask &= df["category"].isin(categories)
    if regions:
        mask &= df["region"].isin(regions)
    if payment_methods:
        mask &= df["payment_method"].isin(payment_methods)

    filtered = df[mask].copy()

    if filtered.empty:
        logger.warning("Filter produced empty DataFrame; returning unfiltered data")
        return df.copy()

    return filtered
