"""Predict page: analyze one text."""

import pandas as pd
import streamlit as st

from lib_model import BADGE, MAX_CHAR, bundle_atau_stop, log_prediction, save_correction, translate_to_id

SAMPLES = {
    "Positive": "Saham BBCA terbang tinggi hari ini, portofolio cuan besar! Kinerja bank ini luar biasa.",
    "Neutral": "BCA Expoversary 2024 menawarkan promo suku bunga spesial mulai dari 2,67 persen untuk KPR maupun KKB.",
    "Negative": "Saham turun terus bikin rugi, portofolio merah semua. Kecewa berat sama market hari ini.",
}

bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
classes_info = bundle.get("classes_info", {})

st.header("Indonesian stock sentiment", icon=":material/candlestick_chart:")
st.caption("LogisticRegression (TF-IDF) - test accuracy 0.767 - F1-macro 0.748 - ROC-AUC OvR 0.907")

with st.container(border=True):
    st.subheader("Try a sample", icon=":material/touch_app:")
    kol1, kol2, kol3 = st.columns(3)
    if kol1.button("Positive", key="contoh_pos", icon=":material/sentiment_satisfied:",
                   width="stretch"):
        st.session_state["teks"] = SAMPLES["Positive"]
    if kol2.button("Neutral", key="contoh_net", icon=":material/sentiment_neutral:",
                   width="stretch"):
        st.session_state["teks"] = SAMPLES["Neutral"]
    if kol3.button("Negative", key="contoh_neg", icon=":material/sentiment_dissatisfied:",
                   width="stretch"):
        st.session_state["teks"] = SAMPLES["Negative"]
    st.caption("Samples stay in Indonesian because the model only reads Indonesian. "
               "Write Indonesian text, or tick the translate box below for English input.")

    st.text_area(
        "Post text",
        key="teks",
        height=140,
        placeholder="Write or paste a post (X, Threads, Stockbit) or a headline about stocks...",
    )
    en_on = st.checkbox(
        "English input? auto-translate",
        key="en_translate",
        help="Machine-translate English text to Indonesian before prediction. Accuracy on translated text is lower.",
    )
    klik = st.button("Predict sentiment", key="prediksi", type="primary",
                     icon=":material/auto_awesome:", width="stretch")

isi = (st.session_state.get("teks") or "").strip()
if klik:
    if not isi:
        st.warning("Text is still empty. Write a post or pick one of the samples above.",
                   icon=":material/edit_note:")
    else:
        if len(isi) > MAX_CHAR:
            isi = isi[:MAX_CHAR]
            st.toast(f"Text cut to {MAX_CHAR} characters.")
        used = isi
        translated = None
        if en_on:
            with st.spinner("Translating to Indonesian..."):
                try:
                    translated = translate_to_id(isi)
                    used = translated
                except Exception:  # noqa: BLE001 - network failure, continue on original
                    st.error("Auto-translate failed (translation service unreachable). "
                             "Prediction continues on the original text.",
                             icon=":material/translate:")
        proba = pipeline.predict_proba([used])[0]
        kelas = list(pipeline.classes_)
        idx = int(proba.argmax())
        label = kelas[idx]
        confidence = float(proba[idx])
        log_prediction("predict", label, confidence)
        st.session_state["pred_result"] = {
            "label": label,
            "confidence": confidence,
            "kelas": kelas,
            "proba": [float(p) for p in proba],
            "teks": used[:500],
            "translated": translated,
        }

res = st.session_state.get("pred_result")
if res:
    teks_badge, warna_badge, ikon_badge = BADGE.get(res["label"], (res["label"], "gray", ""))
    with st.container(border=True):
        st.subheader("Prediction result", icon=":material/query_stats:")
        if res.get("translated"):
            st.write(f"Translation: {res['translated']}")
            st.caption("Translated from English by machine. The model only reads Indonesian, "
                       "so accuracy on translated text is lower.")
        r1, r2 = st.columns([1, 1], vertical_alignment="center")
        r1.badge(teks_badge, icon=ikon_badge, color=warna_badge)
        r2.metric("Confidence", f"{res['confidence']:.1%}")
        df = (
            pd.DataFrame({"Class": res["kelas"], "Probability": res["proba"]})
            .sort_values("Probability", ascending=False)
            .reset_index(drop=True)
        )
        st.bar_chart(
            df,
            x="Class",
            y="Probability",
            y_label="",
            alt=f"Probability per class, highest {res['label']} {res['confidence']:.0%}",
        )
        st.write("Wrong prediction? Correct it:")
        f1, f2, f3 = st.columns(3)
        for col, name, key in ((f1, "Positive", "fix_pos"),
                               (f2, "Neutral", "fix_neu"),
                               (f3, "Negative", "fix_neg")):
            if col.button(name, key=key, width="stretch"):
                if save_correction(res["teks"], res["label"], name):
                    st.success(f"Thanks, saved as {name}.", icon=":material/check:")
                else:
                    st.error("Could not save the correction.", icon=":material/warning:")

with st.expander("Model info", icon=":material/info:"):
    st.write(f"Model: {bundle.get('model_name', '-')} (multiclass, argmax of predict_proba).")
    st.write("Training data: IDSMSA (2,630 tweets) + 404 fresh headlines, 3,034 texts labeled Positive/Neutral/Negative.")
    st.write("IDSMSA test metrics: accuracy 0.767, F1-macro 0.748, ROC-AUC OvR 0.907. Fresh-test F1-macro 0.505 (baseline 0.442).")
    for nama, arti in classes_info.items():
        st.write(f"- {nama}: {arti}")

st.caption("Built with Streamlit - Model: LogisticRegression (TF-IDF) - Data: IDSMSA")
