"""Smoke test: app nyala dan satu prediksi jalan."""

from streamlit.testing.v1 import AppTest


def test_prediksi_smoke():
    at = AppTest.from_file("../app.py").run(timeout=60)
    assert not at.exception
    at.switch_page("app_pages/prediksi.py").run(timeout=60)
    assert not at.exception
    at.button(key="contoh_pos").click().run(timeout=60)
    at.button(key="prediksi").click().run(timeout=60)
    assert not at.exception
    assert at.metric, "metric hasil tidak muncul"


def test_indonesian_toggle():
    at = AppTest.from_file("../app.py").run(timeout=60)
    assert not at.exception
    at.switch_page("app_pages/prediksi.py").run(timeout=60)
    assert not at.exception
    at.session_state["lang"] = "id"
    at.run(timeout=60)
    assert not at.exception
    assert at.header[0].value == "Sentimen saham Indonesia"
    at.button(key="prediksi").click().run(timeout=60)
    assert not at.exception
    assert at.warning, "peringatan teks kosong tidak muncul"


def test_overview_loads():
    at = AppTest.from_file("../app.py").run(timeout=120)
    assert not at.exception
    assert len(at.metric) == 4


def test_query_prefill():
    at = AppTest.from_file("../app.py")
    at.query_params["text"] = "Saham BBCA terbang tinggi"
    at.run(timeout=60)
    at.switch_page("app_pages/prediksi.py").run(timeout=60)
    assert not at.exception
    assert "BBCA" in at.text_area(key="teks").value
