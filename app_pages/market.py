"""Market page: Jakarta Composite Index chart via Yahoo Finance."""

from pathlib import Path

import pandas as pd
import streamlit as st

from lib_i18n import t

TICKER = "^JKSE"


@st.cache_data(ttl=3600, show_spinner=False)
def load_jkse(period):
    """Download JKSE daily prices (cached 1 hour). Raises on failure."""
    import yfinance as yf

    return yf.download(TICKER, period=period, progress=False, auto_adjust=True)


st.header(t("mkt_header"), icon=":material/candlestick_chart:")
st.caption(t("mkt_caption"))

period = st.segmented_control(
    t("mkt_period"),
    ["1mo", "6mo", "1y"],
    default="6mo",
    key="market_period",
    help=t("mkt_period_help"),
)

with st.spinner(t("mkt_loading")):
    try:
        df = load_jkse(period)
    except ImportError:
        st.error(t("mkt_noyf"), icon=":material/warning:")
        st.stop()
    except Exception:  # noqa: BLE001 - network failure, friendly message
        st.error(t("mkt_unreach"), icon=":material/warning:")
        st.stop()

if df is None or df.empty:
    st.warning(t("mkt_empty"), icon=":material/warning:")
    st.stop()
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)
close = df["Close"].dropna()
if close.empty:
    st.warning(t("mkt_noclose"), icon=":material/warning:")
    st.stop()

last = float(close.iloc[-1])
first = float(close.iloc[0])
pct = (last - first) / first * 100 if first else 0.0

c1, c2 = st.columns(2)
c1.metric(t("mkt_close"), f"{last:,.2f}")
c2.metric(t("mkt_change").format(p=period), f"{pct:+.2f}%")

st.line_chart(
    close,
    y_label=t("mkt_ylabel"),
    alt=t("mkt_alt").format(p=period, last=last, pct=pct),
)
st.caption(t("mkt_days").format(n=len(close), a=close.index[0].date(), b=close.index[-1].date()))

with st.container(border=True):
    st.subheader(t("mkt_map"), icon=":material/location_on:")
    st.image(
        str(Path(__file__).resolve().parent.parent / "gambar" / "peta_idx.png"),
        caption=t("mkt_map_cap"),
    )
