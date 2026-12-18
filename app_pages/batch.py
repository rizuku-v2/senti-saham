"""Halaman analisis batch: upload CSV berisi banyak teks."""

import pandas as pd
import streamlit as st
from pandas.api.types import is_string_dtype

from lib_model import DATA_PATH, bundle_atau_stop

bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
kelas = list(pipeline.classes_)

st.header("Analisis batch CSV", icon=":material/table_chart:")
st.caption("Unggah CSV berisi kolom teks (postingan X/Threads/Stockbit, headline) untuk dianalisis sekaligus.")

with st.container(border=True):
    berkas = st.file_uploader("File CSV", type=["csv"], key="batch_file",
                              help="CSV dengan minimal satu kolom teks.")
    pakai_contoh = st.button("Pakai data contoh (200 tweet IDSMSA)", key="batch_contoh",
                             icon=":material/science:")
    if pakai_contoh:
        st.session_state["batch_df"] = pd.read_csv(DATA_PATH).sample(
            200, random_state=42).reset_index(drop=True)
        st.session_state["batch_src"] = "contoh"

if berkas is not None:
    try:
        st.session_state["batch_df"] = pd.read_csv(berkas)
        st.session_state["batch_src"] = berkas.name
    except Exception as exc:  # noqa: BLE001 - tampilkan apa adanya ke user
        st.error(f"Gagal membaca CSV: {exc}")
        st.stop()

df = st.session_state.get("batch_df")
if df is None:
    st.info("Unggah CSV atau pakai data contoh untuk mulai.", icon=":material/upload_file:")
    st.stop()

if df.empty:
    st.warning("CSV kosong (0 baris).", icon=":material/warning:")
    st.stop()

kolom_teks = [c for c in df.columns if is_string_dtype(df[c])]
if not kolom_teks:
    st.warning("Tidak ada kolom teks di CSV ini.", icon=":material/warning:")
    st.stop()

default_idx = next((i for i, c in enumerate(kolom_teks)
                    if c.lower() in ("sentence", "teks", "text", "tweet")), 0)
kolom = st.selectbox("Kolom teks", kolom_teks, index=default_idx, key="batch_kolom")
maks = st.slider("Maksimal baris", 50, 2000, 500, step=50, key="batch_maks",
                 help="Batasi agar analisis tetap cepat.")

teks = df[kolom].dropna().astype(str)
teks = teks[teks.str.strip() != ""].head(maks)
st.caption(f"Sumber: {st.session_state.get('batch_src', '-')} • {len(teks)} teks siap dianalisis.")

if st.button("Jalankan analisis", key="batch_run", type="primary",
             icon=":material/play_arrow:", width="stretch"):
    if teks.empty:
        st.warning("Tidak ada teks valid pada kolom ini.", icon=":material/warning:")
        st.stop()
    bar = st.progress(0, text="Menganalisis…")
    hasil = []
    chunk = 200
    for i in range(0, len(teks), chunk):
        pot = teks.iloc[i:i + chunk]
        proba = pipeline.predict_proba(pot.tolist())
        for t, p in zip(pot, proba):
            j = int(p.argmax())
            hasil.append({"teks": t[:300], "prediksi": kelas[j],
                          "confidence": round(float(p[j]), 4)})
        bar.progress(min((i + chunk) / len(teks), 1.0))
    bar.empty()
    st.session_state["batch_hasil"] = pd.DataFrame(hasil)

out = st.session_state.get("batch_hasil")
if out is None:
    st.stop()

with st.container(border=True):
    st.subheader("Ringkasan", icon=":material/summarize:")
    hitung = out["prediksi"].value_counts().reindex(kelas, fill_value=0)
    m1, m2, m3 = st.columns(3)
    m1.metric("Positive", int(hitung.get("Positive", 0)))
    m2.metric("Neutral", int(hitung.get("Neutral", 0)))
    m3.metric("Negative", int(hitung.get("Negative", 0)))
    dist = hitung.reset_index(name="Jumlah").rename(columns={"prediksi": "Kelas"})
    st.bar_chart(dist, x="Kelas", y="Jumlah", y_label="",
                 alt="Distribusi sentimen hasil analisis batch")

with st.container(border=True):
    st.subheader("Hasil per teks", icon=":material/list_alt:")
    st.dataframe(out, width="stretch", hide_index=True)
    st.download_button("Unduh hasil (CSV)", out.to_csv(index=False).encode("utf-8"),
                       file_name="hasil_sentimen.csv", mime="text/csv",
                       icon=":material/download:", key="batch_dl")
