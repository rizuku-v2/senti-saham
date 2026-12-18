"""API tests: health check, positive prediction, empty-text validation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient

from api import app

client = TestClient(app)

POSITIVE_TEXT = "Saham BBCA terbang tinggi hari ini, portofolio cuan besar! Kinerja bank ini luar biasa."


def test_health():
    res = client.get("/")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["model"]
    assert body["version"]


def test_predict_positive():
    res = client.post("/predict", json={"text": POSITIVE_TEXT})
    assert res.status_code == 200
    body = res.json()
    assert body["label"] == "Positive"
    assert 0.0 <= body["confidence"] <= 1.0
    probs = body["probabilities"]
    assert set(probs) == {"Positive", "Neutral", "Negative"}
    assert abs(sum(probs.values()) - 1.0) < 1e-6


def test_predict_empty_returns_422():
    assert client.post("/predict", json={"text": ""}).status_code == 422
    assert client.post("/predict", json={"text": "   "}).status_code == 422


def test_predict_too_long_returns_422():
    assert client.post("/predict", json={"text": "x" * 2001}).status_code == 422
