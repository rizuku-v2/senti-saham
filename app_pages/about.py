"""About page: author attribution and project identity (landing page)."""

import streamlit as st

from lib_i18n import t
from lib_model import BASE_DIR

IMG = BASE_DIR / "gambar"

st.image(str(BASE_DIR / "social-preview.png"))
st.header(t("ab_header"), icon=":material/badge:")
st.caption(t("ab_caption"))

logo_col, author_col = st.columns([1, 2])
logo_col.image(str(IMG / "logo_unindra.png"), width=220)
with author_col:
    with st.container(border=True):
        st.subheader(t("ab_author"), icon=":material/person:")
        st.markdown(t("ab_body"))

with st.container(border=True):
    st.subheader(t("ab_project"), icon=":material/description:")
    st.markdown(t("ab_project_body"))
    k1, k2, k3 = st.columns(3)
    k1.metric("F1-macro", "0.748")
    k2.metric("Fresh-test gain", "+0.063")
    k3.metric("Training texts", "3,034")

with st.container(border=True):
    st.subheader("Stack", icon=":material/layers:")
    st.markdown("Python, scikit-learn, Streamlit, FastAPI, yfinance, feedparser, Altair, Docker.")

st.page_link("app_pages/overview.py", label=t("ab_enter"), icon=":material/dashboard:")
