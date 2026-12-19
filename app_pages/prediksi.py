"""Predict page: analyze one text."""

import pandas as pd
import streamlit as st

from lib_charts import sentiment_bar
from lib_i18n import t
from lib_model import BADGE, MAX_CHAR, bundle_atau_stop, log_prediction, save_correction, translate_to_id

SAMPLES = {
    "Positive": "Saham BBCA terbang tinggi hari ini, portofolio cuan besar! Kinerja bank ini luar biasa.",
    "Neutral": "BCA Expoversary 2024 menawarkan promo suku bunga spesial mulai dari 2,67 persen untuk KPR maupun KKB.",
    "Negative": "Saham turun terus bikin rugi, portofolio merah semua. Kecewa berat sama market hari ini.",
}
SAMPLE_LABEL = {"Positive": "pred_pos", "Neutral": "pred_neu", "Negative": "pred_neg"}

bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
classes_info = bundle.get("classes_info", {})

qp = st.query_params
if "text" in qp and "teks" not in st.session_state:
    st.session_state["teks"] = qp["text"][:MAX_CHAR]

st.header(t("pred_header"), icon=":material/candlestick_chart:")
st.caption(t("pred_caption"))

with st.container(border=True):
    st.subheader(t("pred_samples"), icon=":material/touch_app:")
    kol1, kol2, kol3 = st.columns(3)
    for kol, name, key, ikon in (
        (kol1, "Positive", "contoh_pos", ":material/sentiment_satisfied:"),
        (kol2, "Neutral", "contoh_net", ":material/sentiment_neutral:"),
        (kol3, "Negative", "contoh_neg", ":material/sentiment_dissatisfied:"),
    ):
        if kol.button(t(SAMPLE_LABEL[name]), key=key, icon=ikon, width="stretch"):
            st.session_state["teks"] = SAMPLES[name]
    st.caption(t("pred_samples_note"))

    st.text_area(
        t("pred_label"),
        key="teks",
        height=140,
        placeholder=t("pred_ph"),
    )
    en_on = st.checkbox(
        t("pred_en"),
        key="en_translate",
        help=t("pred_en_help"),
    )
    klik = st.button(t("pred_btn"), key="prediksi", type="primary",
                     icon=":material/auto_awesome:", width="stretch")

isi = (st.session_state.get("teks") or "").strip()
if klik:
    if not isi:
        st.warning(t("pred_empty"), icon=":material/edit_note:")
    else:
        if len(isi) > MAX_CHAR:
            isi = isi[:MAX_CHAR]
            st.toast(t("pred_cut").format(n=MAX_CHAR))
        used = isi
        translated = None
        if en_on:
            with st.spinner(t("pred_translating")):
                try:
                    translated = translate_to_id(isi)
                    used = translated
                except Exception:  # noqa: BLE001 - network failure, continue on original
                    st.error(t("pred_tr_fail"), icon=":material/translate:")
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
        st.subheader(t("pred_result"), icon=":material/query_stats:")
        if res.get("translated"):
            st.write(f"Translation: {res['translated']}")
            st.caption(t("pred_tr_caption"))
        r1, r2 = st.columns([1, 1], vertical_alignment="center")
        r1.badge(teks_badge, icon=ikon_badge, color=warna_badge)
        r2.metric(t("pred_conf"), f"{res['confidence']:.1%}")
        df = (
            pd.DataFrame({"Class": res["kelas"], "Probability": res["proba"]})
            .sort_values("Probability", ascending=False)
            .reset_index(drop=True)
        )
        st.altair_chart(sentiment_bar(df, "Class", "Probability"), width="stretch")
        st.write(t("pred_fix"))
        f1, f2, f3 = st.columns(3)
        for col, name, key in ((f1, "Positive", "fix_pos"),
                               (f2, "Neutral", "fix_neu"),
                               (f3, "Negative", "fix_neg")):
            if col.button(t(SAMPLE_LABEL[name]), key=key, width="stretch"):
                if save_correction(res["teks"], res["label"], name):
                    st.success(t("pred_fix_thanks").format(name=name), icon=":material/check:")
                else:
                    st.error(t("pred_fix_fail"), icon=":material/warning:")

with st.expander(t("pred_info"), icon=":material/info:"):
    st.write(t("pred_info1").format(m=bundle.get("model_name", "-")))
    st.write(t("pred_info2"))
    st.write(t("pred_info3"))
    for nama, arti in classes_info.items():
        st.write(f"- {nama}: {arti}")

with st.expander(t("disclaimer_title"), key="disclaimer_exp", icon=":material/warning:"):
    st.write(t("disclaimer_full"))

with st.expander(t("pred_api"), icon=":material/api:"):
    st.caption(t("pred_api_cap"))
    st.code('curl -X POST http://localhost:8000/predict '
            '-H "Content-Type: application/json" '
            '-d \'{"text": "Saham BBCA terbang"}\'', language="bash")
    st.code('import requests\n'
            'r = requests.post("http://localhost:8000/predict",\n'
            '                  json={"text": "Saham BBCA terbang"})\n'
            'print(r.json())', language="python")

st.caption(t("pred_footer"))
