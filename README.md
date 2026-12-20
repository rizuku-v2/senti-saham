# senti-saham

![senti-saham: Indonesian stock sentiment classifier + live market monitor](social-preview.png)

[![demo live](https://img.shields.io/badge/demo-live-brightgreen)](https://senti-saham.streamlit.app/) [![ci](https://github.com/rizuku-v2/senti-saham/actions/workflows/ci.yml/badge.svg)](https://github.com/rizuku-v2/senti-saham/actions) [![python](https://img.shields.io/badge/python-3.14-blue)](https://www.python.org) [![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Baca dalam Bahasa Indonesia: [README.id.md](README.id.md)

Indonesian stock sentiment classifier (Positive / Neutral / Negative) built on TF-IDF plus LogisticRegression, trained on 3,288 ID-SMSA tweets and 578 fresh market headlines labeled by hand in December 2026. On the ID-SMSA test split it scores accuracy 0.767, F1-macro 0.748 and ROC-AUC OvR 0.907; on unseen fresh headlines the combined training reaches F1-macro 0.505 against 0.442 for the tweet-only baseline. Try it live at https://senti-saham.streamlit.app/

Built by [Rizki Fadhilah](https://github.com/rizuku-v2) as a machine learning course project.

## What is inside

- About: author attribution and project identity, with the UNINDRA logo.
- Overview: KPI dashboard with model comparison, training data and a market snapshot.
- Predict: paste one Indonesian post or headline and get its sentiment with probabilities.
- Batch CSV: upload a CSV of texts, get a sentiment summary plus a downloadable result file.
- Live News: fetch fresh ID and global market headlines over RSS, translate the English ones, then score each.
- Market: Jakarta Composite Index (IHSG / ^JKSE) chart with last close and period change, via Yahoo Finance.
- Monitor: local prediction log with counts, a distribution chart and recent rows, plus sentiment-vs-IHSG trend overlays (training history and your own log).
- References: design inspirations, dataset attribution, and direct downloads of every dataset, the model, the metrics, and the report.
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

This is the script that counts; the `.ipynb` notebook mirrors it for Colab. It writes `model_sentimen.joblib`, metric CSVs and plots into `gambar/`. Rebuild the report and slides from the results with `python buat_laporan.py`. The 35k out-of-domain scale experiment lives in `latih_scale.py` with notes in `SCALE_NOTES.md`; its verdict was not to ship.

## Layout

- `app.py`, `app_pages/`, `lib_model.py`, `lib_i18n.py`, `lib_charts.py`, `lib_emiten.py`: Streamlit app and shared helpers
- `api.py`, `Dockerfile`, `requirements-api.txt`: REST API and container
- `latih.py`, notebook `.ipynb`: baseline vs combined training
- `latih_scale.py`, `SCALE_NOTES.md`, `data_scale.csv`, `hasil_scale_compare.csv`: scale research
- `IDSMSA.csv`, `data_fresh.csv`, `LABEL_GUIDE.md`: data and labeling guide
- `FEEDS.md`: news feed probe results and market API research
- `model_sentimen.joblib`: winning model (combined scenario)
- `hasil_*.csv`, `gambar/`: metrics and plots
- `buat_laporan.py`, `buat_peta.py`, `buat_social.py`: report, map and social image generators; PDF, PPTX: report and slides
- `buat_makalah.py`, `Makalah_UNINDRA_RizkiFadhilah.pdf`, `.docx`: UNINDRA-style paper (cover, approval, Bab I-V, references)
- `tests/`: tests run by CI

## Data

Tweets from ID-SMSA (Hartanto et al., Data in Brief 2025, doi:10.1016/j.dib.2025.111571, MIT license). Fresh headlines from the public RSS feeds of Detik Finance, CNBC Indonesia and Antara, labeled by hand following `LABEL_GUIDE.md`. Cite both via `CITATION.cff`. All datasets and retraining outputs (`IDSMSA.csv`, `data_fresh.csv`, `data_scale.csv`, `hasil_*.csv`, `model_sentimen.joblib`) are committed in this repo.

## Dataset attribution

- [ID-SMSA tweets](https://github.com/rhiosutoyo/ID-SMSA-Indonesian-stock-market-dataset-for-sentiment-analysis): 3,288 labeled stock tweets, the main training data.
- [ID-SMSA paper](https://doi.org/10.1016/j.dib.2025.111571): data article to cite for the dataset.
- [IndoNLU SmSA](https://github.com/indobenchmark/indonlu/tree/master/dataset/smsa_doc-sentiment-prosa): general sentiment reviews tried in the 35k scale run (not shipped).
- [id-review-gen](https://huggingface.co/datasets/jakartaresearch/id-review-gen): colloquial app and product reviews sampled for the scale run (not shipped).
- [Detik Finance RSS](https://finance.detik.com/rss): fresh headline source for data_fresh.csv.
- [CNBC Indonesia market RSS](https://www.cnbcindonesia.com/market/rss): fresh headline source for data_fresh.csv.
- [Antara ekonomi RSS](https://www.antaranews.com/rss/ekonomi): fresh headline source for data_fresh.csv.

## Background

This project was first scoped as Telco churn, then moved away because [anesriad/Telco-Customer-Churn-ML](https://github.com/anesriad/Telco-Customer-Churn-ML) (465 stars) already covers that dataset end to end. Same ML complexity class, zero template overlap: ID-SMSA stock sentiment had no end-to-end project at all.

## Design references

The look of this app borrows from these Streamlit apps, studied as references:

- [Data science at SWAST handover dashboard](https://data-science-at-swast-handover-poc-handover-yfa2kz.streamlit.app/): wide KPI dashboard with metric cards and a chart grid. This is where the Overview page layout comes from.
- [Snow table catalog](https://snow-table-catalog.streamlit.app/): immersive wide browsing with tables up front. Informed the Batch and Monitor table presentation.
- [Streamlit cheat sheet](https://cheat-sheet.streamlit.app/) by daniellewisdl: widget patterns. The status narratives, `?text=` prefill, and code blocks follow its examples.
- [streamlit-extras gallery](https://extras.streamlit.app/): metric card styling. The package itself is used (`style_metric_cards`).
- [prettymapp](https://prettymapp.streamlit.app/): dark map poster style. The prettymaps package would not install on Python 3.15, so the IDX map is hand-built OSM tiles in the same spirit. Map tiles (c) OpenStreetMap contributors, ODbL (see `buat_peta.py`).

## Credits

UI components: Streamlit plus streamlit-extras. Market prices: Yahoo Finance via yfinance. Translation: deep-translator. Design: see references above. Data: see attribution above.

## Disclaimer

This app reads public opinion, not company value. The model scores sentiment in Indonesian tweets and headlines. It does not read financial statements, does not track cash flow or valuation, and does not know your portfolio. Sentiment is not investment advice. Social media can be gamed: buzzers, bots, and coordinated campaigns can flood a ticker with hype or fear that looks like real crowd mood. Accuracy is limited. Fresh headline tests score F1-macro 0.459 to 0.505, and the ID-SMSA tweet test scores 0.748, so roughly one in four calls is wrong even in the best case. Use the output as one rough signal next to your own research. Money decisions stay your responsibility. Talk to a licensed advisor before you buy or sell.

## License

MIT, see `LICENSE`.
