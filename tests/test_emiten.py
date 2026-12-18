"""Unit tests for the ticker tagger (no Streamlit needed)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lib_emiten import breakdown, tag_emiten


def test_tag_codes_and_names():
    assert tag_emiten("Saham BBCA terbang, BCA cuan besar") == ["BBCA"]
    assert tag_emiten("Bank Mandiri dan BRI kompak menguat") == ["BBRI", "BMRI"]
    assert tag_emiten("Telkom (TLKM) bagi dividen") == ["TLKM"]


def test_tag_empty_and_clean():
    assert tag_emiten("") == []
    assert tag_emiten("IHSG ditutup menguat sore ini") == []
    assert tag_emiten(None) == []


def test_breakdown_counts():
    import pandas as pd

    df = pd.DataFrame([
        {"text": "BBCA naik", "prediction": "Positive"},
        {"text": "BBCA turun", "prediction": "Negative"},
        {"text": "cuaca cerah", "prediction": "Neutral"},
    ])
    bd = breakdown(df)
    assert bd["count"].sum() == 2
    assert breakdown(df.iloc[[2]]) is None
