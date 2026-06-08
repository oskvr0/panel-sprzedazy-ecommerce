# 🛒 Panel Sprzedaży E-Commerce

Interaktywny panel danych zbudowany w **Streamlit** i **Plotly**, analizujący syntetyczne dane sprzedaży e-commerce z lat 2023–2024.

---

## Opis projektu

Panel umożliwia eksplorację wyników sprzedaży według kategorii produktów, regionów i okresu czasu. Zawiera karty KPI, analizę trendów, porównania i wykresy rozkładów — wszystkie filtrowane w czasie rzeczywistym z panelu bocznego.

---

## Źródło danych i schemat

Dane są w całości **syntetyczne** — wygenerowane za pomocą NumPy/Pandas z ustalonym ziarnem losowości. Brak danych osobowych (PII).

| Kolumna | Typ | Opis |
|---|---|---|
| `id_zamowienia` | string | Unikalny identyfikator zamówienia |
| `data` | datetime | Data zamówienia (2023-01-01 – 2024-12-31) |
| `id_klienta` | string | Zanonimizowany identyfikator klienta |
| `kategoria` | kategoria | Kategoria produktu (6 typów) |
| `produkt` | kategoria | Nazwa produktu |
| `ilosc` | int | Liczba zakupionych jednostek |
| `cena_jednostkowa` | float | Cena za jednostkę (PLN) |
| `rabat` | float | Stawka rabatu (0–0,25) |
| `przychod` | float | Przychód netto po rabacie |
| `koszt` | float | Koszt własny sprzedanych towarów |
| `zysk` | float | Przychód minus koszt |
| `region` | kategoria | Region sprzedaży (Północ/Południe/Wschód/Zachód/Centrum) |
| `metoda_platnosci` | kategoria | Rodzaj płatności |

---

## Instalacja i uruchomienie

### Wymagania

- Python 3.11+
- pip

### Kroki

```bash
# 1. Sklonuj repozytorium i wejdź do folderu
git clone <adres-repozytorium>
cd ecommerce-dashboard

# 2. Utwórz i aktywuj środowisko wirtualne
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Zainstaluj zależności
pip install -r requirements.txt

# 4. Wygeneruj dataset
python data/generate_data.py

# 5. Uruchom panel
streamlit run app.py
```

Aplikacja uruchamia się pod adresem http://localhost:8501.

---

## Uruchomienie testów

```bash
pytest tests/ -v
```

---

## Elementy interaktywne

| # | Element | Lokalizacja |
|---|---|---|
| 1 | Wybór zakresu dat | Panel boczny |
| 2 | Multiselect kategorii produktów | Panel boczny |
| 3 | Multiselect regionów | Panel boczny |
| 4 | Multiselect metod płatności | Panel boczny |
| 5 | Wybór metryki (przychód/zysk/zamówienia) | Panel boczny |
| 6 | Granularność czasu (tygodniowo/miesięcznie/kwartalnie) | Panel boczny |
| 7 | Eksport przefiltrowanych danych CSV | Obszar główny |
| 8 | Eksport podsumowania KPI CSV | Obszar główny |

## Wizualizacje

| # | Typ wykresu | Opis |
|---|---|---|
| 1 | Wykres liniowy (trend) | Przychód lub zysk w czasie |
| 2 | Poziomy wykres słupkowy | Metryka według kategorii produktu |
| 3 | Mapa cieplna | Kategoria × Region |
| 4 | Wykres słupkowy | Metryka według regionu |
| 5 | Wykres pudełkowy (rozkład) | Rozkład wartości zamówień według kategorii |
| 6 | Wykres punktowy | Przychód vs. Zysk na zamówienie |

---

## Znane ograniczenia

- Dane są syntetyczne — trendy nie odzwierciedlają żadnego realnego rynku.
- Wykres scatter próbkuje maksymalnie 1500 punktów dla wydajności.
- Brak backendu bazodanowego; wszystkie dane ładowane z pliku CSV do pamięci.

## Możliwe ulepszenia

- Podłączenie do realnej bazy danych (PostgreSQL / DuckDB).
- Prognozowanie trendu (Prophet / statsmodels).
- Deployment na Streamlit Community Cloud lub Docker.
- Eksport raportu do PDF.

---

## Etyka i prywatność

Wszystkie dane są syntetyczne. Brak danych osobowych. Identyfikatory klientów to losowe liczby bez powiązania z rzeczywistymi osobami.
