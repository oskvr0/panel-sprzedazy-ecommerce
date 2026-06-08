"""
analytics.py
------------
Aggregation and KPI computation for the e-commerce dashboard.
All functions accept a pre-filtered DataFrame and return DataFrames ready
for charting or display.
"""

from __future__ import annotations

import pandas as pd


# ---------------------------------------------------------------------------
# KPI helpers
# ---------------------------------------------------------------------------


def compute_kpis(df: pd.DataFrame) -> dict[str, float]:
    """Compute top-level KPI metrics.

    Args:
        df: Filtered sales DataFrame.

    Returns:
        Dictionary with keys: total_revenue, total_profit, total_orders,
        avg_order_value, profit_margin_pct, unique_customers.
    """
    total_revenue = df["revenue"].sum()
    total_profit = df["profit"].sum()
    total_orders = len(df)
    avg_order_value = df["revenue"].mean() if total_orders > 0 else 0.0
    profit_margin_pct = (total_profit / total_revenue * 100) if total_revenue > 0 else 0.0
    unique_customers = df["customer_id"].nunique()

    return {
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "total_orders": total_orders,
        "avg_order_value": round(avg_order_value, 2),
        "profit_margin_pct": round(profit_margin_pct, 2),
        "unique_customers": unique_customers,
    }


# ---------------------------------------------------------------------------
# Time-series aggregations
# ---------------------------------------------------------------------------


def revenue_over_time(df: pd.DataFrame, freq: str = "ME") -> pd.DataFrame:
    """Aggregate revenue and profit over time.

    Args:
        df: Filtered sales DataFrame.
        freq: Pandas offset alias — 'W' (weekly), 'ME' (month-end), 'QE' (quarter-end).

    Returns:
        DataFrame with columns: date, revenue, profit, orders.
    """
    agg = (
        df.set_index("date")
        .resample(freq)
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
        .reset_index()
    )
    agg.columns = ["date", "revenue", "profit", "orders"]
    return agg


# ---------------------------------------------------------------------------
# Comparative aggregations
# ---------------------------------------------------------------------------


def revenue_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue, profit and orders by product category.

    Args:
        df: Filtered sales DataFrame.

    Returns:
        DataFrame sorted by revenue descending.
    """
    return (
        df.groupby("category", observed=True)
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
        .sort_values("revenue", ascending=False)
        .reset_index()
    )


def revenue_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue by region.

    Args:
        df: Filtered sales DataFrame.

    Returns:
        DataFrame sorted by revenue descending.
    """
    return (
        df.groupby("region", observed=True)
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
        .sort_values("revenue", ascending=False)
        .reset_index()
    )


def heatmap_category_region(df: pd.DataFrame, metric: str = "revenue") -> pd.DataFrame:
    """Build a pivot table (category × region) for heatmap display.

    Args:
        df: Filtered sales DataFrame.
        metric: Column to aggregate — 'revenue', 'profit', or 'orders'.

    Returns:
        Pivot DataFrame (categories as index, regions as columns).
    """
    if metric == "orders":
        pivot = df.pivot_table(index="category", columns="region", values="order_id", aggfunc="count", observed=True)
    else:
        pivot = df.pivot_table(index="category", columns="region", values=metric, aggfunc="sum", observed=True)

    return pivot.fillna(0)


# ---------------------------------------------------------------------------
# Distribution / scatter
# ---------------------------------------------------------------------------


def order_value_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Return the order-level revenue column for histogram/box plotting.

    Args:
        df: Filtered sales DataFrame.

    Returns:
        DataFrame with columns: revenue, category.
    """
    return df[["revenue", "category", "profit"]].copy()


def monthly_growth(df: pd.DataFrame) -> pd.DataFrame:
    """Compute month-over-month revenue growth rate.

    Args:
        df: Filtered sales DataFrame.

    Returns:
        DataFrame with columns: date, revenue, growth_pct.
    """
    monthly = revenue_over_time(df, freq="ME")
    monthly["growth_pct"] = monthly["revenue"].pct_change() * 100
    return monthly
