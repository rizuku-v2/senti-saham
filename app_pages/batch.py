"""Batch analysis page: upload a CSV with many texts."""

import pandas as pd
import streamlit as st
from pandas.api.types import is_string_dtype

from lib_model import DATA_PATH, bundle_atau_stop

bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
kelas = list(pipeline.classes_)

st.header("Batch CSV analysis", icon=":material/table_chart:")
st.caption("Upload a CSV with a text column (posts from X/Threads/Stockbit, headlines) to analyze it all at once.")

with st.container(border=True):
    berkas = st.file_uploader("CSV file", type=["csv"], key="batch_file",
                              help="A CSV file with at least one text column.")
    pakai_contoh = st.button("Use sample data (200 IDSMSA tweets)", key="batch_contoh",
                             icon=":material/science:")
    if pakai_contoh:
        st.session_state["batch_df"] = pd.read_csv(DATA_PATH).sample(
            200, random_state=42).reset_index(drop=True)
        st.session_state["batch_src"] = "sample"

if berkas is not None:
    try:
        st.session_state["batch_df"] = pd.read_csv(berkas)
        st.session_state["batch_src"] = berkas.name
    except Exception as exc:  # noqa: BLE001 - show as is to the user
        st.error(f"Could not read the CSV: {exc}")
        st.stop()

df = st.session_state.get("batch_df")
if df is None:
    st.info("Upload a CSV or use the sample data to start.", icon=":material/upload_file:")
    st.stop()

if df.empty:
    st.warning("The CSV is empty (0 rows).", icon=":material/warning:")
    st.stop()

kolom_teks = [c for c in df.columns if is_string_dtype(df[c])]
if not kolom_teks:
    st.warning("No text column found in this CSV.", icon=":material/warning:")
    st.stop()

default_idx = next((i for i, c in enumerate(kolom_teks)
                    if c.lower() in ("sentence", "teks", "text", "tweet")), 0)
kolom = st.selectbox("Text column", kolom_teks, index=default_idx, key="batch_kolom")
maks = st.slider("Max rows", 50, 2000, 500, step=50, key="batch_maks",
                 help="Limit the rows so the analysis stays fast.")

teks = df[kolom].dropna().astype(str)
teks = teks[teks.str.strip() != ""].head(maks)
st.caption(f"Source: {st.session_state.get('batch_src', '-')} - {len(teks)} texts ready.")

if st.button("Run analysis", key="batch_run", type="primary",
             icon=":material/play_arrow:", width="stretch"):
    if teks.empty:
        st.warning("No valid texts in this column.", icon=":material/warning:")
        st.stop()
    bar = st.progress(0, text="Analyzing...")
    hasil = []
    chunk = 200
    for i in range(0, len(teks), chunk):
        pot = teks.iloc[i:i + chunk]
        proba = pipeline.predict_proba(pot.tolist())
        for t, p in zip(pot, proba):
            j = int(p.argmax())
            hasil.append({"text": t[:300], "prediction": kelas[j],
                          "confidence": round(float(p[j]), 4)})
        bar.progress(min((i + chunk) / len(teks), 1.0))
    bar.empty()
    st.session_state["batch_hasil"] = pd.DataFrame(hasil)

out = st.session_state.get("batch_hasil")
if out is None:
    st.stop()

with st.container(border=True):
    st.subheader("Summary", icon=":material/summarize:")
    hitung = out["prediction"].value_counts().reindex(kelas, fill_value=0)
    m1, m2, m3 = st.columns(3)
    m1.metric("Positive", int(hitung.get("Positive", 0)))
    m2.metric("Neutral", int(hitung.get("Neutral", 0)))
    m3.metric("Negative", int(hitung.get("Negative", 0)))
    dist = hitung.reset_index(name="Count").rename(columns={"prediction": "Class"})
    st.bar_chart(dist, x="Class", y="Count", y_label="",
                 alt="Sentiment distribution of the batch analysis")

with st.container(border=True):
    st.subheader("Results per text", icon=":material/list_alt:")
    st.dataframe(out, width="stretch", hide_index=True)
    st.download_button("Download results (CSV)", out.to_csv(index=False).encode("utf-8"),
                       file_name="hasil_sentimen.csv", mime="text/csv",
                       icon=":material/download:", key="batch_dl")
