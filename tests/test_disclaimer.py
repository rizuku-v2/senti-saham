"""Disclaimer: expander di Predict + caption pendek di sidebar, EN dan ID."""

import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

CASES = [
    ("en", "Disclaimer: read this first", "not investment advice"),
    ("id", "Disclaimer: baca ini dulu", "bukan saran investasi"),
]


def _run(lang, page=None, timeout=120):
    # TEST-CHANGE-DEFAULT: app default is now "id"; pin "en" explicitly.
    at = AppTest.from_file("../app.py")
    at.session_state["lang"] = lang
    at.run(timeout=timeout)
    assert not at.exception
    if page:
        at.switch_page(page).run(timeout=timeout)
        assert not at.exception
    return at


@pytest.mark.parametrize(("lang", "title", "phrase"), CASES)
def test_prediksi_disclaimer_expander(lang, title, phrase):
    at = _run(lang, "app_pages/prediksi.py")
    labels = [e.label for e in at.expander]
    assert title in labels, labels
    exp = next(e for e in at.expander if e.label == title)
    assert exp.key == "disclaimer_exp"
    texts = [m.value for m in exp.markdown]
    assert any(phrase in v for v in texts), texts


@pytest.mark.parametrize(("lang", "title", "phrase"), CASES)
def test_sidebar_short_disclaimer(lang, title, phrase):
    at = _run(lang)
    caps = [c.value for c in at.sidebar.caption]
    assert any("star" in c.lower() for c in caps), caps
    assert any(phrase in c for c in caps), caps
