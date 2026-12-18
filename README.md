# Analisis Sentimen Saham Indonesia

Aplikasi Streamlit untuk memprediksi sentimen tweet saham berbahasa Indonesia
(Positive / Neutral / Negative) memakai model LogisticRegression (TF-IDF)
yang dilatih dari `IDSMSA.csv` (3.288 tweet).

Metrik uji: akurasi 0,781 • F1-macro 0,760 • ROC-AUC OvR 0,911.

## Struktur

- `app.py` — aplikasi Streamlit
- `model_sentimen.joblib` — bundle model (`pipeline`, `model_name`, `target_names`, `threshold`, `classes_info`)
- `requirements.txt` — dependensi
- `.streamlit/config.toml` — tema

## Cara jalan lokal

```bash
cd senti-saham
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501` di browser.

## Deploy ke Streamlit Community Cloud

1. Push folder ini ke repo GitHub (pastikan `app.py`, `requirements.txt`,
   `model_sentimen.joblib`, dan `.streamlit/config.toml` ikut).
2. Buka [share.streamlit.io](https://share.streamlit.io) → New app.
3. Pilih repo, branch, dan file `app.py`, lalu Deploy.
