"""Entrypoint: language switch + sidebar navigation."""

import streamlit as st

from lib_i18n import t

st.set_page_config(
    page_title="Indonesian stock sentiment",
    page_icon=":material/candlestick_chart:",
    layout="centered",
)

st.sidebar.radio(
    "Language / Bahasa",
    ["en", "id"],
    format_func=lambda c: {"en": "English", "id": "Indonesia"}[c],
    key="lang",
    horizontal=True,
)

page = st.navigation(
    [
        st.Page(
            "app_pages/prediksi.py",
            title=t("nav_predict"),
            icon=":material/edit_note:",
            help=t("nav_predict_help"),
        ),
        st.Page(
            "app_pages/batch.py",
            title=t("nav_batch"),
            icon=":material/table_chart:",
            help=t("nav_batch_help"),
        ),
        st.Page(
            "app_pages/berita.py",
            title=t("nav_news"),
            icon=":material/newspaper:",
            help=t("nav_news_help"),
        ),
        st.Page(
            "app_pages/market.py",
            title=t("nav_market"),
            icon=":material/candlestick_chart:",
            help=t("nav_market_help"),
        ),
        st.Page(
            "app_pages/monitor.py",
            title=t("nav_monitor"),
            icon=":material/monitoring:",
            help=t("nav_monitor_help"),
        ),
    ],
    position="sidebar",
)
st.sidebar.divider()
st.sidebar.markdown(
    "[![GitHub stars](https://img.shields.io/github/stars/rizuku-v2/senti-saham?style=social)]"
    "(https://github.com/rizuku-v2/senti-saham)"
)
st.sidebar.caption(t("nav_star"))
page.run()
