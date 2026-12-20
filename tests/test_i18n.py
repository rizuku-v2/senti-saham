"""i18n regression tests: key parity + soft fallback (Cloud stale-module race)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from lib_i18n import STR, t


def test_key_parity():
    assert set(STR["en"]) == set(STR["id"])


def test_known_key_default_lang():
    # TEST-CHANGE-DEFAULT: app default is now "id"; pin "en" explicitly.
    st.session_state["lang"] = "en"
    try:
        assert t("nav_about") == "About"
    finally:
        del st.session_state["lang"]


def test_default_lang_is_indonesian():
    """Default tanpa session state: Bahasa Indonesia."""
    if "lang" in st.session_state:
        del st.session_state["lang"]
    assert t("nav_about") == "Tentang"


def test_missing_key_returns_key():
    st.session_state["lang"] = "en"
    assert t("key_yang_tidak_ada") == "key_yang_tidak_ada"
    st.session_state["lang"] = "id"
    assert t("key_yang_tidak_ada") == "key_yang_tidak_ada"
    del st.session_state["lang"]


def test_id_missing_falls_back_to_english():
    bak = STR["id"].pop("pred_btn", None)
    try:
        st.session_state["lang"] = "id"
        assert t("pred_btn") == STR["en"]["pred_btn"]
    finally:
        if bak is not None:
            STR["id"]["pred_btn"] = bak
        del st.session_state["lang"]


def test_unknown_lang_falls_back_to_english():
    st.session_state["lang"] = "xx"
    try:
        assert t("nav_about") == STR["en"]["nav_about"]
    finally:
        del st.session_state["lang"]


def test_all_values_nonempty():
    for lang in ("en", "id"):
        for key, val in STR[lang].items():
            assert isinstance(val, str) and val.strip(), f"kosong: {key} [{lang}]"
