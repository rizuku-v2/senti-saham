# senti-saham

![senti-saham: klasifier sentimen saham Indonesia + monitor pasar live](social-preview.png)

[![demo live](https://img.shields.io/badge/demo-live-brightgreen)](https://senti-saham.streamlit.app/) [![ci](https://github.com/rizuku-v2/senti-saham/actions/workflows/ci.yml/badge.svg)](https://github.com/rizuku-v2/senti-saham/actions) [![python](https://img.shields.io/badge/python-3.14-blue)](https://www.python.org) [![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Read in English: [README.md](README.md)

Klasifier sentimen saham Indonesia (Positif / Netral / Negatif) berbasis TF-IDF plus LogisticRegression, dilatih pada 3.288 tweet ID-SMSA dan 578 headline pasar fresh yang dilabeli manual pada Desember 2026. Pada split uji ID-SMSA skornya akurasi 0,767, F1-macro 0,748, dan ROC-AUC OvR 0,907; pada headline fresh yang belum pernah dilihat, pelatihan gabungan mencapai F1-macro 0,505 dibanding 0,442 untuk baseline khusus tweet. Coba live di https://senti-saham.streamlit.app/

Dibuat oleh [Rizki Fadhilah](https://github.com/rizuku-v2) sebagai proyek mata kuliah machine learning.

## Isi aplikasi

- Tentang: atribusi penulis dan identitas proyek, dengan logo UNINDRA.
- Overview: dasbor KPI dengan perbandingan model, data latih, dan snapshot pasar.
- Prediksi: tempel satu postingan atau headline Indonesia lalu lihat sentimen dan probabilitasnya.
- Batch CSV: unggah CSV berisi teks, dapatkan ringkasan sentimen plus file hasil yang bisa diunduh.
- Berita live: ambil headline pasar ID dan global terbaru via RSS, terjemahkan yang berbahasa Inggris, lalu skor satu per satu.
- Pasar: grafik Indeks Harga Saham Gabungan (IHSG / ^JKSE) dengan close terakhir dan perubahannya, via Yahoo Finance.
- Monitor: log prediksi lokal dengan hitungan, grafik distribusi, baris terbaru, plus tren sentimen-vs-IHSG (riwayat latih dan log kamu).
- Referensi: inspirasi desain, atribusi dataset, dan unduhan langsung setiap dataset, model, metrik, dan laporan.
- Rincian per emiten (BBCA, BBRI, BMRI, BBNI, BRIS, TLKM, ASII, UNVR, GOTO, ADRO) di halaman Batch dan Berita Live.
- REST API (`api.py`, FastAPI): `POST /predict` mengembalikan label, confidence, dan probabilitas; jalan via uvicorn.
- Docker (`Dockerfile`): satu image yang menyajikan API di port 8000.

## Jalankan lokal

```bash
cd senti-saham
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Untuk API: `pip install -r requirements-api.txt` lalu `uvicorn api:app --reload`.

## Latih ulang model

```bash
python latih.py
```

Skrip inilah yang dihitung; notebook `.ipynb` hanya cermin untuk Colab. Ia menulis `model_sentimen.joblib`, CSV metrik, dan plot ke `gambar/`. Bangun ulang laporan dan slide dari hasil dengan `python buat_laporan.py`. Eksperimen skala 35k out-of-domain ada di `latih_scale.py` dengan catatan di `SCALE_NOTES.md`; keputusannya: tidak dirilis.

## Tata letak

- `app.py`, `app_pages/`, `lib_model.py`, `lib_i18n.py`, `lib_charts.py`, `lib_emiten.py`: aplikasi Streamlit dan helper
- `api.py`, `Dockerfile`, `requirements-api.txt`: REST API dan container
- `latih.py`, notebook `.ipynb`: baseline vs pelatihan gabungan
- `latih_scale.py`, `SCALE_NOTES.md`, `data_scale.csv`, `hasil_scale_compare.csv`: riset skala
- `IDSMSA.csv`, `data_fresh.csv`, `LABEL_GUIDE.md`: data dan panduan pelabelan
- `FEEDS.md`: hasil probe feed berita dan riset market API
- `model_sentimen.joblib`: model menang (skenario gabungan)
- `hasil_*.csv`, `gambar/`: metrik dan plot
- `buat_laporan.py`, `buat_peta.py`, `buat_social.py`: generator laporan, peta, dan gambar sosial; PDF, PPTX: laporan dan slide
- `buat_makalah.py`, `Makalah_UNINDRA_RizkiFadhilah.pdf`, `.docx`: makalah gaya UNINDRA (sampul, pengesahan, Bab I–V, pustaka)
- `tests/`: diuji oleh CI

## Data

Tweet dari ID-SMSA (Hartanto et al., Data in Brief 2025, doi:10.1016/j.dib.2025.111571, lisensi MIT). Headline fresh dari RSS publik Detik Finance, CNBC Indonesia, dan Antara, dilabeli manual mengikuti `LABEL_GUIDE.md`. Sitasi keduanya via `CITATION.cff`. Semua dataset dan output latih (`IDSMSA.csv`, `data_fresh.csv`, `data_scale.csv`, `hasil_*.csv`, `model_sentimen.joblib`) ikut dikomit di repo ini.

## Atribusi dataset

- [Tweet ID-SMSA](https://github.com/rhiosutoyo/ID-SMSA-Indonesian-stock-market-dataset-for-sentiment-analysis): 3.288 tweet saham berlabel, data latih utama.
- [Paper ID-SMSA](https://doi.org/10.1016/j.dib.2025.111571): artikel data untuk sitasi dataset.
- [IndoNLU SmSA](https://github.com/indobenchmark/indonlu/tree/master/dataset/smsa_doc-sentiment-prosa): ulasan sentimen umum yang dicoba pada run skala 35k (tidak dirilis).
- [id-review-gen](https://huggingface.co/datasets/jakartaresearch/id-review-gen): ulasan aplikasi dan produk sehari-hari yang disampel untuk run skala (tidak dirilis).
- [RSS Detik Finance](https://finance.detik.com/rss): sumber headline fresh untuk data_fresh.csv.
- [RSS pasar CNBC Indonesia](https://www.cnbcindonesia.com/market/rss): sumber headline fresh untuk data_fresh.csv.
- [RSS ekonomi Antara](https://www.antaranews.com/rss/ekonomi): sumber headline fresh untuk data_fresh.csv.

## Latar belakang

Proyek ini awalnya bertema Telco churn, lalu pindah karena [anesriad/Telco-Customer-Churn-ML](https://github.com/anesriad/Telco-Customer-Churn-ML) (465 star) sudah membahas dataset itu end to end. Kelas kompleksitas ML sama, nol tumpang tindih template: sentimen saham ID-SMSA belum ada proyek end-to-end sama sekali.

## Referensi desain

Tampilan aplikasi ini meminjam dari aplikasi Streamlit berikut, yang dipelajari sebagai referensi:

- [Data science at SWAST handover dashboard](https://data-science-at-swast-handover-poc-handover-yfa2kz.streamlit.app/): dasbor KPI lebar dengan kartu metrik dan grid grafik. Dari sinilah tata letak halaman Overview berasal.
- [Snow table catalog](https://snow-table-catalog.streamlit.app/): jelajah lebar yang imersif dengan tabel di depan. Menginspirasi tampilan tabel Batch dan Monitor.
- [Streamlit cheat sheet](https://cheat-sheet.streamlit.app/) oleh daniellewisdl: pola widget. Narasi status, prefill `?text=`, dan blok kode mengikuti contohnya.
- [Galeri streamlit-extras](https://extras.streamlit.app/): gaya kartu metrik. Paketnya dipakai langsung (`style_metric_cards`).
- [prettymapp](https://prettymapp.streamlit.app/): poster peta gelap. Paket prettymaps tidak bisa dipasang di Python 3.15, jadi peta IDX dibuat manual dari tile OSM dengan semangat yang sama. Tile peta (c) kontributor OpenStreetMap, ODbL (lihat `buat_peta.py`).

## Kredit

Komponen UI: Streamlit plus streamlit-extras. Harga pasar: Yahoo Finance via yfinance. Penerjemah: deep-translator. Desain: lihat referensi di atas. Data: lihat atribusi di atas.

## Disclaimer

Aplikasi ini membaca opini publik, bukan nilai perusahaan. Model menilai sentimen tweet dan headline berbahasa Indonesia. Ia tidak membaca laporan keuangan, tidak menghitung arus kas atau valuasi, dan tidak tahu isi portofoliomu. Sentimen bukan saran investasi. Opini di media sosial bisa dimainkan: buzzer, bot, dan kampanye terkoordinasi bisa membanjiri satu saham dengan euforia atau ketakutan palsu yang terlihat seperti suara publik asli. Akurasinya terbatas. Uji headline fresh mencatat F1-macro 0,459 sampai 0,505, dan uji tweet ID-SMSA 0,748, artinya kira-kira satu dari empat prediksi bisa salah bahkan pada kondisi terbaik. Perlakukan output sebagai satu sinyal kasar di samping risetmu sendiri. Keputusan soal uang tetap tanggung jawabmu. Konsultasikan dengan penasihat berlisensi sebelum membeli atau menjual.

## Lisensi

MIT, lihat `LICENSE`.
