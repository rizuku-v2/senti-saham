"""Aplikasi Streamlit: Analisis Sentimen Saham Indonesia (IDSMSA)."""

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model_sentimen.joblib"
MAX_CHAR = 2000

CONTOH = {
    "Positif": "Saham BBCA terbang tinggi hari ini, portofolio cuan besar! Kinerja bank ini luar biasa.",
    "Netral": "BCA Expoversary 2024 menawarkan promo suku bunga spesial mulai dari 2,67 persen untuk KPR maupun KKB.",
    "Negatif": "Saham turun terus bikin rugi, portofolio merah semua. Kecewa berat sama market hari ini.",
}

WARNA_LABEL = {"Positive": "green", "Negative": "red", "Neutral": "gray"}

st.set_page_config(
    page_title="Analisis Sentimen Saham Indonesia",
    page_icon="📈",
    layout="centered",
)

st.title("Analisis Sentimen Saham Indonesia 📈")
st.caption("Model LogisticRegression • Akurasi uji 0,781 • F1-macro 0,760 • ROC-AUC OvR 0,911")


@st.cache_resource
def muat_model():
    return joblib.load(MODEL_PATH)


try:
    bundle = muat_model()
except FileNotFoundError:
    st.error("Model tidak ditemukan: model_sentimen.joblib. Letakkan file model di folder aplikasi.")
    st.stop()
except Exception as exc:
    st.error(f"Gagal memuat model: {exc}")
    st.stop()

pipeline = bundle["pipeline"]
classes_info = bundle.get("classes_info", {})

st.subheader("Coba contoh")
kol1, kol2, kol3 = st.columns(3)
if kol1.button("Contoh positif", key="contoh_pos", width="stretch"):
    st.session_state["teks"] = CONTOH["Positif"]
if kol2.button("Contoh netral", key="contoh_net", width="stretch"):
    st.session_state["teks"] = CONTOH["Netral"]
if kol3.button("Contoh negatif", key="contoh_neg", width="stretch"):
    st.session_state["teks"] = CONTOH["Negatif"]

st.text_area(
    "Teks tweet",
    key="teks",
    height=140,
    placeholder="Tulis atau tempel tweet tentang saham di sini…",
)

if st.button("Prediksi", key="prediksi", type="primary", width="stretch"):
    isi = (st.session_state.get("teks") or "").strip()
    if not isi:
        st.warning("Teks masih kosong. Tulis tweet atau pilih salah satu contoh di atas.")
    else:
        if len(isi) > MAX_CHAR:
            isi = isi[:MAX_CHAR]
            st.info(f"Teks lebih dari {MAX_CHAR} karakter, otomatis dipotong.")
        proba = pipeline.predict_proba([isi])[0]
        kelas = list(pipeline.classes_)
        idx = int(proba.argmax())
        label = kelas[idx]
        confidence = float(proba[idx])
        warna = WARNA_LABEL.get(label, "gray")
        st.markdown(f"### Hasil: :{warna}[{label}]")
        st.metric("Confidence", f"{confidence:.1%}")
        df = (
            pd.DataFrame({"Kelas": kelas, "Probabilitas": proba})
            .sort_values("Probabilitas", ascending=False)
            .reset_index(drop=True)
        )
        st.bar_chart(
            df,
            x="Kelas",
            y="Probabilitas",
            alt=f"Diagram probabilitas tiap kelas, tertinggi {label} {confidence:.0%}",
        )

with st.expander("Info model"):
    st.write(f"Model: {bundle.get('model_name', '-')} (multikelas, argmax predict_proba).")
    st.write("Data latih: IDSMSA.csv — 3.288 tweet berlabel Positive/Neutral/Negative.")
    st.write("Metrik uji: akurasi 0,781 • F1-macro 0,760 • ROC-AUC OvR 0,911.")
    for nama, arti in classes_info.items():
        st.write(f"- {nama}: {arti}")

st.divider()
st.caption("Dibuat dengan Streamlit • Model: LogisticRegression (TF-IDF) • Data: IDSMSA")
