"""
app.py
------
Panel Sprzedaży E-Commerce.

Uruchomienie:
    streamlit run app.py
"""

from __future__ import annotations

import io
import logging
from pathlib import Path

import pandas as pd
import streamlit as st

from src import analytics, charts
from src.data_loader import filter_data, load_data

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[logging.FileHandler("dashboard.log"), logging.StreamHandler()],
)

st.set_page_config(
    page_title="Panel Sprzedaży",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}

/* Ukryj elementy Streamlit */
#MainMenu, footer, [data-testid="stHeader"], [data-testid="stToolbar"],
.stDeployButton, .viewerBadge_link__qRIco { display: none !important; }

/* Tło */
.stApp { background: #F1F5F9; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #E2E8F0 !important;
    min-width: 230px !important;
    max-width: 230px !important;
}
[data-testid="stSidebar"] > div { padding: 1.25rem 1rem !important; }

/* Sidebar — tagi multiselect (zamiana czerwonych na niebieskie) */
[data-testid="stSidebar"] span[data-baseweb="tag"] {
    background-color: #EFF6FF !important;
    color: #1D4ED8 !important;
    border-radius: 4px !important;
    border: none !important;
    font-size: 0.75rem !important;
    font-weight: 500 !important;
    padding: 2px 6px !important;
}
[data-testid="stSidebar"] span[data-baseweb="tag"] svg { color: #93C5FD !important; }

/* Sidebar — pola input */
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="input"] {
    background: #F8FAFC !important;
    border-color: #E2E8F0 !important;
    border-radius: 7px !important;
    font-size: 0.8125rem !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div:hover {
    border-color: #CBD5E1 !important;
}

/* Sidebar — etykiety */
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stRadio label {
    font-size: 0.75rem !important;
    font-weight: 500 !important;
    color: #374151 !important;
}

/* Sidebar — divider */
[data-testid="stSidebar"] hr {
    border: none !important;
    border-top: 1px solid #F1F5F9 !important;
    margin: 0.75rem 0 !important;
}

/* Radio poziomo */
[data-testid="stSidebar"] .stRadio > div {
    flex-direction: row !important;
    gap: 12px !important;
    flex-wrap: wrap !important;
}
[data-testid="stSidebar"] .stRadio > div label {
    font-size: 0.8rem !important;
    color: #374151 !important;
}

/* Główna treść */
.block-container {
    padding: 2rem 2rem 2rem !important;
    max-width: 1600px !important;
}

/* Nagłówek */
.page-title {
    font-size: 1.25rem;
    font-weight: 700;
    color: #0F172A;
    letter-spacing: -0.02em;
    margin: 0 0 4px 0;
}
.page-subtitle {
    font-size: 0.8125rem;
    color: #94A3B8;
    margin: 0 0 1.5rem 0;
    font-weight: 400;
}

/* KPI karty */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 16px 18px;
    box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    height: 100%;
}
.kpi-label {
    font-size: 0.675rem;
    font-weight: 600;
    color: #94A3B8;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin-bottom: 8px;
    display: block;
}
.kpi-value {
    font-size: 1.4rem;
    font-weight: 700;
    color: #0F172A;
    letter-spacing: -0.02em;
    line-height: 1;
}
.kpi-unit {
    font-size: 0.8rem;
    font-weight: 500;
    color: #CBD5E1;
    margin-left: 3px;
}

