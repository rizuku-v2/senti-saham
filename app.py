"""Entrypoint: sidebar navigation for Predict, Batch CSV, Live News, Market, Monitor."""

import streamlit as st

st.set_page_config(
    page_title="Indonesian stock sentiment",
    page_icon=":material/candlestick_chart:",
    layout="centered",
)

page = st.navigation(
    [
        st.Page(
            "app_pages/prediksi.py",
            title="Predict",
            icon=":material/edit_note:",
            help="Analyze one text: write or paste a post, then see its sentiment and probabilities.",
        ),
        st.Page(
            "app_pages/batch.py",
            title="Batch CSV",
            icon=":material/table_chart:",
            help="Analyze many texts at once from a CSV file, with a summary and result download.",
        ),
        st.Page(
            "app_pages/berita.py",
            title="Live News",
            icon=":material/newspaper:",
            help="Fetch recent market headlines via RSS, translate the global ones, then analyze sentiment.",
        ),
        st.Page(
            "app_pages/market.py",
            title="Market",
            icon=":material/candlestick_chart:",
            help="Jakarta Composite Index (^JKSE) price chart with the latest close and change.",
        ),
        st.Page(
            "app_pages/monitor.py",
            title="Monitor",
            icon=":material/monitoring:",
            help="Prediction log overview: counts and distribution from local usage logs.",
        ),
    ],
    position="sidebar",
)
page.run()
