"""Live news page: fetch market headlines via RSS, translate global ones, analyze sentiment."""

import pandas as pd
import streamlit as st

from lib_charts import sentiment_bar
from lib_emiten import emiten_section
from lib_i18n import t
from lib_model import BADGE, bundle_atau_stop, translate_to_id

RSS_ID = "https://www.cnbcindonesia.com/market/rss"
SOURCE_ID = "CNBC Indonesia Market"
RSS_GLOBAL = "https://www.cnbc.com/id/100003114/device/rss/rss.html"
SOURCE_GLOBAL = "CNBC US Markets"
FEEDS_ID = (
    (RSS_ID, SOURCE_ID),
    ("https://rss.tempo.co/bisnis", "Tempo Bisnis"),
    ("https://feed.liputan6.com/rss/bisnis", "Liputan6 Bisnis"),
    ("https://www.republika.co.id/rss/ekonomi", "Republika Ekonomi"),
    ("https://sindikasi.okezone.com/index.php/rss/11/RSS2.0/", "Okezone Economy"),
)
FEEDS_GLOBAL = (
    (RSS_GLOBAL, SOURCE_GLOBAL),
    ("https://www.marketwatch.com/rss/marketpulse", "MarketWatch MarketPulse"),
    ("https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EGSPC&region=US&lang=en-US",
     "Yahoo Finance S&P 500"),
)
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 senti-saham/1.0")
KEYWORDS_ID = ("saham", "ihsg", "bursa", "emiten", "investor", "dividen", "rupiah",
               "dolar", "ojk", "sekuritas", "bank", "bumn", "laba", "rugi", "cuan",
               "obligasi", "reksadana", "ipo", "idx", "bei", "asing",
               "suku bunga", "inflasi")
KEYWORDS_EN = ("stock", "market", "share", "nasdaq", "dow", "s&p", "wall street",
               "fed", "inflation", "earning", "ipo", "dividend", "treasury",
               "recession", "interest rate", "rate cut", "investor", "bank",
               "jobs", "payroll", "unemployment", "gdp", "tariff", "rally",
               "selloff", "sell-off", "bitcoin", "crypto")
TRANSLATE_CAP = 40


@st.cache_data(ttl=900, show_spinner=False)
def fetch_feed(url):
    """Fetch one RSS feed with a browser user agent. Raises on failure."""
    import feedparser

    feed = feedparser.parse(url, agent=UA)
    rows = []
    for e in feed.entries:
        judul = (e.get("title") or "").strip()
        if judul:
            rows.append({"title": judul, "link": e.get("link", "")})
    if not rows:
        raise ValueError("empty feed")
    return rows


def load_source(url, source, lang):
    rows = fetch_feed(url)
    return [{"title": r["title"], "link": r["link"], "source": source, "lang": lang}
            for r in rows]


def load_group(feeds, lang):
    """Fetch every feed in a group; one dead feed never kills the rest.

    Returns (rows, failed): rows deduplicated by title plus link, and the
    names of sources that failed so the page can name them.
    """
    rows, failed, seen = [], [], set()
    for url, source in feeds:
        try:
            for r in load_source(url, source, lang):
                key = (r["title"].strip().lower(), r["link"])
                if key not in seen:
                    seen.add(key)
                    rows.append(r)
        except Exception:  # noqa: BLE001 - per-feed failure, reported by name
            failed.append(source)
    return rows, failed


def warn_failed(failed):
    """Bilingual per-feed notice without needing a new i18n key."""
    if failed:
        st.warning(f"Feed tidak terjangkau / unreachable: {', '.join(failed)}",
                   icon=":material/warning:")


bundle = bundle_atau_stop()
pipeline = bundle["pipeline"]
kelas = list(pipeline.classes_)

st.header(t("news_header"), icon=":material/newspaper:")
st.caption(t("news_caption"))

OPT_LABEL = {"id": t("news_opt_id"), "global": t("news_opt_global"), "both": t("news_opt_both")}
sumber = st.segmented_control(
    t("news_source"),
    ["id", "global", "both"],
    format_func=lambda c: OPT_LABEL[c],
    default="id",
    key="news_source",
    help=t("news_source_help"),
)

kol_a, kol_b = st.columns([1, 1])
muat = kol_a.button(t("news_load"), key="berita_muat", type="primary",
                    icon=":material/refresh:", width="stretch")
if kol_b.button(t("news_force"), key="berita_refresh", icon=":material/sync:",
                width="stretch"):
    fetch_feed.clear()
    muat = True