/* Karty wykresów */
.chart-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 18px 18px 2px;
    box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    margin-bottom: 12px;
}
.chart-title {
    font-size: 0.8125rem;
    font-weight: 600;
    color: #1E293B;
    margin: 0 0 2px 0;
}
.chart-subtitle {
    font-size: 0.7rem;
    color: #CBD5E1;
    margin: 0 0 4px 0;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

/* Wnioski */
.insight-box {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 3px solid #2563EB;
    border-radius: 8px;
    padding: 14px 18px;
    margin-top: 4px;
}
.insight-title {
    font-size: 0.675rem;
    font-weight: 600;
    color: #2563EB;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin: 0 0 6px 0;
}
.insight-text {
    font-size: 0.85rem;
    color: #374151;
    line-height: 1.65;
    margin: 0;
}

/* Sidebar etykiety sekcji */
.sidebar-label {
    font-size: 0.675rem;
    font-weight: 600;
    color: #94A3B8;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    margin-bottom: 6px;
    display: block;
}

/* Przyciski pobierania */
.stDownloadButton > button {
    background: #0F172A !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 7px !important;
    font-size: 0.8125rem !important;
    font-weight: 500 !important;
    padding: 0.5rem 1rem !important;
    height: auto !important;
    width: 100% !important;
    transition: background 0.15s !important;
}
.stDownloadButton > button:hover { background: #1E293B !important; }
</style>
"""

METRYKI = {"przychod": "Przychód", "zysk": "Zysk", "zamowienia": "Zamówienia"}

DATA_PATH = Path(__file__).parent / "data" / "sales_data.csv"


@st.cache_data(show_spinner=False)
def pobierz_dane() -> pd.DataFrame:
    return load_data(DATA_PATH)


def kpi_card(label: str, value: str, unit: str = "") -> str:
    return (
        f'<div class="kpi-card">'
        f'<span class="kpi-label">{label}</span>'
        f'<div class="kpi-value">{value}'
        f'<span class="kpi-unit">{unit}</span></div>'
        f"</div>"
    )


def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)

    try:
        df_full = pobierz_dane()
    except FileNotFoundError:
        st.error("Nie znaleziono pliku z danymi. Uruchom: python data/generate_data.py")
        st.stop()

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown('<span class="sidebar-label">Zakres dat</span>', unsafe_allow_html=True)
        min_data = df_full["data"].min().date()
        max_data = df_full["data"].max().date()
        zakres_dat = st.date_input(
            "Zakres dat", value=(min_data, max_data),
            min_value=min_data, max_value=max_data,
            label_visibility="collapsed",
        )
        if len(zakres_dat) == 2:
            data_od, data_do = pd.Timestamp(zakres_dat[0]), pd.Timestamp(zakres_dat[1])
        else:
            data_od, data_do = pd.Timestamp(min_data), pd.Timestamp(max_data)

        st.divider()
        st.markdown('<span class="sidebar-label">Filtrowanie</span>', unsafe_allow_html=True)

        wszystkie_kat = sorted(df_full["kategoria"].cat.categories.tolist())
        wybrane_kat = st.multiselect("Kategoria", options=wszystkie_kat, default=wszystkie_kat)

        wszystkie_reg = sorted(df_full["region"].cat.categories.tolist())
        wybrane_reg = st.multiselect("Region", options=wszystkie_reg, default=wszystkie_reg)

        wszystkie_mp = sorted(df_full["metoda_platnosci"].cat.categories.tolist())
        wybrane_mp = st.multiselect("Metoda płatności", options=wszystkie_mp, default=wszystkie_mp)

        st.divider()
        st.markdown('<span class="sidebar-label">Widok</span>', unsafe_allow_html=True)

        metryka = st.selectbox(
            "Metryka", options=list(METRYKI.keys()),
            format_func=lambda x: METRYKI[x],
            label_visibility="collapsed",
        )
        granularnosc = st.radio(
            "Granularność", options=["Tygodniowo", "Miesięcznie", "Kwartalnie"],
            index=1, horizontal=True,
        )
        freq = {"Tygodniowo": "W", "Miesięcznie": "ME", "Kwartalnie": "QE"}[granularnosc]

    # ── Filtrowanie ──────────────────────────────────────────────────────────
    df = filter_data(
        df_full,
        start_date=data_od, end_date=data_do,
        categories=wybrane_kat or None,
        regions=wybrane_reg or None,
        payment_methods=wybrane_mp or None,
    )

    if df.empty:
        st.warning("Brak danych dla wybranych filtrów.")
        st.stop()

    # ── Nagłówek ─────────────────────────────────────────────────────────────
    st.markdown(
        f'<p class="page-title">Panel sprzedaży e-commerce</p>'
        f'<p class="page-subtitle">'
        f'{data_od.strftime("%d.%m.%Y")} – {data_do.strftime("%d.%m.%Y")}'
        f'&nbsp;&nbsp;·&nbsp;&nbsp;{len(df):,} zamówień</p>',
        unsafe_allow_html=True,
    )

    # ── KPI — każda karta w osobnej kolumnie ─────────────────────────────────
    kpi = analytics.oblicz_kpi(df)
    kpi_dane = [
        ("Przychód",          f"{kpi['laczny_przychod']:,.0f}",          "PLN"),
        ("Zysk",              f"{kpi['laczny_zysk']:,.0f}",               "PLN"),
        ("Zamówienia",        f"{kpi['liczba_zamowien']:,}",              ""),
        ("Śr. wartość zam.",  f"{kpi['srednia_wartosc_zamowienia']:,.0f}", "PLN"),
        ("Marża zysku",       f"{kpi['marza_zysku_pct']:.1f}",           "%"),
        ("Unikalnych klientów", f"{kpi['unikalni_klienci']:,}",           ""),
    ]
    for col, (label, value, unit) in zip(st.columns(6), kpi_dane):
        col.markdown(kpi_card(label, value, unit), unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    metryka_pl = METRYKI[metryka]

    # ── Wiersz 1: Trend + Kategorie ──────────────────────────────────────────
    kol1, kol2 = st.columns([3, 2], gap="medium")

    with kol1:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown(f'<p class="chart-title">Trend — {metryka_pl}</p><p class="chart-subtitle">{granularnosc}</p>', unsafe_allow_html=True)
        agg_czas = analytics.przychod_w_czasie(df, freq=freq)
        st.plotly_chart(charts.wykres_trendu(agg_czas, metric=metryka), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with kol2:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown(f'<p class="chart-title">{metryka_pl} według kategorii</p><p class="chart-subtitle">sortowanie malejące</p>', unsafe_allow_html=True)
        agg_kat = analytics.przychod_wedlug_kategorii(df)
        st.plotly_chart(charts.wykres_kategorii(agg_kat, metric=metryka), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Wiersz 2: Mapa cieplna + Region ──────────────────────────────────────
    kol3, kol4 = st.columns(2, gap="medium")

    with kol3:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown('<p class="chart-title">Mapa cieplna</p><p class="chart-subtitle">kategoria × region</p>', unsafe_allow_html=True)
        pivot = analytics.mapa_cieplna_kategoria_region(df, metric=metryka)
        st.plotly_chart(charts.wykres_mapa_cieplna(pivot, metric=metryka), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with kol4:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown(f'<p class="chart-title">{metryka_pl} według regionu</p><p class="chart-subtitle">porównanie regionów</p>', unsafe_allow_html=True)
        agg_reg = analytics.przychod_wedlug_regionu(df)
        st.plotly_chart(charts.wykres_regionow(agg_reg, metric=metryka), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Wiersz 3: Rozkład + Scatter ───────────────────────────────────────────
    kol5, kol6 = st.columns(2, gap="medium")
    dist_df = analytics.rozklad_wartosci_zamowien(df)

    with kol5:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown('<p class="chart-title">Rozkład wartości zamówień</p><p class="chart-subtitle">wąsy i wartości odstające</p>', unsafe_allow_html=True)
        st.plotly_chart(charts.wykres_rozkladu(dist_df), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with kol6:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown('<p class="chart-title">Przychód vs. Zysk</p><p class="chart-subtitle">próbka 1 500 zamówień</p>', unsafe_allow_html=True)
        st.plotly_chart(charts.wykres_scatter(dist_df), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Wnioski ───────────────────────────────────────────────────────────────
    top_kat = agg_kat.iloc[0]
    top_reg = agg_reg.iloc[0]
    wzrost_df = analytics.miesieczny_wzrost(df).dropna(subset=["wzrost_pct"])
    sredni_wzrost = wzrost_df["wzrost_pct"].mean() if not wzrost_df.empty else 0.0

    st.markdown(
        '<div class="insight-box">'
        '<p class="insight-title">Podsumowanie</p>'
        f'<p class="insight-text">'
        f'Najwyższy przychód generuje kategoria <strong>{top_kat["kategoria"]}</strong> '
        f'({top_kat["przychod"]:,.0f} PLN, marża {top_kat["zysk"]/top_kat["przychod"]*100:.1f}%). '
        f'Dominującym regionem jest <strong>{top_reg["region"]}</strong> '
        f'({top_reg["przychod"]:,.0f} PLN). '
        f'Średni miesięczny wzrost: <strong>{sredni_wzrost:+.1f}%</strong>.'
        f"</p></div>",
        unsafe_allow_html=True,
    )

    # ── Eksport ───────────────────────────────────────────────────────────────
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    ek1, ek2, _ = st.columns([1, 1, 4], gap="medium")

    with ek1:
        buf = io.StringIO()
        df.drop(columns=["rok", "miesiac", "nazwa_miesiaca", "tydzien", "dzien_tygodnia"], errors="ignore").to_csv(buf, index=False)
        st.download_button("Pobierz dane (CSV)", data=buf.getvalue(), file_name="sprzedaz_filtrowana.csv", mime="text/csv")

    with ek2:
        st.download_button("Pobierz KPI (CSV)", data=pd.DataFrame([kpi]).to_csv(index=False), file_name="kpi.csv", mime="text/csv")


if __name__ == "__main__":
    main()
