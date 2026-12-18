"""Monitor page: local prediction log overview."""

import pandas as pd
import streamlit as st

from lib_model import LOG_PATH

st.header("Monitor", icon=":material/monitoring:")
st.caption("Local prediction log on this device. The log resets when the Cloud app reboots.")

if not LOG_PATH.exists():
    st.info("No predictions logged yet. Make a prediction on the Predict page first.",
            icon=":material/info:")
    st.stop()

try:
    df = pd.read_csv(LOG_PATH)
except Exception:  # noqa: BLE001 - show as is to the user
    st.error("Could not read the prediction log.", icon=":material/warning:")
    st.stop()

if df.empty:
    st.info("No predictions logged yet. Make a prediction on the Predict page first.",
            icon=":material/info:")
    st.stop()

hitung = df["prediksi"].value_counts() if "prediksi" in df.columns else pd.Series(dtype=int)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total", len(df))
m2.metric("Positive", int(hitung.get("Positive", 0)))
m3.metric("Neutral", int(hitung.get("Neutral", 0)))
m4.metric("Negative", int(hitung.get("Negative", 0)))

with st.container(border=True):
    st.subheader("Prediction distribution", icon=":material/summarize:")
    dist = hitung.reset_index(name="Count").rename(columns={"prediksi": "Class"})
    st.bar_chart(dist, x="Class", y="Count", y_label="",
                 alt="Prediction counts per sentiment class from the local log")

with st.container(border=True):
    st.subheader("Recent predictions", icon=":material/list_alt:")
    st.dataframe(df.tail(20).iloc[::-1], width="stretch", hide_index=True)
