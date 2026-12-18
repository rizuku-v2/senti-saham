"""Shared helpers: load the sentiment model artifact, translate, log usage.

Used by all pages. Network helpers never crash the app: they raise or
return False and each caller shows a friendly message.
"""

import csv
from datetime import datetime
from pathlib import Path

import joblib
import streamlit as st

from lib_i18n import t

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model_sentimen.joblib"
DATA_PATH = BASE_DIR / "IDSMSA.csv"
LOG_PATH = BASE_DIR / "data_log.csv"
CORRECTION_PATH = BASE_DIR / "data_koreksi.csv"
MAX_CHAR = 2000
TICKER = "^JKSE"


@st.cache_data(ttl=3600, show_spinner=False)
def load_jkse(period="6mo", start=None, end=None):
    """Download JKSE daily prices (cached 1 hour). Raises on failure."""
    import yfinance as yf

    if start:
        return yf.download(TICKER, start=start, end=end, progress=False, auto_adjust=True)
    return yf.download(TICKER, period=period, progress=False, auto_adjust=True)

BADGE = {
    "Positive": ("Positive", "green", ":material/trending_up:"),
    "Negative": ("Negative", "red", ":material/trending_down:"),
    "Neutral": ("Neutral", "gray", ":material/trending_flat:"),
}


@st.cache_resource
def muat_model():
    return joblib.load(MODEL_PATH)


def bundle_atau_stop():
    """Load the model bundle; show an error and stop when it fails."""
    try:
        return muat_model()
    except FileNotFoundError:
        st.error(t("err_no_model"))
        st.stop()
    except Exception as exc:  # noqa: BLE001 - show as is to the user
        st.error(t("err_load_model").format(exc=exc))
        st.stop()


@st.cache_data(ttl=86400, show_spinner=False)
def translate_to_id(text):
    """Translate text to Indonesian with GoogleTranslator (cached 24h).

    Raises on network or service failure; the caller shows a friendly message.
    """
    from deep_translator import GoogleTranslator

    return GoogleTranslator(source="auto", target="id").translate(text)


def log_prediction(page, prediction, confidence):
    """Append one prediction to data_log.csv. Never raises."""
    try:
        new = not LOG_PATH.exists()
        with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new:
                writer.writerow(["tanggal", "halaman", "prediksi", "confidence"])
            writer.writerow([
                datetime.now().isoformat(timespec="seconds"),
                page,
                prediction,
                round(float(confidence), 4),
            ])
    except OSError:
        pass


def save_correction(teks, prediksi, koreksi):
    """Append one user correction to data_koreksi.csv. Returns True on success."""
    try:
        new = not CORRECTION_PATH.exists()
        with open(CORRECTION_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new:
                writer.writerow(["teks", "prediksi", "koreksi", "tanggal"])
            writer.writerow([
                (teks or "")[:500],
                prediksi,
                koreksi,
                datetime.now().isoformat(timespec="seconds"),
            ])
        return True
    except OSError:
        return False
