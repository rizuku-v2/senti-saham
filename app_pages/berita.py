"""Halaman berita live: ambil headline pasar modal via RSS, analisis sentimennya."""

import pandas as pd
import streamlit as st

from lib_model import BADGE, bundle_atau_stop

RSS_URL = "https://www.cnbcindonesia.com/market/rss"
SUMBER = "CNBC Indonesia - Market"
KEYWORDS = ("saham", "ihsg", "bursa", "emiten", "investor", "dividen", "rupiah",
            "dolar", "ojk", "sekuritas", "bank", "bumn", "laba", "rugi", "cuan",
            "obligasi", "reksadana", "ipo", "idx", "bei", "asing", "the fed",
            "suku bunga", "inflasi")


@st.cache_data(ttl=900, show_spinner=False)
def ambil_berita():
    import feedparser

    feed = feedparser.parse(RSS_URL, agent="senti-saham/1.0")
    rows = []
    for e in feed.entries:
        judul = (e.get("title") or "").strip()
        if judul:
            rows.append({"judul": judul, "link": e.get("link", ""),
                         "tanggal": e.get("published", "")})
    return rows


bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
kelas = list(pipeline.classes_)

st.header("Berita live", icon=":material/newspaper:")
st.caption(f"Sumber: {SUMBER} (RSS, refresh per 15 menit) • Model yang sama, teks apa pun.")

kol_a, kol_b = st.columns([1, 1])
muat = kol_a.button("Muat berita terkini", key="berita_muat", type="primary",
                    icon=":material/refresh:", width="stretch")
if kol_b.button("Refresh paksa", key="berita_refresh", icon=":material/sync:",
                width="stretch"):
    ambil_berita.clear()
    muat = True

if muat or "berita_rows" in st.session_state:
    if muat or "berita_rows" not in st.session_state:
        with st.spinner("Mengambil headline…"):
            try:
                st.session_state["berita_rows"] = ambil_berita()
            except Exception as exc:  # noqa: BLE001 - tampilkan apa adanya
                st.error(f"Gagal mengambil RSS: {exc}")
                st.stop()
    rows = st.session_state["berita_rows"]
    if not rows:
        st.warning("Feed kosong. Coba refresh paksa.", icon=":material/warning:")
        st.stop()

    hanya_pasar = st.toggle("Hanya headline pasar modal", value=True, key="berita_filter",
                            help="Saring dengan kata kunci saham, IHSG, emiten, dll.")
    if hanya_pasar:
        rows = [r for r in rows if any(k in r["judul"].lower() for k in KEYWORDS)]
    st.caption(f"{len(rows)} headline siap dianalisis.")

    if st.button("Analisis sentimen", key="berita_run", type="primary",
                 icon=":material/play_arrow:", width="stretch"):
        bar = st.progress(0, text="Menganalisis…")
        hasil = []
        for i, r in enumerate(rows):
            p = pipeline.predict_proba([r["judul"]])[0]
            j = int(p.argmax())
            hasil.append({"judul": r["judul"], "link": r["link"],
                          "prediksi": kelas[j], "confidence": round(float(p[j]), 4)})
            bar.progress((i + 1) / len(rows))
        bar.empty()
        st.session_state["berita_hasil"] = pd.DataFrame(hasil)

out = st.session_state.get("berita_hasil")
if out is not None and not out.empty:
    with st.container(border=True):
        st.subheader("Ringkasan", icon=":material/summarize:")
        hitung = out["prediksi"].value_counts()
        m1, m2, m3 = st.columns(3)
        m1.metric("Positive", int(hitung.get("Positive", 0)))
        m2.metric("Neutral", int(hitung.get("Neutral", 0)))
        m3.metric("Negative", int(hitung.get("Negative", 0)))
        dist = hitung.reset_index(name="Jumlah").rename(columns={"prediksi": "Kelas"})
        st.bar_chart(dist, x="Kelas", y="Jumlah", y_label="",
                     alt="Distribusi sentimen headline berita")
    for _, r in out.iterrows():
        teks_b, warna_b, ikon_b = BADGE.get(r["prediksi"], (r["prediksi"], "gray", ""))
        with st.container(border=True):
            st.markdown(f"**[{r['judul']}]({r['link']})**" if r["link"] else f"**{r['judul']}**")
            c1, c2 = st.columns([1, 1], vertical_alignment="center")
            c1.badge(teks_b, icon=ikon_b, color=warna_b)
            c2.caption(f"Confidence {r['confidence']:.1%}")
    st.download_button("Unduh hasil (CSV)", out.to_csv(index=False).encode("utf-8"),
                       file_name="hasil_berita.csv", mime="text/csv",
                       icon=":material/download:", key="berita_dl")
