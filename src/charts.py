"""
charts.py
---------
Fabryki wykresów Plotly dla panelu e-commerce.
"""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

KOLORY = ["#2563EB", "#7C3AED", "#059669", "#D97706", "#DC2626", "#0891B2"]

ETYKIETY = {
    "przychod": "Przychód (PLN)",
    "zysk": "Zysk (PLN)",
    "zamowienia": "Liczba zamówień",
}

_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", size=12, color="#374151"),
    margin=dict(t=16, b=36, l=48, r=16),
    legend=dict(bgcolor="rgba(0,0,0,0)", borderwidth=0, font=dict(size=11)),
    hoverlabel=dict(bgcolor="#0F172A", font_color="white", font_size=12, bordercolor="#0F172A"),
)

# Bazowy styl osi — BEZ showgrid i tickfont (przekazywane osobno)
_AXIS_BASE = dict(
    gridcolor="#F1F5F9",
    gridwidth=1,
    showline=False,
    zeroline=False,
)

def _ax(showgrid: bool = True, title=None, tickfont_color: str = "#94A3B8", **kw) -> dict:
    """Buduje słownik stylu osi bez konfliktów duplikatów kluczy."""
    return {
        **_AXIS_BASE,
        "showgrid": showgrid,
        "tickfont": {"size": 11, "color": tickfont_color},
        "title": title,
        **kw,
    }


def wykres_trendu(agg: pd.DataFrame, metric: str = "przychod") -> go.Figure:
    etykieta = ETYKIETY.get(metric, metric)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=agg["data"],
        y=agg[metric],
        mode="lines",
        line=dict(color="#2563EB", width=2, shape="spline"),
        fill="tozeroy",
        fillcolor="rgba(37,99,235,0.07)",
        hovertemplate="%{x|%b %Y}<br><b>%{y:,.0f}</b><extra></extra>",
    ))
    fig.update_layout(
        **_LAYOUT,
        xaxis=_ax(showgrid=False),
        yaxis=_ax(showgrid=True, title=dict(text=etykieta, font=dict(size=11, color="#94A3B8"))),
    )
    return fig


def wykres_kategorii(agg: pd.DataFrame, metric: str = "przychod") -> go.Figure:
    df = agg.sort_values(metric, ascending=True)
    fig = go.Figure(go.Bar(
        x=df[metric],
        y=df["kategoria"],
        orientation="h",
        marker=dict(color=df[metric], colorscale=[[0, "#BFDBFE"], [1, "#1D4ED8"]], showscale=False),
        text=df[metric].apply(lambda v: f"{v:,.0f}"),
        textposition="outside",
        textfont=dict(size=11, color="#374151"),
        hovertemplate="%{y}<br><b>%{x:,.0f}</b><extra></extra>",
    ))
    fig.update_layout(
        **_LAYOUT,
        xaxis=_ax(showgrid=True),
        yaxis=_ax(showgrid=False, tickfont_color="#374151"),
    )
    return fig


def wykres_mapa_cieplna(pivot: pd.DataFrame, metric: str = "przychod") -> go.Figure:
    etykieta = ETYKIETY.get(metric, metric)
    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[[0, "#EFF6FF"], [0.5, "#93C5FD"], [1, "#1D4ED8"]],
        hoverongaps=False,
        hovertemplate="<b>%{y}</b> / <b>%{x}</b><br>" + etykieta + ": %{z:,.0f}<extra></extra>",
        colorbar=dict(
            title=dict(text=etykieta, side="right", font=dict(size=10, color="#94A3B8")),
            tickfont=dict(size=10, color="#94A3B8"),
            thickness=10,
            len=0.85,
        ),
    ))
    fig.update_layout(
        **_LAYOUT,
        xaxis=_ax(showgrid=False),
        yaxis=_ax(showgrid=False),
    )
    return fig


def wykres_rozkladu(df: pd.DataFrame) -> go.Figure:
    fig = px.box(
        df, x="kategoria", y="przychod", color="kategoria",
        color_discrete_sequence=KOLORY, points="outliers",
    )
    fig.update_traces(
        marker=dict(size=3, opacity=0.5),
        line=dict(width=1.5),
        hovertemplate="<b>%{x}</b><br>%{y:,.0f} PLN<extra></extra>",
    )
    fig.update_layout(
        **_LAYOUT,
        showlegend=False,
        xaxis=_ax(showgrid=False, tickangle=-20),
        yaxis=_ax(showgrid=True, title=dict(text="Wartość zamówienia (PLN)", font=dict(size=11, color="#94A3B8"))),
    )
    return fig


def wykres_scatter(df: pd.DataFrame) -> go.Figure:
    probka = df.sample(min(1500, len(df)), random_state=42)
    fig = px.scatter(
        probka, x="przychod", y="zysk", color="kategoria",
        color_discrete_sequence=KOLORY, opacity=0.55,
    )
    fig.update_traces(
        marker=dict(size=5),
        hovertemplate="Przychód: <b>%{x:,.0f} PLN</b><br>Zysk: <b>%{y:,.0f} PLN</b><extra></extra>",
    )
    # Mergujemy ręcznie, żeby uniknąć duplikatu klucza 'legend'
    layout = {
        **_LAYOUT,
        "xaxis": _ax(showgrid=True, title=dict(text="Przychód (PLN)", font=dict(size=11, color="#94A3B8"))),
        "yaxis": _ax(showgrid=True, title=dict(text="Zysk (PLN)", font=dict(size=11, color="#94A3B8"))),
        "legend": dict(title=None, orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    }
    fig.update_layout(**layout)
    return fig


def wykres_regionow(agg: pd.DataFrame, metric: str = "przychod") -> go.Figure:
    etykieta = ETYKIETY.get(metric, metric)
    fig = go.Figure(go.Bar(
        x=agg["region"],
        y=agg[metric],
        marker=dict(color=agg[metric], colorscale=[[0, "#BFDBFE"], [1, "#1D4ED8"]], showscale=False),
        text=agg[metric].apply(lambda v: f"{v:,.0f}"),
        textposition="outside",
        textfont=dict(size=11, color="#374151"),
        hovertemplate="%{x}<br><b>%{y:,.0f}</b><extra></extra>",
    ))
    fig.update_layout(
        **_LAYOUT,
        xaxis=_ax(showgrid=False),
        yaxis=_ax(showgrid=True, title=dict(text=etykieta, font=dict(size=11, color="#94A3B8"))),
    )
    return fig
