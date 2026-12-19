"""Multi-feed news: partial failure, dedup, all-down, and full run. All mocked."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lib_model  # noqa: E402


def _go(page, lang="en", timeout=120):
    at = AppTest.from_file("../app.py")
    at.session_state["lang"] = lang
    at.run(timeout=timeout)
    at.switch_page(page).run(timeout=timeout)
    return at


def _feed(entries):
    return SimpleNamespace(entries=entries)


def _id_entries(tag):
    return [
        {"title": f"Saham {tag} naik didorong investor asing", "link": f"http://x/{tag}-1"},
        {"title": f"IHSG {tag} menguat ke level tertinggi", "link": f"http://x/{tag}-2"},
    ]


def test_partial_failure_keeps_running_mock():
    """2 feed OK plus 1 mati: halaman tetap jalan dan menyebut feed yang mati."""
    import feedparser

    def fake_parse(url, agent=None):
        if "tempo" in url:
            raise Exception("connection reset")
        if "cnbcindonesia" in url:
            return _feed(_id_entries("cnbc"))
        host = url.split("/")[2]
        return _feed([{"title": f"Saham emiten {host} naik hari ini",
                       "link": f"http://x/{host}"}])

    with patch.object(feedparser, "parse", side_effect=fake_parse):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        rows = at.session_state["berita_rows"]
        assert len(rows) == 5, f"harap 2 plus 3, dapat {len(rows)}"
        assert {r["source"] for r in rows} >= {"CNBC Indonesia Market"}
        assert any("Tempo Bisnis" in w.value for w in at.warning), "pesan per-feed hilang"
        assert any("5 headlines ready" in c.value for c in at.caption)


def test_identical_feeds_deduplicated_mock():
    """Semua feed mengembalikan headline sama: tersimpan 1 baris saja."""
    import feedparser

    entries = [{"title": "Saham BBCA naik tinggi", "link": "http://x/1"}]
    with patch.object(feedparser, "parse", return_value=_feed(entries)):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert len(at.session_state["berita_rows"]) == 1


def test_all_feeds_down_shows_error_mock():
    """Semua feed mati: error ramah Indonesia, tanpa exception."""
    import feedparser

    with patch.object(feedparser, "parse", side_effect=Exception("dns down")):
        at = _go("app_pages/berita.py")
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert any("feed Indonesia" in e.value or "Indonesian feed" in e.value
                   for e in at.error)


def test_both_sources_load_and_run_no_crash_mock():
    """Gabungan ID plus EN: muat lalu analisis sampai unduh tanpa crash."""
    import feedparser

    def fake_parse(url, agent=None):
        if "cnbcindonesia" in url or "tempo" in url:
            return _feed(_id_entries("id"))
        if "cnbc.com" in url or "marketwatch" in url or "yahoo" in url:
            return _feed([
                {"title": "Wall Street stocks rally on Fed rate cut", "link": "http://x/e1"},
                {"title": "Nasdaq hits record as chip shares surge", "link": "http://x/e2"},
            ])
        return _feed([])

    with patch.object(feedparser, "parse", side_effect=fake_parse), \
            patch.object(lib_model, "translate_to_id", side_effect=lambda s: f"ID: {s}"):
        at = _go("app_pages/berita.py")
        at.segmented_control(key="news_source").set_value("both").run(timeout=120)
        at.button(key="berita_refresh").click().run(timeout=300)
        assert not at.exception
        assert any("4 headlines ready" in c.value for c in at.caption)
        at.button(key="berita_run").click().run(timeout=300)
        assert not at.exception
        assert len(at.session_state["berita_hasil"]) == 4
        assert sum(int(m.value) for m in at.metric) == 4
        assert at.download_button, "tombol unduh tidak muncul"
