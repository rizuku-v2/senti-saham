"""Entrypoint: language switch + sidebar navigation."""

import streamlit as st
from streamlit_extras.metric_cards import style_metric_cards

from lib_i18n import t

st.set_page_config(
    page_title="Indonesian stock sentiment",
    page_icon=":material/candlestick_chart:",
    layout="wide",
)
st.logo("gambar/logo_unindra.png", link="https://unindra.ac.id", size="large")
style_metric_cards(
    background_color="#1E293B",
    border_color="#334155",
    border_left_color="#60A5FA",
    border_size_px=1,
    border_radius_px=6,
    box_shadow=True,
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
            "app_pages/about.py",
            title=t("nav_about"),
            icon=":material/badge:",
            help=t("nav_about_help"),
            default=True,
        ),
        st.Page(
            "app_pages/overview.py",
            title=t("nav_overview"),
            icon=":material/dashboard:",
            help=t("nav_overview_help"),
        ),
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
        st.Page(
            "app_pages/referensi.py",
            title=t("nav_ref"),
            icon=":material/menu_book:",
            help=t("nav_ref_help"),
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
st.sidebar.caption(t("disclaimer_short"))
st.sidebar.markdown("Built by [Rizki Fadhilah](https://github.com/rizuku-v2)")
page.run()
