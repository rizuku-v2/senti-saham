"""Live news page: fetch market headlines via RSS, translate global ones, analyze sentiment."""

import pandas as pd
import streamlit as st

from lib_model import BADGE, bundle_atau_stop, translate_to_id

RSS_ID = "https://www.cnbcindonesia.com/market/rss"
SOURCE_ID = "CNBC Indonesia Market"
RSS_GLOBAL = "https://www.cnbc.com/id/100003114/device/rss/rss.html"
SOURCE_GLOBAL = "CNBC US Markets"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 senti-saham/1.0")
KEYWORDS_ID = ("saham", "ihsg", "bursa", "emiten", "investor", "dividen", "rupiah",
               "dolar", "ojk", "sekuritas", "bank", "bumn", "laba", "rugi", "cuan",
               "obligasi", "reksadana", "ipo", "idx", "bei", "asing", "the fed",
               "suku bunga", "inflasi")
KEYWORDS_EN = ("stock", "market", "share", "nasdaq", "dow", "s&p", "wall street",
               "fed", "inflation", "earning", "ipo", "dividend", "treasury",
               "recession", "interest rate", "rate cut", "investor", "bank")
TRANSLATE_CAP = 40


@st.cache_data(ttl=900, show_spinner=False)
def fetch_feed(url):
    """Fetch one RSS feed with a browser user agent. Raises on failure."""
    import feedparser
    import requests

    resp = requests.get(url, headers={"User-Agent": UA}, timeout=20)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)
    rows = []
    for e in feed.entries:
        title = (e.get("title") or "").strip()
        if title:
            rows.append({"title": title, "link": e.get("link", ""),
                         "date": e.get("published", "")})
    return rows


def load_source(url, source, lang):
    rows = fetch_feed(url)
    for r in rows:
        r["source"] = source
        r["lang"] = lang
    return rows


bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
kelas = list(pipeline.classes_)

st.header("Live news", icon=":material/newspaper:")
st.caption("RSS headlines, refreshed every 15 minutes. English headlines are machine-translated "
           "to Indonesian first because the model only reads Indonesian.")

sumber = st.segmented_control(
    "News source",
    ["Indonesian", "Global", "Combined"],
    default="Indonesian",
    key="news_source",
    help="Indonesian: CNBC Indonesia. Global: CNBC US markets. Combined: both feeds.",
)

kol_a, kol_b = st.columns([1, 1])
muat = kol_a.button("Load latest news", key="berita_muat", type="primary",
                    icon=":material/refresh:", width="stretch")
if kol_b.button("Force refresh", key="berita_refresh", icon=":material/sync:",
                width="stretch"):
    fetch_feed.clear()
    muat = True

