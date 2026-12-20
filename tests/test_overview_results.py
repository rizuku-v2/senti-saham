"""Overview training results: 2 new tables + 6 figures, EN/ID, missing-file safe."""

import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

BASE = Path(__file__).resolve().parent.parent

CAP = {
    "en": "Top-10 tokens per class (LogisticRegression)",
    "id": "10 token teratas per kelas (LogisticRegression)",
}
OTHER = {"en": "id", "id": "en"}


def _go(lang="en", timeout=180):
    at = AppTest.from_file("../app.py")
    at.session_state["lang"] = lang
    at.run(timeout=timeout)
    assert not at.exception
    at.switch_page("app_pages/overview.py").run(timeout=timeout)
    assert not at.exception
    return at


@pytest.mark.parametrize("lang", ["en", "id"])
def test_overview_results_full(lang):
    """ID/EN: 4 KPI + 3 tabel + 6 gambar training, tanpa exception."""
    at = _go(lang=lang)
    assert len(at.metric) == 4
    assert len(at.dataframe) == 3
    assert len(at.image) == 6
    subs = [s.value for s in at.subheader]
    assert CAP[lang] in subs
    assert CAP[OTHER[lang]] not in subs
    per_class = at.dataframe[1].value
    assert list(per_class.columns) == ["Class", "Precision", "Recall", "F1", "Support"]
    assert per_class["Class"].tolist() == ["Negative", "Neutral", "Positive"]
    assert per_class["Support"].tolist() == [157, 147, 354]
    fresh = at.dataframe[2].value
    assert len(fresh) == 4
    assert set(fresh["test_set"]) == {"idsmsa-test", "fresh-test"}
    caps = [c.value for c in at.caption]
    assert any("0.767" in c and "0.748" in c and "0.907" in c for c in caps)


def test_overview_missing_test_csv():
    """hasil_test.csv hilang: error ramah ID, KPI + tabel lain + 6 gambar tetap ada."""
    p = BASE / "hasil_test.csv"
    bak = p.read_bytes()
    try:
        p.unlink()
        at = _go(lang="id")
        assert not at.exception
        assert any("Gagal memuat hasil_test.csv" in e.value for e in at.error)
        assert len(at.metric) == 4
        assert len(at.dataframe) == 2
        assert len(at.image) == 6
    finally:
        p.write_bytes(bak)


def test_overview_missing_and_corrupt_png():
    """1 PNG hilang + 1 PNG rusak: 2 error ramah, 4 gambar tersisa, tanpa exception."""
    missing = BASE / "gambar" / "eda.png"
    corrupt = BASE / "gambar" / "top_token.png"
    bak_m = missing.read_bytes()
    bak_c = corrupt.read_bytes()
    try:
        missing.unlink()
        corrupt.write_bytes(b"not a real png")
        at = _go(lang="en")
        assert not at.exception
        assert any("Could not load eda.png" in e.value for e in at.error)
        assert any("Could not load top_token.png" in e.value for e in at.error)
        assert len(at.image) == 4
        assert len(at.metric) == 4
        assert len(at.dataframe) == 3
    finally:
        missing.write_bytes(bak_m)
        corrupt.write_bytes(bak_c)
