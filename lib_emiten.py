"""Tag Indonesian stock tickers mentioned in a text (case-insensitive)."""

import re

EMITEN = {
    "BBCA": ("bbca", "bca", "bank central asia"),
    "BBRI": ("bbri", "bri", "bank rakyat indonesia", "bank bri"),
    "BMRI": ("bmri", "bank mandiri", "mandiri"),
    "BBNI": ("bbni", "bni", "bank negara indonesia"),
    "BRIS": ("bris", "bsi", "bank syariah indonesia"),
    "TLKM": ("tlkm", "telkom", "telkomsel"),
    "ASII": ("asii", "astra"),
    "UNVR": ("unvr", "unilever"),
    "GOTO": ("goto", "gojek", "tokopedia", "goto gojek"),
    "ADRO": ("adro", "adaro"),
}

_PATTERNS = {}
for _kode, _kws in EMITEN.items():
    _parts = []
    for _kw in _kws:
        _parts.append(r"\b" + re.escape(_kw) + r"\b" if len(_kw) <= 4 else re.escape(_kw))
    _PATTERNS[_kode] = re.compile("|".join(_parts))


def tag_emiten(text):
    """Return sorted list of ticker codes mentioned in text (empty if none)."""
    if not text:
        return []
    low = str(text).lower()
    return sorted(code for code, rx in _PATTERNS.items() if rx.search(low))


def emiten_section(df, text_col, pred_col):
    """Render per-emiten breakdown (stacked bars + table) inside the caller page."""
    import streamlit as st

    from lib_charts import COLORS
    from lib_i18n import t

    import altair as alt

    import pandas as pd

    with st.container(border=True):
        st.subheader(t("em_header"), icon=":material/business:")
        bd = breakdown(df, text_col, pred_col)
        if bd is None:
            st.caption(t("em_none"))
            return
        st.altair_chart(
            alt.Chart(bd).mark_bar(cornerRadius=4).encode(
                x=alt.X("emiten:N", title=None, sort="-y"),
                y=alt.Y("count:Q", title=None),
                color=alt.Color("sentiment:N",
                                scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                                title=None),
                tooltip=["emiten", "sentiment", "count"],
            ).properties(height=240),
            width="stretch",
        )
        st.dataframe(bd.sort_values(["emiten", "sentiment"]).reset_index(drop=True),
                     width="stretch", hide_index=True)


def breakdown(df, text_col="text", pred_col="prediction"):
    """Count rows per (emiten, sentiment). Returns DataFrame or None when no hits."""
    rows = []
    for _, r in df.iterrows():
        for kode in tag_emiten(r[text_col]):
            rows.append({"emiten": kode, "sentiment": r[pred_col]})
    if not rows:
        return None
    import pandas as pd

    return pd.DataFrame(rows).value_counts(["emiten", "sentiment"]).reset_index(name="count")
