"""Market page: Jakarta Composite Index chart via Yahoo Finance."""

import pandas as pd
import streamlit as st

TICKER = "^JKSE"


@st.cache_data(ttl=3600, show_spinner=False)
def load_jkse(period):
    """Download JKSE daily prices (cached 1 hour). Raises on failure."""
    import yfinance as yf

    return yf.download(TICKER, period=period, progress=False, auto_adjust=True)


st.header("Market", icon=":material/candlestick_chart:")
st.caption("Jakarta Composite Index (^JKSE) via Yahoo Finance, cached for 1 hour.")

period = st.segmented_control(
    "Period",
    ["1mo", "6mo", "1y"],
    default="6mo",
    key="market_period",
    help="Price history length for the chart and the change metric.",
)

with st.spinner("Loading market data..."):
    try:
        df = load_jkse(period)
    except ImportError:
        st.error("Market data needs the yfinance package, which is not installed.",
                 icon=":material/warning:")
        st.stop()
    except Exception:  # noqa: BLE001 - network failure, friendly message
        st.error("Market data is unreachable right now. Check your connection and try again.",
                 icon=":material/warning:")
        st.stop()

if df is None or df.empty:
    st.warning("No market data returned. Try again later.", icon=":material/warning:")
    st.stop()
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)
close = df["Close"].dropna()
if close.empty:
    st.warning("No closing prices in the returned data. Try again later.",
               icon=":material/warning:")
    st.stop()

last = float(close.iloc[-1])
first = float(close.iloc[0])
pct = (last - first) / first * 100 if first else 0.0

c1, c2 = st.columns(2)
c1.metric("Last close", f"{last:,.2f}")
c2.metric(f"Change ({period})", f"{pct:+.2f}%")

st.line_chart(
    close,
    y_label="Index",
    alt=f"JKSE daily close over {period}, last {last:,.0f} ({pct:+.1f} percent)",
)
st.caption(f"{len(close)} trading days from {close.index[0].date()} to {close.index[-1].date()}.")
