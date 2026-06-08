"""
tests/test_data_loader.py
-------------------------
Testy jednostkowe i integracyjne dla src/data_loader.py.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.data_loader import _czysc, _waliduj_kolumny, filter_data, load_data


# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------


@pytest.fixture()
def df_przykladowy() -> pd.DataFrame:
    """Minimalny poprawny DataFrame sprzedaży do testów."""
    return pd.DataFrame(
        {
            "id_zamowienia": ["ZAM-00001", "ZAM-00002", "ZAM-00003", "ZAM-00001"],
            "data": pd.to_datetime(["2024-01-10", "2024-03-15", "2024-06-01", "2024-01-10"]),
            "id_klienta": ["KLIENT-1", "KLIENT-2", "KLIENT-3", "KLIENT-1"],
            "kategoria": pd.Categorical(["Elektronika", "Odzież", "Książki", "Elektronika"]),
            "produkt": pd.Categorical(["Laptop", "Jeansy", "Powieść", "Laptop"]),
            "ilosc": [2.0, np.nan, 1.0, 2.0],
            "cena_jednostkowa": [999.99, 49.99, 15.00, 999.99],
            "rabat": [0.10, np.nan, 0.0, 0.10],
            "przychod": [1799.98, 49.99, 15.00, 1799.98],
            "koszt": [800.0, 20.0, 5.0, 800.0],
            "zysk": [999.98, 29.99, 10.0, 999.98],
            "region": pd.Categorical(["Północ", "Południe", "Wschód", "Północ"]),
            "metoda_platnosci": pd.Categorical(["Karta kredytowa", "PayPal", "Przelew bankowy", "Karta kredytowa"]),
        }
    )


# ---------------------------------------------------------------------------
# _waliduj_kolumny
# ---------------------------------------------------------------------------


def test_walidacja_przechodzi_dla_poprawnego_df(df_przykladowy):
    """Brak wyjątku gdy wszystkie wymagane kolumny są obecne."""
    _waliduj_kolumny(df_przykladowy)


def test_walidacja_rzuca_blad_gdy_brak_kolumny(df_przykladowy):
    """ValueError gdy brakuje wymaganej kolumny."""
    df_zly = df_przykladowy.drop(columns=["przychod"])
    with pytest.raises(ValueError, match="Brakujące kolumny"):
        _waliduj_kolumny(df_zly)


# ---------------------------------------------------------------------------
# _czysc
# ---------------------------------------------------------------------------


def test_czyszczenie_usuwa_duplikaty(df_przykladowy):
    """Zduplikowane id_zamowienia muszą być usunięte."""
    wyczyszczony = _czysc(df_przykladowy)
    assert wyczyszczony["id_zamowienia"].duplicated().sum() == 0
    assert len(wyczyszczony) == 3


def test_czyszczenie_uzupelnia_brakujace_ilosci(df_przykladowy):
    """Brakujące wartości ilosc powinny być uzupełnione medianą."""
    wyczyszczony = _czysc(df_przykladowy)
    assert wyczyszczony["ilosc"].isna().sum() == 0


def test_czyszczenie_uzupelnia_rabat_zerem(df_przykladowy):
    """Brakujący rabat powinien być uzupełniony zerem."""
    wyczyszczony = _czysc(df_przykladowy)
    assert wyczyszczony["rabat"].isna().sum() == 0
    assert wyczyszczony.loc[wyczyszczony["id_zamowienia"] == "ZAM-00002", "rabat"].iloc[0] == 0.0


def test_czyszczenie_dodaje_kolumny_czasowe(df_przykladowy):
    """Wyczyszczony DataFrame musi zawierać pochodne kolumny czasowe."""
    wyczyszczony = _czysc(df_przykladowy)
    for kol in ["rok", "miesiac", "tydzien", "dzien_tygodnia"]:
        assert kol in wyczyszczony.columns


def test_czyszczenie_klipuje_ujemny_przychod():
    """Ujemne wartości przychodu muszą być sprowadzone do 0."""
    df = pd.DataFrame(
        {
            "id_zamowienia": ["ZAM-X"],
            "data": pd.to_datetime(["2024-05-01"]),
            "id_klienta": ["KLIENT-X"],
            "kategoria": pd.Categorical(["Książki"]),
            "produkt": pd.Categorical(["Powieść"]),
            "ilosc": [1.0],
            "cena_jednostkowa": [10.0],
            "rabat": [0.0],
            "przychod": [-50.0],
            "koszt": [5.0],
            "zysk": [-55.0],
            "region": pd.Categorical(["Północ"]),
            "metoda_platnosci": pd.Categorical(["Płatność przy odbiorze"]),
        }
    )
    wyczyszczony = _czysc(df)
    assert wyczyszczony["przychod"].iloc[0] >= 0
    assert wyczyszczony["zysk"].iloc[0] >= 0


# ---------------------------------------------------------------------------
# filter_data
# ---------------------------------------------------------------------------


def test_filtr_po_dacie(df_przykladowy):
    """Tylko wiersze w zakresie dat powinny być zwrócone."""
    wyczyszczony = _czysc(df_przykladowy)
    przefiltrowany = filter_data(wyczyszczony, start_date=pd.Timestamp("2024-03-01"), end_date=pd.Timestamp("2024-04-30"))
    assert all(przefiltrowany["data"] >= pd.Timestamp("2024-03-01"))
    assert all(przefiltrowany["data"] <= pd.Timestamp("2024-04-30"))


def test_filtr_po_kategorii(df_przykladowy):
    """Filtr kategorii powinien wykluczyć niezgodne wiersze."""
    wyczyszczony = _czysc(df_przykladowy)
    przefiltrowany = filter_data(wyczyszczony, categories=["Książki"])
    assert set(przefiltrowany["kategoria"].unique()) == {"Książki"}


def test_filtr_po_regionie(df_przykladowy):
    """Filtr regionu powinien wykluczyć niezgodne wiersze."""
    wyczyszczony = _czysc(df_przykladowy)
    przefiltrowany = filter_data(wyczyszczony, regions=["Północ"])
    assert set(przefiltrowany["region"].unique()) == {"Północ"}


def test_pusty_filtr_zwraca_pelny_df(df_przykladowy):
    """Niemożliwy filtr (brak trafień) powinien zwrócić pełny DataFrame."""
    wyczyszczony = _czysc(df_przykladowy)
    przefiltrowany = filter_data(wyczyszczony, categories=["NieIstniejacaKategoria"])
    assert len(przefiltrowany) == len(wyczyszczony)


def test_load_data_rzuca_blad_dla_braku_pliku():
    """FileNotFoundError musi być rzucony dla nieistniejącej ścieżki."""
    with pytest.raises(FileNotFoundError):
        load_data("/nieistniejaca/sciezka/sprzedaz.csv")
