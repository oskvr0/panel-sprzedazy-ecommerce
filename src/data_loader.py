"""
data_loader.py
--------------
Ładowanie, walidacja i czyszczenie datasetu sprzedaży e-commerce.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

WYMAGANE_KOLUMNY: list[str] = [
    "id_zamowienia", "data", "id_klienta", "kategoria", "produkt",
    "ilosc", "cena_jednostkowa", "rabat", "przychod", "koszt", "zysk",
    "region", "metoda_platnosci",
]

TYPY_KATEGORYCZNE = ["kategoria", "produkt", "region", "metoda_platnosci"]


def load_data(sciezka: str | Path) -> pd.DataFrame:
    """Wczytaj, zwaliduj i wyczyść plik CSV ze sprzedażą."""
    sciezka = Path(sciezka)
    if not sciezka.exists():
        raise FileNotFoundError(f"Plik z danymi nie istnieje: {sciezka}")

    df = pd.read_csv(sciezka, parse_dates=["data"])
    _waliduj_kolumny(df)
    return _czysc(df)


def _waliduj_kolumny(df: pd.DataFrame) -> None:
    brakujace = set(WYMAGANE_KOLUMNY) - set(df.columns)
    if brakujace:
        raise ValueError(f"Brakujące kolumny w datasecie: {brakujace}")


def _czysc(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset=["id_zamowienia"]).copy()

    if df["ilosc"].isna().any():
        df["ilosc"] = df["ilosc"].fillna(df["ilosc"].median())

    if df["rabat"].isna().any():
        df["rabat"] = df["rabat"].fillna(0.0)

    for kol in ["przychod", "koszt", "zysk"]:
        df[kol] = df[kol].clip(lower=0)

    df["ilosc"] = df["ilosc"].round().astype(int)

    for kol in TYPY_KATEGORYCZNE:
        if kol in df.columns:
            df[kol] = df[kol].astype("category")

    df["rok"] = df["data"].dt.year
    df["miesiac"] = df["data"].dt.month
    df["nazwa_miesiaca"] = df["data"].dt.strftime("%b")
    df["tydzien"] = df["data"].dt.isocalendar().week.astype(int)
    df["dzien_tygodnia"] = df["data"].dt.day_name()

    return df


def filter_data(
    df: pd.DataFrame,
    start_date: pd.Timestamp | None = None,
    end_date: pd.Timestamp | None = None,
    categories: list[str] | None = None,
    regions: list[str] | None = None,
    payment_methods: list[str] | None = None,
) -> pd.DataFrame:
    """Zastosuj filtry użytkownika na DataFrame."""
    maska = pd.Series(True, index=df.index)

    if start_date is not None:
        maska &= df["data"] >= pd.Timestamp(start_date)
    if end_date is not None:
        maska &= df["data"] <= pd.Timestamp(end_date)
    if categories:
        maska &= df["kategoria"].isin(categories)
    if regions:
        maska &= df["region"].isin(regions)
    if payment_methods:
        maska &= df["metoda_platnosci"].isin(payment_methods)

    wynik = df[maska].copy()
    return wynik if not wynik.empty else df.copy()
