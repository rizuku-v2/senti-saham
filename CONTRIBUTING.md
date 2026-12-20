# Contributing to senti-saham

Thanks for stopping by. This is a course project, so the bar is simple: keep the app working, keep both languages working, and keep the metrics honest.

## Setup

```bash
cd senti-saham
pip install -r requirements.txt -r requirements-api.txt pytest==9.2.0
streamlit run app.py
```

Python 3.13 is the CI version (`Dockerfile` uses `python:3.13-slim`); anything newer than 3.15 is not supported by the local toolchain.

## Tests

```bash
pytest tests/ -q
```

The suite drives the real app with `AppTest` (entrypoint `app.py`, never a child page directly). It also covers `api.py` via FastAPI's `TestClient`. Keep every page rendering in both languages with no exception.

## i18n rules

- The app default language is Indonesian (`id`). English (`en`) is the fallback for missing keys, never the default.
- Every UI string lives in `lib_i18n.py` with an identical key set in `STR["en"]` and `STR["id"]` (enforced by `test_key_parity`). Add new strings in both languages in the same change.
- Widget keys stay the same across languages.
- Tests that assert English output must pin it explicitly (`at.session_state["lang"] = "en"`, marked `TEST-CHANGE-DEFAULT`); never rely on the default being English.

## What not to touch

- Raw data and notebook sources of truth: `IDSMSA.csv`, `data_*.csv`, `_scale_tmp/`, `*.parquet`, `.ipynb`.
- Binary report artifacts: `*.pdf`, `*.pptx`, `*.docx`.
- Retraining (`python latih.py`) rewrites `model_sentimen.joblib`, `hasil_*.csv`, and `gambar/`; if you retrain, the metric numbers in `README.md` and `README.id.md` must be updated to match.

## Pull requests

- One topic per PR, with `pytest tests/ -q` green.
- Update both `README.md` (English) and `README.id.md` (Indonesian mirror) when behavior, metrics, or links change.
