"""Monitor page: local log overview plus sentiment-vs-price trends."""

import altair as alt
import pandas as pd
import streamlit as st

from lib_charts import sentiment_bar
from lib_i18n import t
from lib_model import BASE_DIR, DATA_PATH, LOG_PATH, load_jkse

SCORE = {"Positive": 1.0, "Neutral": 0.0, "Negative": -1.0}

st.header(t("mon_header"), icon=":material/monitoring:")
st.caption(t("mon_caption"))

with st.container(border=True):
    st.subheader(t("mon_trend_hist"), icon=":material/history:")
    smsa = pd.read_csv(DATA_PATH, usecols=["Tweet Date", "Sentiment"])
    smsa["date"] = pd.to_datetime(smsa["Tweet Date"], format="mixed", utc=True).dt.tz_localize(None)
    smsa["score"] = smsa["Sentiment"].map(SCORE)
    monthly = smsa.resample("ME", on="date")["score"].mean().reset_index()
    try:
        px = load_jkse("max")
        if isinstance(px.columns, pd.MultiIndex):
            px.columns = px.columns.get_level_values(0)
        mpx = px["Close"].dropna().resample("ME").last().reset_index()
        mpx.columns = ["date", "Close"]
        hist = monthly.merge(mpx, on="date", how="inner")
        if hist.empty:
            raise ValueError("no price overlap")
        st.altair_chart(
            alt.layer(
                alt.Chart(hist).mark_line(color="#34D399", point=True).encode(
                    x=alt.X("date:T", title=None),
                    y=alt.Y("score:Q", title="Net sentiment", scale=alt.Scale(domain=[-1, 1])),
                    tooltip=["date", alt.Tooltip("score:Q", format=".2f")]),
                alt.Chart(hist).mark_line(color="#60A5FA", strokeDash=[4, 4]).encode(
                    x=alt.X("date:T", title=None),
                    y=alt.Y("Close:Q", title="IHSG"),
                    tooltip=[alt.Tooltip("Close:Q", format=",.0f")]),
            ).resolve_scale(y="independent").properties(height=280),
            width="stretch",
        )
    except Exception:  # noqa: BLE001 - offline, sentiment only
        st.altair_chart(
            alt.Chart(monthly).mark_line(color="#34D399", point=True).encode(
                x=alt.X("date:T", title=None),
                y=alt.Y("score:Q", title="Net sentiment", scale=alt.Scale(domain=[-1, 1])),
                tooltip=["date", alt.Tooltip("score:Q", format=".2f")]).properties(height=280),
            width="stretch",
        )

with st.container(border=True):
    st.subheader(t("mon_trend_log"), icon=":material/timeline:")
    try:
        logdf = pd.read_csv(LOG_PATH) if LOG_PATH.exists() else pd.DataFrame()
    except Exception:  # noqa: BLE001 - corrupt log, friendly message
        st.error(t("mon_read_err"), icon=":material/warning:")
        st.stop()
    if logdf.empty or "prediksi" not in logdf.columns or "tanggal" not in logdf.columns:
        st.info(t("mon_empty").format(page=t("nav_predict")), icon=":material/info:")
    else:
        days = pd.to_datetime(logdf["tanggal"], format="mixed", errors="coerce").dt.date
        valid = logdf.assign(day=days).dropna(subset=["day"])
        daily = valid.assign(score=valid["prediksi"].map(SCORE)).groupby("day")["score"].mean()
        if daily.nunique() == 0 or len(daily) < 2:
            st.info(t("mon_need_days"), icon=":material/info:")
        else:
            dd = daily.reset_index()
            dd.columns = ["date", "score"]
            dd["date"] = pd.to_datetime(dd["date"])
            try:
                span = (dd["date"].max() - dd["date"].min()).days
                per = "1mo" if span < 31 else ("3mo" if span < 93 else ("1y" if span < 370 else "max"))
                px = load_jkse(per)
                if isinstance(px.columns, pd.MultiIndex):
                    px.columns = px.columns.get_level_values(0)
                dpx = px["Close"].dropna().reset_index()
                if dpx.empty:
                    raise ValueError("no price data")
                dpx.columns = ["date", "Close"]
                dpx["date"] = pd.to_datetime(dpx["date"]).dt.tz_localize(None)
                st.altair_chart(
                    alt.layer(
                        alt.Chart(dd).mark_line(color="#34D399", point=True).encode(
                            x=alt.X("date:T", title=None),
                            y=alt.Y("score:Q", title="Net sentiment",
                                    scale=alt.Scale(domain=[-1, 1])),
                            tooltip=["date", alt.Tooltip("score:Q", format=".2f")]),
                        alt.Chart(dpx).mark_line(color="#60A5FA", strokeDash=[4, 4]).encode(
                            x=alt.X("date:T", title=None),
                            y=alt.Y("Close:Q", title="IHSG"),
                            tooltip=[alt.Tooltip("Close:Q", format=",.0f")]),
                    ).resolve_scale(y="independent").properties(height=260),
                    width="stretch",
                )
            except Exception:  # noqa: BLE001 - offline, sentiment only
                st.altair_chart(
                    alt.Chart(dd).mark_line(color="#34D399", point=True).encode(
                        x=alt.X("date:T", title=None),
                        y=alt.Y("score:Q", title="Net sentiment",
                                scale=alt.Scale(domain=[-1, 1])),
                        tooltip=["date", alt.Tooltip("score:Q", format=".2f")]).properties(height=260),
                    width="stretch",
                )

with st.container(border=True):
    st.subheader(t("mon_dist"), icon=":material/summarize:")
    if logdf.empty or "prediksi" not in logdf.columns:
        st.info(t("mon_empty").format(page=t("nav_predict")), icon=":material/info:")
    else:
        hitung = logdf["prediksi"].value_counts()
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(t("mon_total"), len(logdf))
        m2.metric("Positive", int(hitung.get("Positive", 0)))
        m3.metric("Neutral", int(hitung.get("Neutral", 0)))
        m4.metric("Negative", int(hitung.get("Negative", 0)))
        dist = hitung.reset_index(name="Count").rename(columns={"prediksi": "Class"})
        st.altair_chart(sentiment_bar(dist, "Class", "Count"), width="stretch")

with st.container(border=True):
    st.subheader(t("mon_recent"), icon=":material/list_alt:")
    if logdf.empty:
        st.info(t("mon_empty").format(page=t("nav_predict")), icon=":material/info:")
    else:
        st.dataframe(logdf.tail(20).iloc[::-1], width="stretch", hide_index=True)
