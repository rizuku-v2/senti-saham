"""Batch analysis page: upload a CSV with many texts."""

import pandas as pd
import streamlit as st
from pandas.api.types import is_string_dtype

from lib_charts import sentiment_bar
from lib_emiten import emiten_section
from lib_i18n import t
from lib_model import DATA_PATH, bundle_atau_stop

bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
kelas = list(pipeline.classes_)

st.header(t("batch_header"), icon=":material/table_chart:")
st.caption(t("batch_caption"))

with st.container(border=True):
    berkas = st.file_uploader(t("batch_file"), type=["csv"], key="batch_file",
                              help=t("batch_file_help"))
    pakai_contoh = st.button(t("batch_sample"), key="batch_contoh",
                             icon=":material/science:")
    if pakai_contoh:
        st.session_state["batch_df"] = pd.read_csv(DATA_PATH).sample(
            200, random_state=42).reset_index(drop=True)
        st.session_state["batch_src"] = t("batch_src_sample")
        st.session_state.pop("batch_hasil", None)

if berkas is None:
    st.session_state.pop("batch_upload_sig", None)
elif not pakai_contoh:
    sig = (berkas.name, berkas.size)
    if st.session_state.get("batch_upload_sig") != sig:
        try:
            st.session_state["batch_df"] = pd.read_csv(berkas)
            st.session_state["batch_src"] = berkas.name
            st.session_state["batch_upload_sig"] = sig
            st.session_state.pop("batch_hasil", None)
        except Exception as exc:  # noqa: BLE001 - show as is to the user
            st.error(t("batch_read_err").format(exc=exc))
            st.stop()

df = st.session_state.get("batch_df")
if df is None:
    st.info(t("batch_none"), icon=":material/upload_file:")
    st.stop()

if df.empty:
    st.warning(t("batch_empty"), icon=":material/warning:")
    st.stop()

kolom_teks = [c for c in df.columns if is_string_dtype(df[c])]
if not kolom_teks:
    st.warning(t("batch_nocol"), icon=":material/warning:")
    st.stop()

default_idx = next((i for i, c in enumerate(kolom_teks)
                    if c.lower() in ("sentence", "teks", "text", "tweet")), 0)
kolom = st.selectbox(t("batch_col"), kolom_teks, index=default_idx, key="batch_kolom")
maks = st.slider(t("batch_max"), 50, 2000, 500, step=50, key="batch_maks",
                 help=t("batch_max_help"))

teks = df[kolom].dropna().astype(str)
teks = teks[teks.str.strip() != ""].head(maks)
st.caption(t("batch_ready").format(src=st.session_state.get("batch_src", "-"), n=len(teks)))

if st.button(t("batch_run"), key="batch_run", type="primary",
             icon=":material/play_arrow:", width="stretch"):
    if teks.empty:
        st.warning(t("batch_novalid"), icon=":material/warning:")
        st.stop()
    with st.status(t("batch_progress"), expanded=True) as s:
        bar = st.progress(0, text=t("batch_progress"))
        hasil = []
        chunk = 200
        for i in range(0, len(teks), chunk):
            pot = teks.iloc[i:i + chunk]
            proba = pipeline.predict_proba(pot.tolist())
            for txt, p in zip(pot, proba):
                j = int(p.argmax())
                hasil.append({"text": txt[:300], "prediction": kelas[j],
                              "confidence": round(float(p[j]), 4)})
            bar.progress(min((i + chunk) / len(teks), 1.0))
        bar.empty()
        s.update(label=t("batch_done").format(n=len(teks)), state="complete", expanded=False)
    st.session_state["batch_hasil"] = pd.DataFrame(hasil)

out = st.session_state.get("batch_hasil")
if out is None:
    st.stop()

with st.container(border=True):
    st.subheader(t("batch_summary"), icon=":material/summarize:")
    hitung = out["prediction"].value_counts().reindex(kelas, fill_value=0)
    m1, m2, m3 = st.columns(3)
    m1.metric("Positive", int(hitung.get("Positive", 0)))
    m2.metric("Neutral", int(hitung.get("Neutral", 0)))
    m3.metric("Negative", int(hitung.get("Negative", 0)))
    dist = hitung.reset_index(name="Count").rename(columns={"prediction": "Class"})
    st.altair_chart(sentiment_bar(dist, "Class", "Count"), width="stretch")

with st.container(border=True):
    st.subheader(t("batch_results"), icon=":material/list_alt:")
    st.dataframe(out, width="stretch", hide_index=True)
    st.download_button(t("batch_dl"), out.to_csv(index=False).encode("utf-8"),
                       file_name="hasil_sentimen.csv", mime="text/csv",
                       icon=":material/download:", key="batch_dl")

emiten_section(out, "text", "prediction")
