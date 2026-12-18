"""REST API for Indonesian stock sentiment classification.

Serves the joblib bundle (TF-IDF plus LogisticRegression) over HTTP.
Run locally with: uvicorn api:app --reload
"""

from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model_sentimen.joblib"
MAX_CHAR = 2000
API_VERSION = "1.0.0"

_model_name = "sentiment-id"
_pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the model bundle once at startup."""
    global _pipeline, _model_name
    bundle = joblib.load(MODEL_PATH)
    _pipeline = bundle["pipeline"]
    _model_name = bundle.get("model_name", _model_name)
    yield
    _pipeline = None


app = FastAPI(title="Senti Saham API", version=API_VERSION, lifespan=lifespan)


def get_pipeline():
    """Return the loaded pipeline, loading on demand outside lifespan."""
    global _pipeline, _model_name
    if _pipeline is None:
        bundle = joblib.load(MODEL_PATH)
        _pipeline = bundle["pipeline"]
        _model_name = bundle.get("model_name", _model_name)
    return _pipeline


class PredictRequest(BaseModel):
    """Prediction request payload."""

    text: str = Field(max_length=MAX_CHAR)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        """Reject empty or whitespace-only text with a 422 error."""
        if not value.strip():
            raise ValueError("text must not be empty")
        return value


@app.get("/")
def health():
    """Return service status, model name and API version."""
    return {"status": "ok", "model": _model_name, "version": API_VERSION}


@app.post("/predict")
def predict(payload: PredictRequest):
    """Classify text and return the label, confidence and class probabilities."""
    pipeline = get_pipeline()
    text = payload.text.strip()
    proba = pipeline.predict_proba([text])[0]
    classes = list(pipeline.classes_)
    idx = int(proba.argmax())
    return {
        "label": classes[idx],
        "confidence": float(proba[idx]),
        "probabilities": {name: float(p) for name, p in zip(classes, proba)},
    }
