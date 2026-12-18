# senti-saham

[![python](https://img.shields.io/badge/python-3.12-blue)](https://www.python.org)
[![streamlit](https://img.shields.io/badge/streamlit-1.68-red)](https://streamlit.io)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

<!-- TODO: tempel URL Streamlit Cloud di sini setelah deploy, mis. https://senti-saham.streamlit.app -->

Aplikasi klasifikasi sentimen saham berbahasa Indonesia (Positive / Neutral / Negative).
Modelnya LogisticRegression + TF-IDF, dilatih gabungan 2.630 tweet IDSMSA dan
404 headline fresh yang dikumpulkan dan dilabeli sendiri Desember 2026.

Angka uji IDSMSA: akurasi 0,767, F1-macro 0,748, ROC-AUC OvR 0,907.
Di data fresh yang belum pernah dilihat saat latih, model gabungan dapat F1-macro
0,505 lawan 0,442 kalau cuma latih di tweet. Selisih itu isi utama laporan.

Aplikasinya tiga halaman: prediksi satu teks, analisis batch dari CSV, dan
berita live yang narik headline pasar modal CNBC Indonesia lewat RSS.

## Cara jalan lokal

```bash
cd senti-saham
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`.

## Latih ulang model

```bash
python latih.py
```

Skrip ini yang dipakai, bukan notebook. Notebook `.ipynb` cerminannya buat
dikerjakan di Colab. Outputnya `model_sentimen.joblib` plus CSV metrik dan
gambar di folder `gambar/`.

Laporan dan slide dibuat ulang dari hasil latih dengan `python buat_laporan.py`.

## Isi repo

- `app.py`, `app_pages/`, `lib_model.py`: aplikasi Streamlit
- `latih.py`, notebook `.ipynb`: training baseline vs gabungan
- `IDSMSA.csv`, `data_fresh.csv`, `LABEL_GUIDE.md`: data dan panduan pelabelan
- `model_sentimen.joblib`: model pemenang (skenario gabungan)
- `hasil_*.csv`, `gambar/`: metrik dan visualisasi
- `buat_laporan.py`, PDF, PPTX: laporan dan slide
- `tests/`: smoke test yang dijalankan CI

## Data

Tweet dari ID-SMSA (Hartanto dkk., Data in Brief 2025,
doi:10.1016/j.dib.2025.111571, lisensi MIT). Headline fresh dari RSS publik
Detik Finance, CNBC Indonesia, dan Antara, dilabeli manual mengikuti
`LABEL_GUIDE.md`. Detail sitasi ada di `CITATION.cff`.

## Lisensi

MIT, lihat `LICENSE`.
