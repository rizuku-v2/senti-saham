# senti-saham

[![demo live](https://img.shields.io/badge/demo-live-brightgreen)](https://senti-saham.streamlit.app/) [![python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org) [![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Indonesian stock sentiment classifier (Positive / Neutral / Negative) built on TF-IDF plus LogisticRegression, trained on 3,288 ID-SMSA tweets and 578 fresh market headlines labeled by hand in December 2026. On the ID-SMSA test split it scores accuracy 0.767, F1-macro 0.748 and ROC-AUC OvR 0.907; on unseen fresh headlines the combined training reaches F1-macro 0.505 against 0.442 for the tweet-only baseline. Try it live at https://senti-saham.streamlit.app/

## What is inside

- Overview: KPI dashboard with model comparison, training data and a market snapshot.
- Predict: paste one Indonesian post or headline and get its sentiment with probabilities.
- Batch CSV: upload a CSV of texts, get a sentiment summary plus a downloadable result file.
- Live News: fetch fresh ID and global market headlines over RSS, translate the English ones, then score each.
- Market: Jakarta Composite Index (IHSG / ^JKSE) chart with last close and period change, via Yahoo Finance.
- Monitor: local prediction log with counts, a distribution chart and recent rows, plus sentiment-vs-IHSG trend overlays (training history and your own log).
- Per-emiten breakdown (BBCA, BBRI, BMRI, BBNI, BRIS, TLKM, ASII, UNVR, GOTO, ADRO) on the Batch and Live News pages.
- REST API (`api.py`, FastAPI): `POST /predict` returns label, confidence and probabilities; runs under uvicorn.
- Docker (`Dockerfile`): one image that serves the API on port 8000.

## Run locally

```bash
cd senti-saham
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`. For the API instead: `pip install -r requirements-api.txt` then `uvicorn api:app --reload`.

## Retrain the model

```bash
python latih.py
```

This is the script that counts; the `.ipynb` notebook mirrors it for Colab. It writes `model_sentimen.joblib`, metric CSVs and plots into `gambar/`. Rebuild the report and slides from the results with `python buat_laporan.py`.

## Layout

- `app.py`, `app_pages/`, `lib_model.py`: Streamlit app and shared model helpers
- `api.py`, `Dockerfile`, `requirements-api.txt`: REST API and container
- `latih.py`, notebook `.ipynb`: baseline vs combined training
- `IDSMSA.csv`, `data_fresh.csv`, `LABEL_GUIDE.md`: data and labeling guide
- `model_sentimen.joblib`: winning model (combined scenario)
- `hasil_*.csv`, `gambar/`: metrics and plots
- `buat_laporan.py`, PDF, PPTX: report and slides
- `tests/`: smoke tests run by CI

## Data

Tweets from ID-SMSA (Hartanto et al., Data in Brief 2025, doi:10.1016/j.dib.2025.111571, MIT license). Fresh headlines from the public RSS feeds of Detik Finance, CNBC Indonesia and Antara, labeled by hand following `LABEL_GUIDE.md`. Cite both via `CITATION.cff`.

## Credits

UI components: Streamlit plus streamlit-extras. Widget patterns checked against
the Streamlit cheat sheet by daniellewisdl. Map tiles (c) OpenStreetMap
contributors, ODbL (see `buat_peta.py`).

## License

MIT, see `LICENSE`.
