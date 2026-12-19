"""Overview dashboard: KPIs, model comparison, training data, market snapshot."""

import altair as alt
import pandas as pd
import streamlit as st

from lib_charts import sentiment_bar
from lib_i18n import t
from lib_model import BASE_DIR, load_jkse

st.header(t("ov_header"), icon=":material/dashboard:")
st.caption(t("ov_caption"))

cmp_df = pd.read_csv(BASE_DIR / "hasil_fresh_compare.csv")
base_fresh = float(cmp_df.query("skenario == 'baseline' and test_set == 'fresh-test'")["f1_macro"].iloc[0])
comb_fresh = float(cmp_df.query("skenario == 'gabungan' and test_set == 'fresh-test'")["f1_macro"].iloc[0])
base_ids = float(cmp_df.query("skenario == 'baseline' and test_set == 'idsmsa-test'")["f1_macro"].iloc[0])
comb_ids = float(cmp_df.query("skenario == 'gabungan' and test_set == 'idsmsa-test'")["f1_macro"].iloc[0])

try:
    jkse = load_jkse("6mo")
    close = jkse["Close"].dropna()
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    ihsg_last, ihsg_first = float(close.iloc[-1]), float(close.iloc[0])
    ihsg_pct = (ihsg_last - ihsg_first) / ihsg_first * 100 if ihsg_first else 0.0
    ihsg_ok = len(close) > 1
except Exception:  # noqa: BLE001 - offline, degrade gracefully
    ihsg_ok = False

k1, k2, k3, k4 = st.columns(4)
k1.metric(t("ov_kpi_fresh"), f"{comb_fresh:.3f}", f"{comb_fresh - base_fresh:+.3f}")
k2.metric(t("ov_kpi_f1"), f"{comb_ids:.3f}", f"{comb_ids - base_ids:+.3f}")
k3.metric(t("ov_kpi_texts"), "3,034", "+578")
if ihsg_ok:
    k4.metric(t("ov_kpi_ihsg"), f"{ihsg_last:,.0f}", f"{ihsg_pct:+.1f}%")
else:
    k4.metric(t("ov_kpi_ihsg"), "--", None)

c1, c2, c3 = st.columns(3)
with c1:
    with st.container(border=True):
        st.subheader(t("ov_compare"), icon=":material/compare_arrows:")
        st.altair_chart(
            alt.Chart(cmp_df)
            .mark_bar(cornerRadius=6)
            .encode(
                x=alt.X("test_set:N", title=None),
                y=alt.Y("f1_macro:Q", title="F1-macro", scale=alt.Scale(domain=[0, 1])),
                color=alt.Color("skenario:N", title=None),
                xOffset="skenario:N",
                tooltip=["skenario", "test_set", alt.Tooltip("f1_macro:Q", format=".3f")],
            )
            .properties(height=260),
            width="stretch",
        )
with c2:
    with st.container(border=True):
        st.subheader(t("ov_dist"), icon=":material/pie_chart:")
        smsa = pd.read_csv(BASE_DIR / "IDSMSA.csv")["Sentiment"].value_counts()
        fresh = pd.read_csv(BASE_DIR / "data_fresh.csv")["label"].value_counts()
        dist = (
            (smsa.add(fresh, fill_value=0))
            .reindex(["Positive", "Neutral", "Negative"])
            .reset_index()
        )
        dist.columns = ["Class", "Count"]
        st.altair_chart(sentiment_bar(dist, "Class", "Count"), width="stretch")
with c3:
    with st.container(border=True):
        st.subheader(t("ov_ihsg"), icon=":material/show_chart:")
        if ihsg_ok:
            st.line_chart(close, y_label="", height=260)
        else:
            st.caption(t("ov_ihsg_fail"))

with st.container(border=True):
    st.subheader(t("ov_table"), icon=":material/table_view:")
    base = pd.read_csv(BASE_DIR / "hasil_cv_baseline.csv")
    st.dataframe(
        base.style.format({"cv_f1_macro_mean": "{:.3f}", "cv_f1_macro_std": "{:.3f}",
                           "fit_time_mean": "{:.1f}s"}),
        width="stretch",
        hide_index=True,
    )

with st.container(border=True):
    st.subheader(t("ov_links"), icon=":material/rocket_launch:")
    l1, l2, l3, l4, l5, l6 = st.columns(6)
    l1.page_link("app_pages/prediksi.py", label=t("nav_predict"), icon=":material/edit_note:")
    l2.page_link("app_pages/batch.py", label=t("nav_batch"), icon=":material/table_chart:")
    l3.page_link("app_pages/berita.py", label=t("nav_news"), icon=":material/newspaper:")
    l4.page_link("app_pages/market.py", label=t("nav_market"), icon=":material/candlestick_chart:")
    l5.page_link("app_pages/monitor.py", label=t("nav_monitor"), icon=":material/monitoring:")
    l6.page_link("app_pages/referensi.py", label=t("nav_ref"), icon=":material/menu_book:")

with st.expander(t("ov_credits"), icon=":material/favorite:"):
    st.markdown(t("ov_credits_body"))