loaded_src = st.session_state.get("berita_src_loaded")
if muat or ("berita_rows" in st.session_state and loaded_src == sumber):
    if muat or "berita_rows" not in st.session_state:
        with st.spinner("Fetching headlines..."):
            rows = []
            if sumber in ("Indonesian", "Combined"):
                try:
                    rows += load_source(RSS_ID, SOURCE_ID, "id")
                except Exception:  # noqa: BLE001 - network failure, friendly message
                    st.error("Could not fetch the Indonesian feed. Check your connection and try again.",
                             icon=":material/warning:")
                    st.stop()
            if sumber in ("Global", "Combined"):
                try:
                    rows += load_source(RSS_GLOBAL, SOURCE_GLOBAL, "en")
                except Exception:  # noqa: BLE001 - global feed down, report it
                    if sumber == "Global":
                        st.error("Global feed is unreachable right now, so global headlines are unavailable. "
                                 "Try the Indonesian source instead.",
                                 icon=":material/warning:")
                        st.stop()
                    st.warning("Global feed is unreachable, showing Indonesian headlines only.",
                               icon=":material/warning:")
            st.session_state["berita_rows"] = rows
            st.session_state["berita_src_loaded"] = sumber
            st.session_state.pop("berita_hasil", None)
    rows = st.session_state["berita_rows"]
    if not rows:
        st.warning("Feed is empty. Try a force refresh.", icon=":material/warning:")
        st.stop()

    hanya_pasar = st.toggle("Only market headlines", value=True, key="berita_filter",
                            help="Filter with market keywords such as stocks, IHSG, emiten, Fed.")
    if hanya_pasar:
        rows = [r for r in rows
                if any(k in r["title"].lower()
                       for k in (KEYWORDS_ID if r["lang"] == "id" else KEYWORDS_EN))]
    st.caption(f"{len(rows)} headlines ready.")

    if st.button("Analyze sentiment", key="berita_run", type="primary",
                 icon=":material/play_arrow:", width="stretch"):
        en_rows = [r for r in rows if r["lang"] == "en"]
        translations = {}
        if en_rows:
            if len(en_rows) > TRANSLATE_CAP:
                st.info(f"Translate path is capped at {TRANSLATE_CAP} headlines; "
                        f"translating the first {TRANSLATE_CAP} of {len(en_rows)}.",
                        icon=":material/translate:")
                en_rows = en_rows[:TRANSLATE_CAP]
            gagal = 0
            tbar = st.progress(0, text="Translating English headlines...")
            for i, r in enumerate(en_rows):
                try:
                    translations[r["title"]] = translate_to_id(r["title"])
                except Exception:  # noqa: BLE001 - keep original on failure
                    translations[r["title"]] = r["title"]
                    gagal += 1
                tbar.progress((i + 1) / len(en_rows))
            tbar.empty()
            if gagal:
                st.warning(f"{gagal} headlines could not be translated and were analyzed "
                           f"in English (accuracy lower).", icon=":material/warning:")
            else:
                st.caption("English headlines were machine-translated to Indonesian. "
                           "The model only reads Indonesian, so accuracy on translated text is lower.")
        bar = st.progress(0, text="Analyzing...")
        hasil = []
        for i, r in enumerate(rows):
            teks_id = translations.get(r["title"], r["title"])
            p = pipeline.predict_proba([teks_id])[0]
            j = int(p.argmax())
            hasil.append({"title": r["title"], "link": r["link"],
                          "translation": translations.get(r["title"], ""),
                          "source": r.get("source", ""),
                          "prediction": kelas[j],
                          "confidence": round(float(p[j]), 4)})
            bar.progress((i + 1) / len(rows))
        bar.empty()
        st.session_state["berita_hasil"] = pd.DataFrame(hasil)

out = st.session_state.get("berita_hasil")
if out is not None and not out.empty:
    with st.container(border=True):
        st.subheader("Summary", icon=":material/summarize:")
        hitung = out["prediction"].value_counts()
        m1, m2, m3 = st.columns(3)
        m1.metric("Positive", int(hitung.get("Positive", 0)))
        m2.metric("Neutral", int(hitung.get("Neutral", 0)))
        m3.metric("Negative", int(hitung.get("Negative", 0)))
        dist = hitung.reset_index(name="Count").rename(columns={"prediction": "Class"})
        st.bar_chart(dist, x="Class", y="Count", y_label="",
                     alt="Sentiment distribution of news headlines")
    for _, r in out.iterrows():
        teks_b, warna_b, ikon_b = BADGE.get(r["prediction"], (r["prediction"], "gray", ""))
        with st.container(border=True):
            st.markdown(f"**[{r['title']}]({r['link']})**" if r["link"] else f"**{r['title']}**")
            if r.get("translation"):
                st.caption(f"ID: {r['translation']}")
            c1, c2 = st.columns([1, 1], vertical_alignment="center")
            c1.badge(teks_b, icon=ikon_b, color=warna_b)
            c2.caption(f"Confidence {r['confidence']:.1%}")
    st.download_button("Download results (CSV)", out.to_csv(index=False).encode("utf-8"),
                       file_name="hasil_berita.csv", mime="text/csv",
                       icon=":material/download:", key="berita_dl")