loaded_src = st.session_state.get("berita_src_loaded")
if muat or ("berita_rows" in st.session_state and loaded_src == sumber):
    if muat or "berita_rows" not in st.session_state:
        with st.spinner(t("news_fetching")):
            rows = []
            if sumber in ("id", "both"):
                rows_id, gagal_id = load_group(FEEDS_ID, "id")
                if not rows_id:
                    st.error(t("news_err_id"), icon=":material/warning:")
                    st.stop()
                warn_failed(gagal_id)
                rows += rows_id
            if sumber in ("global", "both"):
                rows_en, gagal_en = load_group(FEEDS_GLOBAL, "en")
                if not rows_en:
                    if sumber == "global":
                        st.error(t("news_err_global"), icon=":material/warning:")
                        st.stop()
                    st.warning(t("news_warn_global"), icon=":material/warning:")
                else:
                    warn_failed(gagal_en)
                    rows += rows_en
            st.session_state["berita_rows"] = rows
            st.session_state["berita_src_loaded"] = sumber
            st.session_state.pop("berita_hasil", None)
    rows = st.session_state["berita_rows"]
    if not rows:
        st.warning(t("news_empty"), icon=":material/warning:")
        st.stop()

    hanya_pasar = st.toggle(t("news_filter"), value=True, key="berita_filter",
                            help=t("news_filter_help"))
    if hanya_pasar:
        rows = [r for r in rows
                if any(k in r["title"].lower()
                       for k in (KEYWORDS_ID if r["lang"] == "id" else KEYWORDS_EN))]
    st.caption(t("news_ready").format(n=len(rows)))

    if st.button(t("news_run"), key="berita_run", type="primary",
                 icon=":material/play_arrow:", width="stretch"):
        en_rows = [r for r in rows if r["lang"] == "en"]
        translations = {}
        with st.status(t("news_translating") if en_rows else t("news_progress"), expanded=True) as s:
            if en_rows:
                if len(en_rows) > TRANSLATE_CAP:
                    s.write(t("news_cap").format(cap=TRANSLATE_CAP, n=len(en_rows)))
                    en_rows = en_rows[:TRANSLATE_CAP]
                gagal = 0
                tbar = st.progress(0, text=t("news_translating"))
                for i, r in enumerate(en_rows):
                    try:
                        translations[r["title"]] = translate_to_id(r["title"])
                    except Exception:  # noqa: BLE001 - keep original on failure
                        translations[r["title"]] = r["title"]
                        gagal += 1
                    tbar.progress((i + 1) / len(en_rows))
                tbar.empty()
                s.write(t("news_tr_ok") if not gagal else t("news_tr_fail").format(n=gagal))
            bar = st.progress(0, text=t("news_progress"))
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
            s.update(label=t("news_done").format(n=len(rows)), state="complete", expanded=False)
        st.session_state["berita_hasil"] = pd.DataFrame(hasil)

if st.session_state.get("berita_src_loaded") != sumber:
    st.session_state.pop("berita_hasil", None)

out = st.session_state.get("berita_hasil")
if out is not None and not out.empty:
    with st.container(border=True):
        st.subheader(t("news_summary"), icon=":material/summarize:")
        hitung = out["prediction"].value_counts()
        m1, m2, m3 = st.columns(3)
        m1.metric("Positive", int(hitung.get("Positive", 0)))
        m2.metric("Neutral", int(hitung.get("Neutral", 0)))
        m3.metric("Negative", int(hitung.get("Negative", 0)))
        dist = hitung.reset_index(name="Count").rename(columns={"prediction": "Class"})
        st.altair_chart(sentiment_bar(dist, "Class", "Count"), width="stretch")
    for _, r in out.iterrows():
        teks_b, warna_b, ikon_b = BADGE.get(r["prediction"], (r["prediction"], "gray", ""))
        with st.container(border=True):
            st.markdown(f"**[{r['title']}]({r['link']})**" if r["link"] else f"**{r['title']}**")
            if r.get("translation"):
                st.caption(f"ID: {r['translation']}")
            c1, c2 = st.columns([1, 1], vertical_alignment="center")
            c1.badge(teks_b, icon=ikon_b, color=warna_b)
            c2.caption(f"{t('pred_conf')} {r['confidence']:.1%}")
    st.download_button(t("news_dl"), out.to_csv(index=False).encode("utf-8"),
                       file_name="hasil_berita.csv", mime="text/csv",
                       icon=":material/download:", key="berita_dl")
    emiten_section(out.assign(text=out["title"]), "text", "prediction")
