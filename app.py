"""Entrypoint: navigasi sidebar Prediksi + Batch CSV."""

import streamlit as st

st.set_page_config(
    page_title="Sentimen saham Indonesia",
    page_icon=":material/candlestick_chart:",
    layout="centered",
)

halaman = st.navigation(
    [
        st.Page(
            "app_pages/prediksi.py",
            title="Prediksi",
            icon=":material/edit_note:",
            help="Analisis satu teks: tulis atau tempel tweet lalu lihat sentimen dan probabilitasnya.",
        ),
        st.Page(
            "app_pages/batch.py",
            title="Batch CSV",
            icon=":material/table_chart:",
            help="Analisis banyak teks sekaligus dari file CSV, dengan ringkasan dan unduhan hasil.",
        ),
    ],
    position="sidebar",
)
halaman.run()
