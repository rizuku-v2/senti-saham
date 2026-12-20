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
k3.metric(t("ov_kpi_texts"), "3,034", "+404")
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
            alt=t("ov_compare_alt"),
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
        st.altair_chart(sentiment_bar(dist, "Class", "Count"), width="stretch",
                        alt=t("ov_dist_alt"))
with c3:
    with st.container(border=True):
        st.subheader(t("ov_ihsg"), icon=":material/show_chart:")
        if ihsg_ok:
            st.line_chart(close, y_label="", height=260, alt=t("ov_ihsg_alt"))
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
        alt=t("ov_table_alt"),
    )

with st.container(border=True):
    st.subheader(t("ov_test"), icon=":material/fact_check:")
    try:
        _test = pd.read_csv(BASE_DIR / "hasil_test.csv")
        _m = dict(zip(_test["metrik"], _test["nilai"]))
        _acc, _f1, _auc = float(_m["accuracy"]), float(_m["f1_macro"]), float(_m["roc_auc_ovr"])
        _classes = sorted({c.split("_", 1)[1] for c in _m if c.startswith("precision_")})
        if not _classes:
            raise ValueError("no per-class rows in hasil_test.csv")
        _per = pd.DataFrame([{
            "Class": c,
            "Precision": float(_m[f"precision_{c}"]),
            "Recall": float(_m[f"recall_{c}"]),
            "F1": float(_m[f"f1_{c}"]),
            "Support": int(float(_m[f"support_{c}"])),
        } for c in _classes])
        st.caption(t("ov_test_overall").format(acc=f"{_acc:.3f}", f1=f"{_f1:.3f}",
                                              auc=f"{_auc:.3f}",
                                              model=_m.get("model_terbaik", "?"),
                                              skenario=_m.get("skenario", "?")))
        st.dataframe(
            _per.style.format({"Precision": "{:.3f}", "Recall": "{:.3f}", "F1": "{:.3f}"}),
            width="stretch",
            hide_index=True,
            alt=t("ov_test_alt"),
        )
    except Exception:  # noqa: BLE001 - file hilang/rusak: lewati seksi ini saja
        st.error(t("ov_missing").format(name="hasil_test.csv"))

with st.container(border=True):
    st.subheader(t("ov_fresh_table"), icon=":material/grid_on:")
    try:
        _need = {"skenario", "model", "test_set", "n", "accuracy", "f1_macro", "roc_auc_ovr"}
        if not _need.issubset(cmp_df.columns):
            raise ValueError("unexpected columns in hasil_fresh_compare.csv")
        st.dataframe(
            cmp_df.assign(n=cmp_df["n"].astype(int)).style.format(
                {"accuracy": "{:.3f}", "f1_macro": "{:.3f}", "roc_auc_ovr": "{:.3f}"}),
            width="stretch",
            hide_index=True,
            alt=t("ov_fresh_alt"),
        )
    except Exception:  # noqa: BLE001 - file hilang/rusak: lewati seksi ini saja
        st.error(t("ov_missing").format(name="hasil_fresh_compare.csv"))

with st.container(border=True):
    st.subheader(t("ov_figs"), icon=":material/photo_library:")
    _figs = [
        ("eda.png", "ov_fig_eda", "ov_alt_eda"),
        ("top_token.png", "ov_fig_top", "ov_alt_top"),
        ("perbandingan_model.png", "ov_fig_cmp", "ov_alt_cmp"),
        ("perbandingan_fresh.png", "ov_fig_fresh", "ov_alt_fresh"),
        ("confusion_matrix.png", "ov_fig_cm", "ov_alt_cm"),
        ("kurva_roc_ovr.png", "ov_fig_roc", "ov_alt_roc"),
    ]
    for _i in range(0, len(_figs), 2):
        _cols = st.columns(2)
        for _col, (_fn, _cap, _alt) in zip(_cols, _figs[_i:_i + 2]):
            with _col:
                st.subheader(t(_cap))
                try:
                    st.image(str(BASE_DIR / "gambar" / _fn), alt=t(_alt), width="stretch")
                except Exception:  # noqa: BLE001 - file hilang/rusak: lewati gambar ini saja
                    st.error(t("ov_missing").format(name=_fn))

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
