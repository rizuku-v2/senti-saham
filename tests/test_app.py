"""Smoke test: app nyala dan satu prediksi jalan."""

from streamlit.testing.v1 import AppTest


def test_prediksi_smoke():
    at = AppTest.from_file("../app.py").run(timeout=60)
    assert not at.exception
    at.button(key="contoh_pos").click().run(timeout=60)
    at.button(key="prediksi").click().run(timeout=60)
    assert not at.exception
    assert at.metric, "metric hasil tidak muncul"
