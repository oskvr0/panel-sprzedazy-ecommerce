"""
generate_data.py
----------------
Generuje syntetyczny dataset e-commerce i zapisuje go do data/sales_data.csv.

Użycie:
    python data/generate_data.py
"""

from __future__ import annotations

import random
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_ZAMOWIEN = 5_000
DATA_POCZATKOWA = "2023-01-01"
DATA_KONCOWA = "2024-12-31"

KATEGORIE = {
    "Elektronika": {"zakres_ceny": (50, 2000), "waga": 0.20},
    "Odzież": {"zakres_ceny": (10, 300), "waga": 0.25},
    "Książki": {"zakres_ceny": (5, 80), "waga": 0.15},
    "Żywność i napoje": {"zakres_ceny": (5, 150), "waga": 0.20},
    "Sport": {"zakres_ceny": (15, 500), "waga": 0.10},
    "Dom i ogród": {"zakres_ceny": (10, 800), "waga": 0.10},
}

REGIONY = ["Północ", "Południe", "Wschód", "Zachód", "Centrum"]

METODY_PLATNOSCI = ["Karta kredytowa", "Karta debetowa", "PayPal", "Przelew bankowy", "Płatność przy odbiorze"]

PRODUKTY: dict[str, list[str]] = {
    "Elektronika": ["Laptop", "Smartfon", "Tablet", "Słuchawki", "Smartwatch", "Aparat", "Telewizor"],
    "Odzież": ["T-shirt", "Jeansy", "Sukienka", "Kurtka", "Sneakersy", "Bluza", "Buty"],
    "Książki": ["Powieść", "Podręcznik", "Komiks", "Biografia", "Książka kucharska", "Poradnik", "Nauka"],
    "Żywność i napoje": ["Kawa", "Herbata", "Odżywka białkowa", "Przekąski", "Witaminy", "Napój energetyczny"],
    "Sport": ["Mata do jogi", "Hantle", "Buty do biegania", "Rower", "Rakieta tenisowa", "Torba sportowa"],
    "Dom i ogród": ["Lampa", "Poduszka", "Doniczka", "Zasłony", "Skrzynka z narzędziami", "Odkurzacz"],
}


def generuj_dane_sprzedazy(n: int = N_ZAMOWIEN, seed: int = SEED) -> pd.DataFrame:
    """Generuje syntetyczny DataFrame ze sprzedażą e-commerce.

    Args:
        n: Liczba zamówień do wygenerowania.
        seed: Ziarno losowości dla powtarzalności.

    Returns:
        DataFrame z rekordami sprzedaży.
    """
    rng = np.random.default_rng(seed)
    random.seed(seed)

    daty = pd.to_datetime(
        rng.integers(
            pd.Timestamp(DATA_POCZATKOWA).value,
            pd.Timestamp(DATA_KONCOWA).value,
            size=n,
        )
    ).normalize()

    nazwy_kategorii = list(KATEGORIE.keys())
    wagi = [KATEGORIE[k]["waga"] for k in nazwy_kategorii]
    kategorie = rng.choice(nazwy_kategorii, size=n, p=wagi)

    produkty = [random.choice(PRODUKTY[kat]) for kat in kategorie]

    ceny_jednostkowe: list[float] = []
    for kat in kategorie:
        lo, hi = KATEGORIE[kat]["zakres_ceny"]
        ceny_jednostkowe.append(round(rng.uniform(lo, hi), 2))

    ilosci = rng.integers(1, 10, size=n)
    rabaty = rng.choice([0, 0.05, 0.10, 0.15, 0.20, 0.25], size=n, p=[0.50, 0.15, 0.15, 0.10, 0.07, 0.03])

    przychody = [round(c * q * (1 - r), 2) for c, q, r in zip(ceny_jednostkowe, ilosci, rabaty)]
    koszty = [round(p * rng.uniform(0.4, 0.7), 2) for p in przychody]
    zyski = [round(p - k, 2) for p, k in zip(przychody, koszty)]

    regiony = rng.choice(REGIONY, size=n)
    metody_platnosci = rng.choice(METODY_PLATNOSCI, size=n)
    id_klientow = rng.integers(1000, 9999, size=n)

    # ~2% brakujących wartości dla realizmu
    maska_rabat = rng.random(n) < 0.02
    maska_ilosc = rng.random(n) < 0.02

    df = pd.DataFrame(
        {
            "id_zamowienia": [f"ZAM-{i+1:05d}" for i in range(n)],
            "data": daty,
            "id_klienta": [f"KLIENT-{cid}" for cid in id_klientow],
            "kategoria": kategorie,
            "produkt": produkty,
            "ilosc": ilosci.astype(float),
            "cena_jednostkowa": ceny_jednostkowe,
            "rabat": rabaty.astype(float),
            "przychod": przychody,
            "koszt": koszty,
            "zysk": zyski,
            "region": regiony,
            "metoda_platnosci": metody_platnosci,
        }
    )

    df.loc[maska_rabat, "rabat"] = np.nan
    df.loc[maska_ilosc, "ilosc"] = np.nan

    return df.sort_values("data").reset_index(drop=True)


if __name__ == "__main__":
    sciezka = Path(__file__).parent / "sales_data.csv"
    df = generuj_dane_sprzedazy()
    df.to_csv(sciezka, index=False)
    print(f"Wygenerowano {len(df)} rekordów → {sciezka}")
