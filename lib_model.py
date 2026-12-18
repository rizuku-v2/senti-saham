"""Helper bersama: load artefak model sentimen (dipakai semua halaman)."""

from pathlib import Path

import joblib
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model_sentimen.joblib"
DATA_PATH = BASE_DIR / "IDSMSA.csv"
MAX_CHAR = 2000

BADGE = {
    "Positive": ("Positive", "green", ":material/trending_up:"),
    "Negative": ("Negative", "red", ":material/trending_down:"),
    "Neutral": ("Neutral", "gray", ":material/trending_flat:"),
}


@st.cache_resource
def muat_model():
    return joblib.load(MODEL_PATH)


def bundle_atau_stop():
    """Muat bundle model; tampilkan error dan stop bila gagal."""
    try:
        return muat_model()
    except FileNotFoundError:
        st.error("Model tidak ditemukan: model_sentimen.joblib. Letakkan file model di folder aplikasi.")
        st.stop()
    except Exception as exc:  # noqa: BLE001 - tampilkan apa adanya ke user
        st.error(f"Gagal memuat model: {exc}")
        st.stop()
