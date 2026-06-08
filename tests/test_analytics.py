"""
tests/test_analytics.py
-----------------------
Testy jednostkowe dla src/analytics.py.
"""

from __future__ import annotations

import pandas as pd
import pytest

from src import analytics


@pytest.fixture()
def df_bazowy() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id_zamowienia": ["A", "B", "C", "D", "E"],
            "data": pd.to_datetime(["2024-01-05", "2024-01-20", "2024-02-10", "2024-02-28", "2024-03-15"]),
            "id_klienta": ["K1", "K2", "K3", "K1", "K4"],
            "kategoria": pd.Categorical(["Elektronika", "Odzież", "Elektronika", "Książki", "Odzież"]),
            "produkt": pd.Categorical(["Laptop", "Jeansy", "Tablet", "Powieść", "T-shirt"]),
            "ilosc": [1, 3, 2, 1, 5],
            "cena_jednostkowa": [1000.0, 50.0, 400.0, 15.0, 20.0],
            "rabat": [0.0, 0.10, 0.05, 0.0, 0.0],
            "przychod": [1000.0, 135.0, 760.0, 15.0, 100.0],
            "koszt": [500.0, 60.0, 350.0, 6.0, 45.0],
            "zysk": [500.0, 75.0, 410.0, 9.0, 55.0],
            "region": pd.Categorical(["Północ", "Południe", "Północ", "Wschód", "Południe"]),
            "metoda_platnosci": pd.Categorical(["Karta kredytowa", "PayPal", "Karta kredytowa", "Przelew bankowy", "PayPal"]),
        }
    )


# oblicz_kpi

def test_kpi_laczny_przychod(df_bazowy):
    kpi = analytics.oblicz_kpi(df_bazowy)
    assert kpi["laczny_przychod"] == pytest.approx(2010.0, abs=0.01)


def test_kpi_liczba_zamowien(df_bazowy):
    kpi = analytics.oblicz_kpi(df_bazowy)
    assert kpi["liczba_zamowien"] == 5


def test_kpi_marza_w_zakresie(df_bazowy):
    kpi = analytics.oblicz_kpi(df_bazowy)
    assert 0 <= kpi["marza_zysku_pct"] <= 100


def test_kpi_unikalni_klienci(df_bazowy):
    kpi = analytics.oblicz_kpi(df_bazowy)
    assert kpi["unikalni_klienci"] == 4


def test_kpi_srednia_wartosc(df_bazowy):
    kpi = analytics.oblicz_kpi(df_bazowy)
    assert kpi["srednia_wartosc_zamowienia"] == pytest.approx(2010.0 / 5, abs=0.01)


# przychod_w_czasie

def test_przychod_w_czasie_kolumny(df_bazowy):
    agg = analytics.przychod_w_czasie(df_bazowy, freq="ME")
    assert {"data", "przychod", "zysk", "zamowienia"}.issubset(agg.columns)


def test_przychod_w_czasie_liczba_wierszy(df_bazowy):
    agg = analytics.przychod_w_czasie(df_bazowy, freq="ME")
    assert len(agg) == 3


def test_przychod_w_czasie_suma_rowna_kpi(df_bazowy):
    agg = analytics.przychod_w_czasie(df_bazowy, freq="ME")
    kpi = analytics.oblicz_kpi(df_bazowy)
    assert agg["przychod"].sum() == pytest.approx(kpi["laczny_przychod"], abs=0.01)


# przychod_wedlug_kategorii

def test_kategorie_posortowane_malejaco(df_bazowy):
    agg = analytics.przychod_wedlug_kategorii(df_bazowy)
    assert agg["przychod"].is_monotonic_decreasing


def test_wszystkie_kategorie_w_wyniku(df_bazowy):
    agg = analytics.przychod_wedlug_kategorii(df_bazowy)
    assert set(agg["kategoria"]) == {"Elektronika", "Odzież", "Książki"}


# mapa_cieplna_kategoria_region

def test_mapa_cieplna_ksztalt(df_bazowy):
    pivot = analytics.mapa_cieplna_kategoria_region(df_bazowy, metric="przychod")
    assert pivot.shape == (3, 3)


def test_mapa_cieplna_brak_ujemnych(df_bazowy):
    pivot = analytics.mapa_cieplna_kategoria_region(df_bazowy, metric="przychod")
    assert (pivot >= 0).all().all()


# rozklad_wartosci_zamowien

def test_rozklad_ma_wymagane_kolumny(df_bazowy):
    dist = analytics.rozklad_wartosci_zamowien(df_bazowy)
    assert "przychod" in dist.columns and "kategoria" in dist.columns


def test_rozklad_ma_odpowiednia_dlugosc(df_bazowy):
    dist = analytics.rozklad_wartosci_zamowien(df_bazowy)
    assert len(dist) == len(df_bazowy)


# miesieczny_wzrost

def test_miesieczny_wzrost_ma_kolumne_wzrost(df_bazowy):
    mg = analytics.miesieczny_wzrost(df_bazowy)
    assert "wzrost_pct" in mg.columns


def test_miesieczny_wzrost_bez_nan_po_dropna(df_bazowy):
    mg = analytics.miesieczny_wzrost(df_bazowy).dropna(subset=["wzrost_pct"])
    assert mg["wzrost_pct"].isna().sum() == 0
