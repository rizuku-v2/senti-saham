"""Monitor page: local prediction log overview."""

import pandas as pd
import streamlit as st

from lib_charts import sentiment_bar
from lib_i18n import t
from lib_model import LOG_PATH

st.header(t("mon_header"), icon=":material/monitoring:")
st.caption(t("mon_caption"))

if not LOG_PATH.exists():
    st.info(t("mon_empty").format(page=t("nav_predict")), icon=":material/info:")
    st.stop()

try:
    df = pd.read_csv(LOG_PATH)
except Exception:  # noqa: BLE001 - show as is to the user
    st.error(t("mon_read_err"), icon=":material/warning:")
    st.stop()

if df.empty:
    st.info(t("mon_empty").format(page=t("nav_predict")), icon=":material/info:")
    st.stop()

hitung = df["prediksi"].value_counts() if "prediksi" in df.columns else pd.Series(dtype=int)
m1, m2, m3, m4 = st.columns(4)
m1.metric(t("mon_total"), len(df))
m2.metric("Positive", int(hitung.get("Positive", 0)))
m3.metric("Neutral", int(hitung.get("Neutral", 0)))
m4.metric("Negative", int(hitung.get("Negative", 0)))

with st.container(border=True):
    st.subheader(t("mon_dist"), icon=":material/summarize:")
    dist = hitung.reset_index(name="Count").rename(columns={"prediksi": "Class"})
    st.altair_chart(sentiment_bar(dist, "Class", "Count"), width="stretch")

with st.container(border=True):
    st.subheader(t("mon_recent"), icon=":material/list_alt:")
    st.dataframe(df.tail(20).iloc[::-1], width="stretch", hide_index=True)
