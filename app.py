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

BADGE = {
    "Positive": ("Positive", "green", ":material/trending_up:"),
    "Negative": ("Negative", "red", ":material/trending_down:"),
    "Neutral": ("Neutral", "gray", ":material/trending_flat:"),
}

st.set_page_config(
    page_title="Sentimen saham Indonesia",
    page_icon=":material/candlestick_chart:",
    layout="centered",
)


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

st.title("Sentimen saham Indonesia", icon=":material/candlestick_chart:")
st.caption("LogisticRegression (TF-IDF) • Akurasi uji 0,781 • F1-macro 0,760 • ROC-AUC OvR 0,911")

with st.container(border=True):
    st.subheader("Coba contoh", icon=":material/touch_app:")
    kol1, kol2, kol3 = st.columns(3)
    if kol1.button("Positif", key="contoh_pos", icon=":material/sentiment_satisfied:",
                   width="stretch"):
        st.session_state["teks"] = CONTOH["Positif"]
    if kol2.button("Netral", key="contoh_net", icon=":material/sentiment_neutral:",
                   width="stretch"):
        st.session_state["teks"] = CONTOH["Netral"]
    if kol3.button("Negatif", key="contoh_neg", icon=":material/sentiment_dissatisfied:",
                   width="stretch"):
        st.session_state["teks"] = CONTOH["Negatif"]

    st.text_area(
        "Teks tweet",
        key="teks",
        height=140,
        placeholder="Tulis atau tempel tweet tentang saham di sini…",
    )
    klik = st.button("Prediksi sentimen", key="prediksi", type="primary",
                     icon=":material/auto_awesome:", width="stretch")

isi = (st.session_state.get("teks") or "").strip()
if klik:
    if not isi:
        st.warning("Teks masih kosong. Tulis tweet atau pilih salah satu contoh di atas.",
                   icon=":material/edit_note:")
    else:
        if len(isi) > MAX_CHAR:
            isi = isi[:MAX_CHAR]
            st.toast(f"Teks dipotong ke {MAX_CHAR} karakter.")
        proba = pipeline.predict_proba([isi])[0]
        kelas = list(pipeline.classes_)
        idx = int(proba.argmax())
        label = kelas[idx]
        confidence = float(proba[idx])
        teks_badge, warna_badge, ikon_badge = BADGE.get(label, (label, "gray", ""))
        with st.container(border=True):
            st.subheader("Hasil prediksi", icon=":material/query_stats:")
            r1, r2 = st.columns([1, 1], vertical_alignment="center")
            r1.badge(teks_badge, icon=ikon_badge, color=warna_badge)
            r2.metric("Confidence", f"{confidence:.1%}")
            df = (
                pd.DataFrame({"Kelas": kelas, "Probabilitas": proba})
                .sort_values("Probabilitas", ascending=False)
                .reset_index(drop=True)
            )
            st.bar_chart(
                df,
                x="Kelas",
                y="Probabilitas",
                y_label="",
                alt=f"Diagram probabilitas tiap kelas, tertinggi {label} {confidence:.0%}",
            )

with st.expander("Info model", icon=":material/info:"):
    st.write(f"Model: {bundle.get('model_name', '-')} (multikelas, argmax predict_proba).")
    st.write("Data latih: IDSMSA.csv — 3.288 tweet berlabel Positive/Neutral/Negative.")
    st.write("Metrik uji: akurasi 0,781 • F1-macro 0,760 • ROC-AUC OvR 0,911.")
    for nama, arti in classes_info.items():
        st.write(f"- {nama}: {arti}")

st.caption("Dibuat dengan Streamlit • Model: LogisticRegression (TF-IDF) • Data: IDSMSA")
