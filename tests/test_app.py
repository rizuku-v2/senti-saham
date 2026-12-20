"""Audit app: 8 halaman x EN/ID, arus utama, edge case, dan regresi bug."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lib_model  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
LOG = BASE / "data_log.csv"
KOREKSI = BASE / "data_koreksi.csv"

HEADERS = {
    "app_pages/about.py": ("About this project", "Tentang proyek ini"),
    "app_pages/overview.py": ("Market sentiment dashboard", "Dasbor sentimen pasar"),
    "app_pages/prediksi.py": ("Indonesian stock sentiment", "Sentimen saham Indonesia"),
    "app_pages/batch.py": ("Batch CSV analysis", "Analisis batch CSV"),
    "app_pages/berita.py": ("Live news", "Berita live"),
    "app_pages/market.py": ("Market", "Pasar"),
    "app_pages/monitor.py": ("Monitor", "Monitor"),
    "app_pages/referensi.py": ("References", "Referensi"),
}


@pytest.fixture(scope="session", autouse=True)
def _restore_logs():
    """Tes prediksi menambah baris log; kembalikan kedua file seperti semula."""
    log_bak = LOG.read_bytes() if LOG.exists() else None
    kor_bak = KOREKSI.read_bytes() if KOREKSI.exists() else None
    yield
    if log_bak is None:
        LOG.unlink(missing_ok=True)
    else:
        LOG.write_bytes(log_bak)
    if kor_bak is None:
        KOREKSI.unlink(missing_ok=True)
    else:
        KOREKSI.write_bytes(kor_bak)


@pytest.fixture()
def _log_swap():
    """Beri tes monitor kebebasan tulis data_log.csv; pulihkan setelahnya."""
    bak = LOG.read_bytes() if LOG.exists() else None
    yield LOG
    if bak is None:
        LOG.unlink(missing_ok=True)
    else:
        LOG.write_bytes(bak)


def _go(page, lang="en", timeout=120):
    # TEST-CHANGE-DEFAULT: app default is now "id"; pin "en" explicitly.
    at = AppTest.from_file("../app.py")
    at.session_state["lang"] = lang
    at.run(timeout=timeout)
    assert not at.exception
    if page != "app_pages/about.py":
        at.switch_page(page).run(timeout=timeout)
        assert not at.exception
    return at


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
    # Default ID -> EN -> ID: toggle stabil dua arah.
    at = AppTest.from_file("../app.py").run(timeout=60)
    assert not at.exception
    assert at.session_state.get("lang", "id") == "id"
    at.switch_page("app_pages/prediksi.py").run(timeout=60)
    assert not at.exception
    assert at.header[0].value == "Sentimen saham Indonesia"
    at.session_state["lang"] = "en"
    at.run(timeout=60)
    assert not at.exception
    assert at.header[0].value == "Indonesian stock sentiment"
    at.session_state["lang"] = "id"
    at.run(timeout=60)
    assert not at.exception
    assert at.header[0].value == "Sentimen saham Indonesia"
    at.button(key="prediksi").click().run(timeout=60)
    assert not at.exception
    assert at.warning, "peringatan teks kosong tidak muncul"


@pytest.mark.parametrize("lang", ["en", "id"])
def test_overview_loads(lang):
    at = _go("app_pages/overview.py", lang=lang, timeout=180)
    assert len(at.metric) == 4


@pytest.mark.parametrize(("lang", "header"), [("en", "References"), ("id", "Referensi")])
def test_references_page(lang, header):
    at = _go("app_pages/referensi.py", lang=lang)
    assert at.header[0].value == header
    assert len(at.download_button) == 14
    base = Path(__file__).resolve().parent.parent
    for b in at.download_button:
        fname = b.label.split(" (")[0]
        shown_kb = int(b.label.rsplit("(", 1)[1].replace(" KB)", ""))
        assert shown_kb == round((base / fname).stat().st_size / 1024)


def test_query_prefill():
    at = AppTest.from_file("../app.py")
    at.query_params["text"] = "Saham BBCA terbang tinggi"
    at.run(timeout=60)
    at.switch_page("app_pages/prediksi.py").run(timeout=60)
    assert not at.exception
    assert "BBCA" in at.text_area(key="teks").value


@pytest.mark.parametrize("lang", ["en", "id"])
def test_all_pages_headers(lang):
    """Navigasi 8 halaman: tiap header sesuai bahasa, tanpa exception."""
    # TEST-CHANGE-DEFAULT: app default is now "id"; pin "en" explicitly.
    at = AppTest.from_file("../app.py")
    at.session_state["lang"] = lang
    at.run(timeout=120)
    assert not at.exception
    for i, (page, (en, ido)) in enumerate(HEADERS.items()):
        if i:
            at.switch_page(page).run(timeout=120)
            assert not at.exception, page
        want = ido if lang == "id" else en
        assert at.header[0].value == want, page


def test_predict_correction_roundtrip():
    """Sampel lalu prediksi lalu koreksi: baris masuk CSV lalu dihapus lagi."""
    before = KOREKSI.read_bytes() if KOREKSI.exists() else None
    try:
        at = _go("app_pages/prediksi.py")
        at.button(key="contoh_pos").click().run(timeout=120)
        at.button(key="prediksi").click().run(timeout=120)
        assert not at.exception
        assert at.session_state["pred_result"]["label"] == "Positive"
        at.button(key="fix_neg").click().run(timeout=120)
        assert not at.exception
        assert at.success, "konfirmasi koreksi tidak muncul"
        rows = KOREKSI.read_text(encoding="utf-8").splitlines()
        expect = 2 if before is None else len(before.splitlines()) + 1
        assert len(rows) == expect
        assert ",Positive,Negative," in rows[-1]
    finally:
        if before is None:
            KOREKSI.unlink(missing_ok=True)
        else:
            KOREKSI.write_bytes(before)
    if before is None:
        assert not KOREKSI.exists(), "baris uji koreksi tidak terhapus"


@pytest.mark.parametrize("teks", ["", "   \n\t  "])
def test_predict_empty_warns(teks):
    at = _go("app_pages/prediksi.py")
    at.text_area(key="teks").set_value(teks).run(timeout=120)
    at.button(key="prediksi").click().run(timeout=120)
    assert not at.exception
    assert at.warning, "peringatan teks kosong tidak muncul"
    assert "pred_result" not in at.session_state


def test_predict_long_text_truncated():
    at = _go("app_pages/prediksi.py")
    at.text_area(key="teks").set_value("saham naik " * 500).run(timeout=120)
    at.button(key="prediksi").click().run(timeout=120)
    assert not at.exception
    assert any("2000" in x.value for x in at.toast), "toast potong teks tidak muncul"
    assert at.metric, "metric hasil tidak muncul"


def test_predict_html_emoji_no_crash():
    at = _go("app_pages/prediksi.py")
    at.text_area(key="teks").set_value(
        "<script>alert('x')</script> <b>BBCA cuan!!</b> \U0001f680\U0001f4c8"
    ).run(timeout=120)
    at.button(key="prediksi").click().run(timeout=120)
    assert not at.exception
    assert at.session_state["pred_result"]["label"] in ("Positive", "Neutral", "Negative")


def test_predict_translate_success_mock():
    with patch.object(lib_model, "translate_to_id",
                       return_value="Saham BBCA terbang tinggi, cuan besar!"):
        at = _go("app_pages/prediksi.py")
        at.text_area(key="teks").set_value("BBCA stock soars today, huge gains!").run(timeout=120)
        at.checkbox(key="en_translate").set_value(True).run(timeout=120)
        at.button(key="prediksi").click().run(timeout=120)
        assert not at.exception
        res = at.session_state["pred_result"]
        assert res["translated"] == "Saham BBCA terbang tinggi, cuan besar!"
        assert res["label"] == "Positive"


def test_predict_translate_failure_continues():
    with patch.object(lib_model, "translate_to_id", side_effect=Exception("rate limit")):
        at = _go("app_pages/prediksi.py")
        at.text_area(key="teks").set_value("BBCA stock soars today, huge gains!").run(timeout=120)
        at.checkbox(key="en_translate").set_value(True).run(timeout=120)
        at.button(key="prediksi").click().run(timeout=120)
        assert not at.exception
        assert at.error, "pesan gagal terjemah tidak muncul"
        assert "pred_result" in at.session_state, "prediksi berhenti saat terjemah gagal"


def test_query_prefill_truncates():
    at = AppTest.from_file("../app.py")
    at.query_params["text"] = "Saham " + "x" * 3000
    at.run(timeout=120)
    at.switch_page("app_pages/prediksi.py").run(timeout=120)
    assert not at.exception
    assert len(at.text_area(key="teks").value) == 2000


def test_batch_sample_run():
    at = _go("app_pages/batch.py")
    assert at.info, "petunjuk awal batch tidak muncul"
    at.button(key="batch_contoh").click().run(timeout=120)
    assert not at.exception
    at.button(key="batch_run").click().run(timeout=300)
    assert not at.exception
    vals = [int(m.value) for m in at.metric]
    assert sum(vals) == 200
    assert at.download_button, "tombol unduh tidak muncul"


def test_batch_upload_run():
    at = _go("app_pages/batch.py")
    at.file_uploader(key="batch_file").set_value([(
        "uji.csv",
        "teks\nSaham BBCA naik tinggi, cuan besar\nPasar lesu hari ini, rugi semua\n".encode(),
        "text/csv",
    )]).run(timeout=120)
    assert not at.exception
    at.button(key="batch_run").click().run(timeout=300)
    assert not at.exception
    assert sum(int(m.value) for m in at.metric) == 2


@pytest.mark.parametrize(("isi", "pesan"), [
    ("teks\n", "The CSV is empty (0 rows)."),
    ("a,b\n1,2\n3,4\n", "No text column found in this CSV."),
])
def test_batch_bad_csv_warns(isi, pesan):
    at = _go("app_pages/batch.py")
    at.file_uploader(key="batch_file").set_value(
        [("uji.csv", isi.encode(), "text/csv")]).run(timeout=120)
    assert not at.exception
    assert any(pesan in w.value for w in at.warning)


def test_batch_garbage_csv_errors():
    at = _go("app_pages/batch.py")
    at.file_uploader(key="batch_file").set_value(
        [("x.csv", b"\x89PNG\r\n\x1a\n\x00\x00garbage\xff\xfe", "text/csv")]).run(timeout=120)
    assert not at.exception
    assert at.error, "pesan gagal baca CSV tidak muncul"


def test_batch_upload_clears_old_results():
    """Regresi: unggah file baru harus buang hasil analisis file lama."""
    at = _go("app_pages/batch.py")
    at.button(key="batch_contoh").click().run(timeout=120)
    at.button(key="batch_run").click().run(timeout=300)
    assert at.session_state.get("batch_hasil") is not None
    at.file_uploader(key="batch_file").set_value(
        [("baru.csv", "teks\nSaham naik\n".encode(), "text/csv")]).run(timeout=120)
    assert not at.exception
    assert at.session_state.get("batch_hasil") is None, "hasil basi masih tampil"
    assert not at.metric


def test_batch_sample_clears_old_results():
    """Regresi: tombol contoh harus buang hasil dan tampilkan data contoh."""
    at = _go("app_pages/batch.py")
    at.file_uploader(key="batch_file").set_value(
        [("a.csv", "teks\nSaham naik\n".encode(), "text/csv")]).run(timeout=120)
    at.button(key="batch_run").click().run(timeout=300)
    at.button(key="batch_contoh").click().run(timeout=120)
    assert not at.exception
    assert at.session_state.get("batch_hasil") is None, "hasil basi masih tampil"
    assert any("sample - 200" in c.value for c in at.caption)


def test_batch_slider_keeps_results():
    """Geser slider setelah run tidak boleh menghapus hasil."""
    at = _go("app_pages/batch.py")
    at.button(key="batch_contoh").click().run(timeout=120)
    at.button(key="batch_run").click().run(timeout=300)
    n = len(at.session_state["batch_hasil"])
    at.slider(key="batch_maks").set_value(100).run(timeout=120)
    assert not at.exception
    assert len(at.session_state["batch_hasil"]) == n


def _feed(entries):
    return SimpleNamespace(entries=entries)


def test_news_id_load_and_analyze_mock():
    """fetch_feed valid: 2 headline pasar lalu analisis jalan tanpa jaringan."""
    import feedparser

    entries = [
        {"title": "Saham BBCA naik tinggi", "link": "http://x/1"},
        {"title": "IHSG menguat didorong investor asing", "link": "http://x/2"},
    ]
    with patch.object(feedparser, "parse", return_value=_feed(entries)):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert len(at.session_state["berita_rows"]) == 2
        at.button(key="berita_run").click().run(timeout=300)
        assert not at.exception
        assert sum(int(m.value) for m in at.metric) == 2
        assert at.download_button, "tombol unduh tidak muncul"


def test_news_empty_feed_shows_error_mock():
    """fetch_feed kosong: error ramah ID, tanpa exception."""
    import feedparser

    with patch.object(feedparser, "parse", return_value=_feed([])):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert any("feed Indonesia" in e.value or "Indonesian feed" in e.value
                   for e in at.error)


def test_news_global_down_paths_mock():
    """Feed global mati: global saja error, gabungan warning plus ID saja."""
    import feedparser

    def fake_parse(url, agent=None):
        if "cnbcindonesia" in url:
            return _feed([{"title": "Saham BBCA naik tinggi", "link": "http://x/1"}])
        return _feed([])

    with patch.object(feedparser, "parse", side_effect=fake_parse):
        at = _go("app_pages/berita.py")
        at.segmented_control(key="news_source").set_value("global").run(timeout=120)
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert any("Global feed" in e.value for e in at.error)

        at = _go("app_pages/berita.py")
        at.segmented_control(key="news_source").set_value("both").run(timeout=120)
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert any("Global feed" in w.value for w in at.warning)
        assert any("1 headlines ready" in c.value for c in at.caption)


def test_news_filter_toggle_mock():
    import feedparser

    entries = [
        {"title": "Saham BBCA naik tinggi", "link": "http://x/1"},
        {"title": "Cuaca cerah di Jakarta", "link": "http://x/2"},
    ]
    with patch.object(feedparser, "parse", return_value=_feed(entries)):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        assert any("1 headlines ready" in c.value for c in at.caption)
        at.toggle(key="berita_filter").set_value(False).run(timeout=120)
        assert not at.exception
        assert any("2 headlines ready" in c.value for c in at.caption)


def test_news_source_switch_clears_results_mock():
    """Regresi: ganti sumber harus buang hasil analisis sumber lama."""
    import feedparser

    entries = [{"title": "Saham BBCA naik tinggi", "link": "http://x/1"}]
    with patch.object(feedparser, "parse", return_value=_feed(entries)):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        at.button(key="berita_run").click().run(timeout=300)
        assert at.session_state.get("berita_hasil") is not None
        at.segmented_control(key="news_source").set_value("global").run(timeout=120)
        assert not at.exception
        assert at.session_state.get("berita_hasil") is None, "hasil basi masih tampil"


def _fake_prices():
    import pandas as pd

    idx = pd.date_range("2026-12-01", periods=15, freq="D")
    df = pd.DataFrame({"Close": [5000.0 + i for i in range(15)]}, index=idx)
    df.columns = pd.MultiIndex.from_product([df.columns, ["^JKSE"]])
    return df


def test_market_offline_shows_error_mock():
    with patch.object(lib_model, "load_jkse", side_effect=Exception("offline")):
        at = _go("app_pages/market.py")
        assert not at.exception
        assert at.error, "pesan pasar tidak terjangkau tidak muncul"


@pytest.mark.parametrize("lang", ["en", "id"])
def test_market_renders_mock(lang):
    """Bentuk kolom MultiIndex yfinance asli harus bisa tampil."""
    with patch.object(lib_model, "load_jkse", return_value=_fake_prices()):
        at = _go("app_pages/market.py", lang=lang)
        assert not at.exception
        assert len(at.metric) == 2
        assert any("15" in c.value and "2026" in c.value for c in at.caption)


def test_overview_offline_degrades_mock():
    with patch.object(lib_model, "load_jkse", side_effect=Exception("offline")):
        at = _go("app_pages/overview.py", timeout=180)
        assert not at.exception
        assert len(at.metric) == 4
        assert any(m.value == "--" for m in at.metric)


@pytest.mark.parametrize("lang", ["en", "id"])
def test_monitor_with_log_mock(lang, _log_swap):
    """Log 3 hari: metrik tampil, tren tidak minta hari tambahan."""
    _log_swap.write_text("tanggal,halaman,prediksi,confidence\n"
                         "2026-12-10T10:00:00,predict,Positive,0.8\n"
                         "2026-12-11T10:00:00,predict,Negative,0.7\n"
                         "2026-12-12T10:00:00,predict,Positive,0.9\n", encoding="utf-8")
    with patch.object(lib_model, "load_jkse", return_value=_fake_prices()):
        at = _go("app_pages/monitor.py", lang=lang, timeout=180)
        assert not at.exception
        vals = {m.label: m.value for m in at.metric}
        assert vals.get("Total") == "3"
        assert at.dataframe, "tabel prediksi terakhir tidak muncul"


@pytest.mark.parametrize("lang", ["en", "id"])
def test_monitor_without_log(lang, _log_swap):
    _log_swap.unlink(missing_ok=True)
    at = _go("app_pages/monitor.py", lang=lang, timeout=180)
    assert not at.exception
    assert len(at.info) == 3
    assert not at.metric


def test_monitor_corrupt_log_shows_error(_log_swap):
    """Regresi: log rusak harus tampilkan error ramah, bukan crash."""
    _log_swap.write_text('tanggal,halaman,prediksi,confidence\n"QUOTE TAK TUTUP,predict,Positive\n',
                         encoding="utf-8")
    at = _go("app_pages/monitor.py", timeout=180)
    assert not at.exception
    assert any("prediction log" in e.value for e in at.error)


def test_monitor_bad_dates_survive(_log_swap):
    """Regresi: tanggal rusak tetap tampil distribusi tanpa crash."""
    _log_swap.write_text("tanggal,halaman,prediksi,confidence\n"
                         "not-a-date,predict,Positive,0.5\n"
                         "2026-12-19T00:18:33,predict,Positive,0.6\n", encoding="utf-8")
    at = _go("app_pages/monitor.py", timeout=180)
    assert not at.exception
    assert {m.label: m.value for m in at.metric}.get("Total") == "2"


def test_monitor_missing_tanggal_col(_log_swap):
    _log_swap.write_text("prediksi\nPositive\n", encoding="utf-8")
    at = _go("app_pages/monitor.py", timeout=180)
    assert not at.exception
    assert at.info

def test_news_mixed_ok_dead_dedup_mock():
    """2 OK plus 1 mati plus duplikat antar feed: dedup, jalan, sebut yang mati."""
    import feedparser

    feeds = {
        "cnbcindonesia": [
            {"title": "Saham BBCA naik tinggi", "link": "http://x/a"},
            {"title": "IHSG menguat didorong investor asing", "link": "http://x/b"},
        ],
        "liputan6": [
            {"title": "IHSG menguat didorong investor asing", "link": "http://x/b"},
            {"title": "Saham emiten perbankan naik hari ini", "link": "http://x/c"},
        ],
        "republika": [{"title": "IHSG BEI menguat tipis", "link": "http://x/d"}],
        "okezone": [{"title": "Rupiah menguat, saham bank naik", "link": "http://x/e"}],
    }

    def fake_parse(url, agent=None):
        if "tempo" in url:
            raise Exception("connection reset")
        for host, entries in feeds.items():
            if host in url:
                return _feed(entries)
        raise AssertionError(f"feed tak dikenal: {url}")

    with patch.object(feedparser, "parse", side_effect=fake_parse):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        rows = at.session_state["berita_rows"]
        assert len(rows) == 5, f"harap A,B,C,D,E, dapat {len(rows)}"
        assert len({r["link"] for r in rows}) == 5, "duplikat antar feed lolos"
        assert any("Tempo Bisnis" in w.value for w in at.warning), "feed mati tak disebut"
        assert any("5 headlines ready" in c.value for c in at.caption)


def test_news_both_requests_eight_feeds_mock():
    """Sumber gabungan meminta 8 feed berbeda lalu dedup per judul plus tautan."""
    import feedparser

    seen_urls = []

    def fake_parse(url, agent=None):
        seen_urls.append(url)
        host = url.split("/")[2].replace(".", "_")
        if "cnbcindonesia" in url or "tempo" in url or "liputan6" in url \
                or "republika" in url or "okezone" in url:
            return _feed([{"title": f"Saham emiten {host} naik hari ini",
                            "link": f"http://x/{host}"}])
        return _feed([{"title": f"Stocks rally as Wall Street banks gain {host}",
                        "link": f"http://x/{host}"}])

    with patch.object(feedparser, "parse", side_effect=fake_parse):
        at = _go("app_pages/berita.py")
        at.segmented_control(key="news_source").set_value("both").run(timeout=120)
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert len(set(seen_urls)) == 8, f"harap 8 feed, dapat {len(set(seen_urls))}"
        assert len(at.session_state["berita_rows"]) == 8
        assert any("8 headlines ready" in c.value for c in at.caption)


def test_news_double_refresh_stable_mock():
    """Regresi: refresh ulang tidak menggandakan baris dan sumber tetap benar."""
    import feedparser

    entries = [
        {"title": "Saham BBCA naik tinggi", "link": "http://x/1"},
        {"title": "IHSG menguat didorong investor asing", "link": "http://x/2"},
    ]
    with patch.object(feedparser, "parse", return_value=_feed(entries)):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        first = [dict(r) for r in at.session_state["berita_rows"]]
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        second = at.session_state["berita_rows"]
        assert [dict(r) for r in second] == first, "hasil refresh kedua berubah"
        assert {r["source"] for r in second} == {"CNBC Indonesia Market"}
        assert {r["lang"] for r in second} == {"id"}


def test_news_id_flow_indonesian_mock():
    """Alur berita bahasa Indonesia: muat lalu analisis sampai unduh."""
    import feedparser

    entries = [
        {"title": "Saham BBCA naik tinggi", "link": "http://x/1"},
        {"title": "IHSG menguat didorong investor asing", "link": "http://x/2"},
    ]
    with patch.object(feedparser, "parse", return_value=_feed(entries)):
        at = _go("app_pages/berita.py", lang="id")
        assert at.header[0].value == "Berita live"
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert any("headline siap" in c.value for c in at.caption)
        at.button(key="berita_run").click().run(timeout=300)
        assert not at.exception
        assert sum(int(m.value) for m in at.metric) == 2
        assert at.download_button, "tombol unduh tidak muncul"


def test_batch_emiten_breakdown_shows():
    """Batch berisi ticker: ringkasan per emiten tampil dengan BBCA dan TLKM."""
    from lib_emiten import breakdown

    at = _go("app_pages/batch.py")
    at.file_uploader(key="batch_file").set_value([(
        "emiten.csv",
        'teks\n"Saham BBCA naik tinggi, BCA cuan besar"\n"Telkom TLKM turun, rugi"\n"Cuaca cerah hari ini"\n'.encode(),
        "text/csv",
    )]).run(timeout=120)
    at.button(key="batch_run").click().run(timeout=300)
    assert not at.exception
    assert sum(int(m.value) for m in at.metric) == 3
    bd = breakdown(at.session_state["batch_hasil"], "text", "prediction")
    assert set(bd["emiten"]) == {"BBCA", "TLKM"}
    assert any(s.value == "Per emiten" for s in at.subheader), "bagian emiten hilang"


def test_monitor_single_day_needs_more_days(_log_swap):
    """Log 1 hari: info butuh 2+ hari tampil, metrik distribusi tetap ada."""
    _log_swap.write_text("tanggal,halaman,prediksi,confidence\n"
                         "2026-12-19T10:00:00,predict,Positive,0.8\n"
                         "2026-12-19T11:00:00,predict,Negative,0.7\n", encoding="utf-8")
    at = _go("app_pages/monitor.py", timeout=180)
    assert not at.exception
    assert any("2+" in i.value for i in at.info), "info butuh 2+ hari hilang"
    assert {m.label: m.value for m in at.metric}.get("Total") == "2"


def test_monitor_multi_day_no_need_days(_log_swap):
    """Log 3 hari: tren tampil tanpa info butuh hari tambahan."""
    _log_swap.write_text("tanggal,halaman,prediksi,confidence\n"
                         "2026-12-10T10:00:00,predict,Positive,0.8\n"
                         "2026-12-11T10:00:00,predict,Negative,0.7\n"
                         "2026-12-12T10:00:00,predict,Positive,0.9\n", encoding="utf-8")
    with patch.object(lib_model, "load_jkse", side_effect=Exception("offline")):
        at = _go("app_pages/monitor.py", timeout=180)
        assert not at.exception
        assert not any("2+" in i.value for i in at.info), "info 2+ hari tak perlu muncul"
        assert {m.label: m.value for m in at.metric}.get("Total") == "3"


def test_help_texts_nonempty_both_langs():
    """Semua help tooltip terisi di EN dan ID."""
    from lib_i18n import STR

    keys = ["nav_predict_help", "nav_batch_help", "nav_news_help", "nav_market_help",
            "nav_monitor_help", "nav_overview_help", "nav_about_help", "nav_ref_help",
            "pred_en_help", "batch_file_help",
            "batch_max_help", "news_source_help", "news_filter_help", "mkt_period_help"]
    for key in keys:
        for lang in ("en", "id"):
            assert STR[lang].get(key), f"help kosong: {key} [{lang}]"


def test_emiten_no_substring_false_positive():
    """Regresi: kata turunan tak boleh menandai emiten, nama asli tetap kena."""
    from lib_emiten import tag_emiten

    assert tag_emiten("kemandirian finansial penting bagi investor") == []
    assert tag_emiten("Bank Mandiri dan BRI kompak menguat") == ["BBRI", "BMRI"]

def test_default_page_is_about():
    """Landing default adalah About tanpa switch halaman."""
    # TEST-CHANGE-DEFAULT: default ID; pin "en" untuk header EN.
    at = AppTest.from_file("../app.py")
    at.session_state["lang"] = "en"
    at.run(timeout=120)
    assert not at.exception
    assert at.header[0].value == "About this project"


@pytest.mark.parametrize(("lang", "header", "enter"), [
    ("en", "About this project", "Enter the dashboard"),
    ("id", "Tentang proyek ini", "Masuk ke dasbor"),
])
def test_about_renders_and_logo(lang, header, enter):
    """About render EN+ID: header, 2 gambar, 3 metrik, file logo ada."""
    assert (BASE / "gambar" / "logo_unindra.png").exists()
    assert (BASE / "social-preview.png").exists()
    at = _go("app_pages/about.py", lang=lang)
    assert at.header[0].value == header
    assert len(at.image) == 2
    assert len(at.metric) == 3
    assert {m.label for m in at.metric} == {"F1-macro", "Fresh-test gain", "Training texts"}
    assert [p.value for p in at.page_link] == [enter]


def test_predict_id_flow():
    """Alur prediksi ID: sampel lalu prediksi jalan sampai metrik."""
    at = _go("app_pages/prediksi.py", lang="id")
    assert at.header[0].value == "Sentimen saham Indonesia"
    at.button(key="contoh_pos").click().run(timeout=120)
    at.button(key="prediksi").click().run(timeout=120)
    assert not at.exception
    assert at.session_state["pred_result"]["label"] == "Positive"
    assert at.metric


def test_predict_5000_char_truncated():
    """Teks 5000 char dipotong ke 2000 dengan toast, prediksi tetap jalan."""
    at = _go("app_pages/prediksi.py")
    at.text_area(key="teks").set_value("a" * 5000).run(timeout=120)
    at.button(key="prediksi").click().run(timeout=120)
    assert not at.exception
    assert any("2000" in x.value for x in at.toast)
    assert at.metric


@pytest.mark.parametrize("lang", ["en", "id"])
def test_overview_training_delta_correct(lang):
    """Regresi: delta teks latih +404 (2630 plus 404 sama dengan 3034)."""
    at = _go("app_pages/overview.py", lang=lang, timeout=180)
    vals = {m.label: (m.value, m.delta) for m in at.metric}
    label = "Teks latih" if lang == "id" else "Training texts"
    assert vals[label] == ("3,034", "+404")


@pytest.mark.parametrize(("isi", "pesan"), [
    ("teks\n", "CSV kosong (0 baris)."),
    ("a,b\n1,2\n3,4\n", "Tidak ada kolom teks di CSV ini."),
])
def test_batch_bad_csv_warns_id(isi, pesan):
    at = _go("app_pages/batch.py", lang="id")
    at.file_uploader(key="batch_file").set_value(
        [("uji.csv", isi.encode(), "text/csv")]).run(timeout=120)
    assert not at.exception
    assert any(pesan in w.value for w in at.warning)


def test_t_fail_soft_apptest():
    """Kunci hilang tampil mentah tanpa crash di halaman Prediksi."""
    from lib_i18n import STR

    en_bak = STR["en"].pop("pred_btn", None)
    id_bak = STR["id"].pop("pred_btn", None)
    try:
        at = _go("app_pages/prediksi.py")
        labels = [b.label for b in at.button]
        assert "pred_btn" in labels
    finally:
        if en_bak is not None:
            STR["en"]["pred_btn"] = en_bak
        if id_bak is not None:
            STR["id"]["pred_btn"] = id_bak
