"""i18n regression tests: key parity + soft fallback (Cloud stale-module race)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st

from lib_i18n import STR, t


def test_key_parity():
    assert set(STR["en"]) == set(STR["id"])


def test_known_key_default_lang():
    assert t("nav_about") == "About"


def test_missing_key_returns_key():
    st.session_state["lang"] = "en"
    assert t("key_yang_tidak_ada") == "key_yang_tidak_ada"
    st.session_state["lang"] = "id"
    assert t("key_yang_tidak_ada") == "key_yang_tidak_ada"
    del st.session_state["lang"]
