"""
analytics.py
------------
Agregacje i obliczenia KPI dla panelu e-commerce.
"""

from __future__ import annotations

import pandas as pd


def oblicz_kpi(df: pd.DataFrame) -> dict[str, float]:
    """Oblicz główne wskaźniki KPI."""
    laczny_przychod = df["przychod"].sum()
    laczny_zysk = df["zysk"].sum()
    liczba_zamowien = len(df)
    srednia_wartosc = df["przychod"].mean() if liczba_zamowien > 0 else 0.0
    marza_pct = (laczny_zysk / laczny_przychod * 100) if laczny_przychod > 0 else 0.0
    unikalni_klienci = df["id_klienta"].nunique()

    return {
        "laczny_przychod": round(laczny_przychod, 2),
        "laczny_zysk": round(laczny_zysk, 2),
        "liczba_zamowien": liczba_zamowien,
        "srednia_wartosc_zamowienia": round(srednia_wartosc, 2),
        "marza_zysku_pct": round(marza_pct, 2),
        "unikalni_klienci": unikalni_klienci,
    }


def przychod_w_czasie(df: pd.DataFrame, freq: str = "ME") -> pd.DataFrame:
    """Agreguj przychód i zysk w czasie."""
    return (
        df.set_index("data")
        .resample(freq)
        .agg(przychod=("przychod", "sum"), zysk=("zysk", "sum"), zamowienia=("id_zamowienia", "count"))
        .reset_index()
    )


def przychod_wedlug_kategorii(df: pd.DataFrame) -> pd.DataFrame:
    """Agreguj przychód według kategorii, posortowany malejąco."""
    return (
        df.groupby("kategoria", observed=True)
        .agg(przychod=("przychod", "sum"), zysk=("zysk", "sum"), zamowienia=("id_zamowienia", "count"))
        .sort_values("przychod", ascending=False)
        .reset_index()
    )


def przychod_wedlug_regionu(df: pd.DataFrame) -> pd.DataFrame:
    """Agreguj przychód według regionu, posortowany malejąco."""
    return (
        df.groupby("region", observed=True)
        .agg(przychod=("przychod", "sum"), zysk=("zysk", "sum"), zamowienia=("id_zamowienia", "count"))
        .sort_values("przychod", ascending=False)
        .reset_index()
    )


def mapa_cieplna_kategoria_region(df: pd.DataFrame, metric: str = "przychod") -> pd.DataFrame:
    """Tabela przestawna kategoria × region dla mapy cieplnej."""
    if metric == "zamowienia":
        pivot = df.pivot_table(
            index="kategoria", columns="region", values="id_zamowienia", aggfunc="count", observed=True
        )
    else:
        pivot = df.pivot_table(
            index="kategoria", columns="region", values=metric, aggfunc="sum", observed=True
        )
    return pivot.fillna(0)


def rozklad_wartosci_zamowien(df: pd.DataFrame) -> pd.DataFrame:
    """Kolumny przychodu i kategorii do wykresu rozkładu."""
    return df[["przychod", "kategoria", "zysk"]].copy()


def miesieczny_wzrost(df: pd.DataFrame) -> pd.DataFrame:
    """Miesięczny wzrost przychodu (MoM)."""
    miesieczne = przychod_w_czasie(df, freq="ME")
    miesieczne["wzrost_pct"] = miesieczne["przychod"].pct_change() * 100
    return miesieczne
