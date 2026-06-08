"""
charts.py
---------
Plotly figure factories for the e-commerce dashboard.
Each function accepts aggregated DataFrames from analytics.py and returns
a go.Figure ready to be passed to st.plotly_chart().
"""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Colour palette — accessible, distinguishable
PALETTE = px.colors.qualitative.Safe

# Default layout tweaks applied to every chart
_LAYOUT_DEFAULTS: dict = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"family": "Inter, Arial, sans-serif", "size": 13},
    "margin": {"t": 50, "b": 40, "l": 40, "r": 20},
}


def _apply_defaults(fig: go.Figure) -> go.Figure:
    """Apply shared layout defaults to a figure."""
    fig.update_layout(**_LAYOUT_DEFAULTS)
    return fig


# ---------------------------------------------------------------------------
# 1. Time-series / trend chart
# ---------------------------------------------------------------------------


def fig_revenue_trend(agg: pd.DataFrame, metric: str = "revenue") -> go.Figure:
    """Line chart: revenue or profit over time with a shaded area.

    Args:
        agg: Output of analytics.revenue_over_time().
        metric: 'revenue' or 'profit'.

    Returns:
        Plotly Figure.
    """
    label = metric.capitalize()
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=agg["date"],
            y=agg[metric],
            mode="lines+markers",
            name=label,
            line={"color": "#2563EB", "width": 2.5},
            fill="tozeroy",
            fillcolor="rgba(37,99,235,0.10)",
            hovertemplate=f"<b>%{{x|%b %Y}}</b><br>{label}: $%{{y:,.0f}}<extra></extra>",
        )
    )
    fig.update_layout(
        title=f"{label} Over Time",
        xaxis_title="Date",
        yaxis_title=f"{label} (USD)",
        xaxis={"showgrid": False},
        yaxis={"gridcolor": "#E5E7EB"},
        **_LAYOUT_DEFAULTS,
    )
    return fig


# ---------------------------------------------------------------------------
# 2. Comparative bar chart — category
# ---------------------------------------------------------------------------


def fig_category_bar(agg: pd.DataFrame, metric: str = "revenue") -> go.Figure:
    """Horizontal bar chart: metric by product category.

    Args:
        agg: Output of analytics.revenue_by_category().
        metric: 'revenue', 'profit', or 'orders'.

    Returns:
        Plotly Figure.
    """
    label = {"revenue": "Revenue (USD)", "profit": "Profit (USD)", "orders": "Number of Orders"}.get(metric, metric)

    fig = px.bar(
        agg.sort_values(metric, ascending=True),
        x=metric,
        y="category",
        orientation="h",
        color="category",
        color_discrete_sequence=PALETTE,
        labels={metric: label, "category": "Category"},
        title=f"{label} by Category",
        text=metric,
    )
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig.update_layout(showlegend=False, **_LAYOUT_DEFAULTS)
    return fig


# ---------------------------------------------------------------------------
# 3. Heatmap — category × region
# ---------------------------------------------------------------------------


def fig_heatmap(pivot: pd.DataFrame, metric: str = "revenue") -> go.Figure:
    """Heatmap: category × region coloured by metric.

    Args:
        pivot: Output of analytics.heatmap_category_region().
        metric: Label for the colour scale.

    Returns:
        Plotly Figure.
    """
    label = metric.capitalize()
    fig = go.Figure(
        go.Heatmap(
            z=pivot.values,
            x=pivot.columns.tolist(),
            y=pivot.index.tolist(),
            colorscale="Blues",
            hoverongaps=False,
            hovertemplate="Category: %{y}<br>Region: %{x}<br>" + label + ": %{z:,.0f}<extra></extra>",
            colorbar={"title": label},
        )
    )
    fig.update_layout(
        title=f"{label} Heatmap: Category × Region",
        xaxis_title="Region",
        yaxis_title="Category",
        **_LAYOUT_DEFAULTS,
    )
    return fig


# ---------------------------------------------------------------------------
# 4. Distribution — box plot by category
# ---------------------------------------------------------------------------


def fig_order_distribution(df: pd.DataFrame) -> go.Figure:
    """Box plot: order revenue distribution per category.

    Args:
        df: Output of analytics.order_value_distribution().

    Returns:
        Plotly Figure.
    """
    fig = px.box(
        df,
        x="category",
        y="revenue",
        color="category",
        color_discrete_sequence=PALETTE,
        labels={"revenue": "Order Value (USD)", "category": "Category"},
        title="Order Value Distribution by Category",
        points="outliers",
    )
    fig.update_layout(showlegend=False, **_LAYOUT_DEFAULTS)
    return fig


# ---------------------------------------------------------------------------
# 5. Scatter — revenue vs. profit
# ---------------------------------------------------------------------------


def fig_scatter_rev_profit(df: pd.DataFrame) -> go.Figure:
    """Scatter plot: revenue vs. profit coloured by category.

    Args:
        df: Output of analytics.order_value_distribution().

    Returns:
        Plotly Figure.
    """
    sample = df.sample(min(1500, len(df)), random_state=42)
    fig = px.scatter(
        sample,
        x="revenue",
        y="profit",
        color="category",
        color_discrete_sequence=PALETTE,
        opacity=0.6,
        labels={"revenue": "Order Revenue (USD)", "profit": "Order Profit (USD)"},
        title="Revenue vs. Profit (sampled)",
        hover_data={"revenue": ":,.0f", "profit": ":,.0f"},
    )
    fig.update_layout(**_LAYOUT_DEFAULTS)
    return fig


# ---------------------------------------------------------------------------
# 6. Region bar chart
# ---------------------------------------------------------------------------


def fig_region_bar(agg: pd.DataFrame, metric: str = "revenue") -> go.Figure:
    """Bar chart: metric by region.

    Args:
        agg: Output of analytics.revenue_by_region().
        metric: 'revenue', 'profit', or 'orders'.

    Returns:
        Plotly Figure.
    """
    label = {"revenue": "Revenue (USD)", "profit": "Profit (USD)", "orders": "Number of Orders"}.get(metric, metric)

    fig = px.bar(
        agg,
        x="region",
        y=metric,
        color="region",
        color_discrete_sequence=PALETTE,
        labels={metric: label, "region": "Region"},
        title=f"{label} by Region",
        text=metric,
    )
    fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
    fig.update_layout(showlegend=False, **_LAYOUT_DEFAULTS)
    return fig
