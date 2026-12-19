# Catatan Riset Skala (data_scale.csv)

Bahasa: Indonesia. Aturan klaim: setiap angka ber bukti (baris file, metrik run).

## 1. Ringkasan eksekutif

 status: SELESAI, TIDAK SHIP. Model scale (latih 35.095 teks) kalah dari
 gabungan di kedua test beku: fresh-test F1 0,459 lawan 0,505 (selisih
 -0,046, syarat +0,02 tidak terpenuhi), IDSMSA-test F1 0,684 lawan 0,748
 (turun 0,063, melanggar batas turun 0,02). Data ulasan umum 32 ribu
 baris mengencerkan sinyal domain saham, bukan memperkuatnya. Produksi
 tetap model gabungan. Detail di bagian 8 sampai 11.

## 2. Kandidat dataset yang ditemukan

Prioritas pencarian: domain saham/keuangan, lalu umum. Sumber: HuggingFace
datasets dan Kaggle, kata kunci indonesian sentiment, SmSA, SA tweet.

| Nama | Ukuran | Domain | Label asli | Lisensi | URL | Status |
|---|---|---|---|---|---|---|
| SmSA IndoNLU (Purwarianti dan Crisdayanti 2019) | 12.760 (latih 11.000, valid 1.260, uji 500) | Ulasan tempat dan layanan umum | positive, neutral, negative | Apache-2.0 (repo IndoNLU) | https://github.com/indobenchmark/indonlu/tree/master/dataset/smsa_doc-sentiment-prosa | DIPAKAI penuh |
| id-review-gen (jakartaresearch) | 105.324 (latih 84.259, uji 21.065); dipakai sampel 22.000 | Ulasan aplikasi dan produk, kolokial | pos, neg, neutral (dari bintang) | Apache-2.0 | https://huggingface.co/datasets/jakartaresearch/id-review-gen | DIPAKAI sampel stratifikasi |
| e-commerce-sentiment-bahasa-indonesia (cermin ilhamangga dari AIbnuHibban) | 21.840 (simple 17.000, challange 4.840) | Ulasan e-commerce | positive, neutral, negative | MIT (klaim README) | https://huggingface.co/datasets/ilhamangga/e-commerce-sentiment-bahasa-indonesia | DITOLAK: simple.json seimbang sempurna 5667/5667/5666 dan teks pendek templat, indikasi sintetis; provenance cermin tanpa metode anotasi |
| carant-ai/indonesian_sentiment_dataset | 1.030.393 | Campuran banyak sumber | label_text bebas | TIDAK ADA | https://huggingface.co/datasets/carant-ai/indonesian_sentiment_dataset | DITOLAK: tanpa lisensi, agregator tanpa kurasi (sumber termasuk SmSA, FDR Dataset, ulasan Livin), kualitas tidak terkendali |
| NusaX-senti (IndoNLP) | subset Indonesia 1.000 (500/100/400) | Terjemahan SmSA ke bahasa daerah | positive, neutral, negative | CC-BY-SA-4.0 (paper NusaX) | https://huggingface.co/datasets/indonlp/NusaX-senti | DITOLAK: turunan SmSA sehingga overlap, tambahan bersih kecil |
| indonesian-googleplay-sentiment (RimuruChan67, paper ICORIS 2026) | 5.336 (Gojek, Tokopedia, Shopee) | Ulasan Google Play | positive, negative dari bintang | CC-BY-4.0 | https://huggingface.co/datasets/RimuruChan67/indonesian-googleplay-sentiment | DITOLAK: biner saja (tanpa neutral) dan kecil; cadangan bila floor kurang |
| Indonesian Fintech dan Digital Bank Reviews 2026 (Kaggle, khairan7) | klaim 40.000 seimbang | Fintech dan bank digital | belum diverifikasi | belum diverifikasi | https://www.kaggle.com/datasets/khairan7/indonesian-fintech-digital-banking-sentiment-2026 | DITOLAK: butuh autentikasi Kaggle, klaim curated tanpa paper atau metode, tidak dapat diverifikasi |
| Shopee Fashion Reviews Indonesian (Kaggle) | klaim 20.000+ | Fashion e-commerce | belum diverifikasi | belum diverifikasi | https://www.kaggle.com/datasets/jareedhnnn/shopee-fashion-reviews-indonesian | TIDAK DIKEJAR: floor sudah terpenuhi dua sumber berlisensi jelas |
| EmoT IndoNLU | sekitar 4.000 | Tweet kolokial | anger, fear, happy, love, sad | Apache-2.0 (repo IndoNLU) | https://github.com/indobenchmark/indonlu | DITOLAK: label emosi, bukan sentimen 3 kelas |

Temuan domain: tidak ada dataset sentimen saham atau keuangan Indonesia
berlabel skala besar (puluhan ribu) yang terbuka dan terverifikasi per
19 Des 2026. IDSMSA (3.288 tweet saham) dan data_fresh (578 headline)
tetap satu-satunya data domain. Skala ditempuh lewat ulasan umum
berbahasa Indonesia.

## 3. Floor kejujuran

Total gabungan = IDSMSA 3.288 + fresh 578 + baru 32.061 = 35.927 baris.
Batas minimal 30.000. Status: LOLOS dengan margin 5.927 baris.

Komposisi baru: smsa-indonlu 12.679 + id-review-gen 19.382 = 32.061.
Distribusi label baru: Positive 14.315, Negative 13.142, Neutral 4.604.

## 4. Peta label eksplisit

Target: Positive, Neutral, Negative (sama dengan produksi).

| Sumber | Label asli | Label target | Cara label asli dibuat |
|---|---|---|---|
| smsa-indonlu | positive | Positive | Anotasi manusia (IndoNLU benchmark) |
| smsa-indonlu | neutral | Neutral | Anotasi manusia |
| smsa-indonlu | negative | Negative | Anotasi manusia |
| id-review-gen | pos | Positive | Bintang 4 sampai 5 (lemah) |
| id-review-gen | neutral | Neutral | Bintang 3 (lemah) |
| id-review-gen | neg | Negative | Bintang 1 sampai 2 (lemah) |

Sampel id-review-gen diambil stratifikasi proporsional 22.000 baris
(seed 42) dari 105.324 baris penuh: neg 9.978, pos 8.494, neutral 3.528.
Alasan sampel, bukan penuh: biaya latih RF dan GB pada 100 ribu teks
tidak muat di CPU 4 core (ukur: RF single-fit 723 detik pada 35 ribu
teks), dan 22.000 sudah cukup melewati floor dengan margin.

## 5. Dedup

Metode: normalisasi casefold + lipat spasi, lalu (a) exact match dan
(b) near-dup token-Jaccard >= 0,8 terhadap test beku.

| Tahap | Buangan |
|---|---|
| Dedup internal exact (mentah 34.760 ke 32.061) | 2.699 |
| Exact vs IDSMSA-test (658) + fresh-test (174) | 0 |
| Near-dup Jaccard >= 0,8 vs kedua test beku | 0 |

Nol kebocoran ke test beku: wajar karena domain beda (ulasan vs tweet
saham dan headline pasar modal).

## 6. Audit 50 sampel vs LABEL_GUIDE

Sampel acak 50 baris dari data_scale.csv (seed 20261219, komposisi
Negative 22, Positive 21, Neutral 7; id-review-gen 27, smsa 23).
LABEL_GUIDE ditulis untuk headline pasar modal, jadi audit memakai
adaptasi domain ulasan: Positive = pujian, kepuasan, rekomendasi;
Negative = keluhan, kekecewaan, kerusakan; Neutral = faktual datar,
ambigu, atau campur seimbang (aturan edge 1).

Hasil: agreement 42/50 = 84 persen.
Per sumber: smsa-indonlu 21/23 = 91 persen; id-review-gen 21/27 = 78
persen (sesuai dugaan: label bintang itu lemah).

8 beda pendapat (nomor urut sampel, label dataset => label audit):

1. no 09 id-review-gen Neutral => Negative: keluhan packing bocor
   dominan, mitigasi untung ga banyak tidak mengimbangi.
2. no 17 id-review-gen Positive => Neutral: kualitas belum dicoba jadi
   blm bisa komen, tidak ada muatan sentimen.
3. no 24 smsa Positive => Neutral: teks hanya tidak kejam, pujian
   terlalu tipis, ambigu (borderline).
4. no 31 id-review-gen Neutral => Negative: wangi nya b aja kek parfum
   isi ulang, perbandingan merendahkan (borderline).
5. no 32 smsa Positive => Neutral: cukup bagus lawan biasa saja dan
   agak mahal, campur seimbang ikut aturan edge 1.
6. no 42 id-review-gen Positive => Neutral: beli buat kado, bersyarat
   kata temenku, tanpa sentimen sendiri.
7. no 48 id-review-gen Negative => Neutral: transaksi dibatalkan tunggu
   refund, status faktual tanpa kata emotif (borderline).
8. no 49 id-review-gen Neutral => Negative: pengiriman lama seminggu,
   keluhan eksplisit.

Kesimpulan audit: SmSA layak sebagai emas tambahan; label bintang
id-review-gen berisik sekitar 22 persen pada sampel, masih dapat dipakai
sebagai data skala dengan ekspektasi gain moderat, bukan sebagai test.

## 7. Protokol latih_scale.py

Sama dengan latih.py: 4 model (MultinomialNB, LogisticRegression,
RandomForest, GradientBoosting), TF-IDF 1 sampai 2 gram min_df 3
sublinear, StratifiedKFold 5 shuffle seed 42, skor F1-macro, test beku
yang sama (IDSMSA-test 658, fresh-test 174).
Skenario: baseline (IDSMSA-train 2.630), gabungan (+ fresh-train 404),
scale (+ data_scale 32.061, total latih 35.095).

Satu deviasi: tuning RF dan GB pada skenario scale memakai n_iter 3
(bukan 8) dengan distribusi parameter dan seed yang sama. Alasan: RF
single-fit 723 detik pada 34.760 teks di 4 core; grid penuh 8 iter x
5 fold = 40 fit akan makan di atas 8 jam per model. NB dan LR tetap
grid penuh di semua skenario.

## 8. Hasil

Run latih_scale.py hijau 1.962,8 detik (32,7 menit), 19 Des 2026.
Pemenang ketiga skenario: LogisticRegression (CV F1-macro: baseline
0,703, gabungan 0,680, scale 0,708).

| Skenario | Test | n_latih | Acc | F1-macro | ROC-AUC OvR |
|---|---|---|---|---|---|
| baseline | idsmsa-test (658) | 2.630 | 0,781 | 0,760 | 0,911 |
| baseline | fresh-test (174) | 2.630 | 0,454 | 0,442 | 0,633 |
| gabungan | idsmsa-test (658) | 3.034 | 0,767 | 0,748 | 0,907 |
| gabungan | fresh-test (174) | 3.034 | 0,506 | 0,505 | 0,750 |
| scale | idsmsa-test (658) | 35.095 | 0,717 | 0,684 | 0,882 |
| scale | fresh-test (174) | 35.095 | 0,471 | 0,459 | 0,709 |

Bacaan: ulasan umum menaikkan CV internal (0,708, data sejenis ulasan
mendominasi lipatan) tapi menurunkan kedua test domain saham. Ini
pelajaran domain shift yang bersih: volume tanpa domain merugikan.
File: hasil_scale_compare.csv.

## 9. Stretch IndoBERT

Ukur mikro (skrip _scale_tmp/indobert_micro.py, model
indobenchmark/indobert-base-p1, CPU 4 core, batch 8, max_length 128):
load model + tokenisasi 500 teks 5,5 detik; 1 epoch 500 teks 520,2 detik
(8,7 menit). Ekstrapolasi linier ke latih penuh 35.095 teks x 3 epoch =
30,4 jam CPU. Ambang full-run < 2 jam TIDAK terpenuhi, maka IndoBERT
full TIDAK dijalankan dan dicatat sebagai future work (butuh GPU).
torch dan transformers hanya terpasang lokal, TIDAK masuk requirements.

## 10. Keputusan SHIP

Aturan: ganti model produksi HANYA bila scale menang F1-macro fresh-test
>= +0,02 DAN tidak turun > 0,02 di IDSMSA-test.

Hasil: fresh-test -0,046 (gagal), IDSMSA-test -0,063 (gagal).
Keputusan: TIDAK SHIP. model_sentimen.joblib, latih.py, notebook, CSV
hasil, gambar, dan laporan TIDAK diubah. Artefak scale (data_scale.csv,
latih_scale.py, hasil_scale_compare.csv, SCALE_NOTES.md) tersimpan
sebagai riset. Rekomendasi: kejar data DOMAIN (headline pasar, tweet
saham, analis Stockbit), bukan volume umum; IndoBERT di atas data domain
adalah langkah berikutnya yang masuk akal.

## 11. Verifikasi

- Run hijau: latih_scale.py exit 0, 1.962,8 detik, log di
  _scale_tmp/latih_scale.log (tidak di-commit).
- Determinisme: skenario baseline dan gabungan direproduksi bit-identik
  dengan run latih.py sebelumnya (F1 0,7596 / 0,4415 / 0,7478 / 0,5049
  sama sampai 4 desimal), protokol dan seed sama.
- Sanity model scale: 2 dari 3 benar. "IHSG melesat 2 persen didorong
  aksi beli investor asing" diprediksi Negative (SALAH, seharusnya
  Positive, bukti pengenceran domain); sanksi OJK Negative benar; rapat
  BI Neutral benar.

## 12. Reproduksi

1. python _scale_tmp/build_scale.py (butuh unduhan SmSA dan id-review-gen
   di _scale_tmp; hanya artefak data_scale.csv yang di-commit).
2. python latih_scale.py (menulis hasil_scale_compare.csv).
3. IndoBERT mikro: python _scale_tmp/indobert_micro.py (butuh torch dan
   transformers lokal, TIDAK masuk requirements).

## 13. Delta dataset (19 Des 2026, percobaan kedua)

Waktu browsing dibatasi 30 menit. Metode: HuggingFace datasets search
API (kueri indonesian sentiment, indonesia sentiment, sentimen
indonesia, saham sentiment, SmSA, stock sentiment indonesia, indonesian
review sentiment, urut lastModified terbaru) plus pencarian web.
Fokus: dataset sentimen Indonesia 3 kelas berlabel yang RILIS atau
UPDATE setelah pencarian bagian 2 (19 Des 2026) atau yang terlewat,
plus cek ulang lisensi carant-ai. Kriteria lolos tetap: lisensi jelas
dan mengizinkan riset, label 3 kelas anotasi manusia, bukan turunan
SmSA murni, bukan sintetis templat atau label mesin, total lolos
minimal 30.000 baris.

Hasil API: TIDAK ADA dataset yang rilis atau update setelah 19 Des 2026.
lastModified terbaru yang terlihat adalah 30 Nov 2026 (cermin
e-commerce, lihat baris 8 di bawah) dan 7 Nov 2026 (pariwisata).
Semua kandidat di bawah ini bertanggal sebelum pencarian bagian 2,
jadi statusnya adalah yang terlewat, bukan rilisan baru.

| No | Kandidat | Ukuran | Lisensi | Keputusan dan bukti |
|---|---|---|---|---|
| 1 | carant-ai/indonesian_sentiment_dataset, https://huggingface.co/datasets/carant-ai/indonesian_sentiment_dataset | 1.030.393 | TETAP TANPA LISENSI (cardData dan tags API per 19 Des 2026 tidak mencantumkan lisensi, lastModified 23 Apr 2024 tidak berubah) | DITOLAK: status sama seperti bagian 2, agregator tanpa kurasi |
| 2 | will702/mendeley-indonesian-stock-sentiment, https://huggingface.co/datasets/will702/mendeley-indonesian-stock-sentiment | sekitar 3.290 tweet | CC-BY-4.0 | DITOLAK: ini IDSMSA itu sendiri (sumber Mendeley tn4vzs8tdw V3, file IDSMSA.csv), duplikat data domain yang sudah dipakai penuh, bukan data baru |
| 3 | sepidmnorozy/Indonesian_sentiment, https://huggingface.co/datasets/sepidmnorozy/Indonesian_sentiment | latih 7.926 (cek langsung) | TIDAK ADA (cardData null, tanpa README) | DITOLAK: label BINER 0/1 (5129 lawan 2797), bukan 3 kelas; tanpa lisensi; teks ulasan kuliner Bandung mirip SmSA |
| 4 | KidzRizal/twitter-sentiment-analysis, https://huggingface.co/datasets/KidzRizal/twitter-sentiment-analysis | 10.038 tweet | CC-BY-NC-SA-4.0 (nonkomersial, restriktif) | DITOLAK: label dibuat model IndoBERT fine-tuned menurut README (label mesin, bukan anotasi manusia); domain politik Prabowo, bukan saham; kecil |
| 5 | KidzRizal/twitter-sentiment-indonesian-president, https://huggingface.co/datasets/KidzRizal/twitter-sentiment-indonesian-president | 10.038 | Apache-2.0 | DITOLAK: TANPA kolom label (hanya original_tweet dan processed_tweet), tidak berlabel |
| 6 | clapAI/MultiLingualSentiment, https://huggingface.co/datasets/clapAI/MultiLingualSentiment | total 3,9 juta multibahasa, subset Indonesia 12.536 (tabel README) | Apache-2.0 | DITOLAK: subset Indonesia kecil 12.536; agregator 16 bahasa tanpa provenance per baris; risiko duplikat SmSA yang sudah dipakai penuh |
| 7 | kornwtp/smsa-ind-classification (plus cermin puttatidam dan suwaimyo), https://huggingface.co/datasets/kornwtp/smsa-ind-classification | 11.000/1.260/500 | MIT | DITOLAK: turunan SmSA murni (split identik 11000/1260/500), SmSA sudah dipakai penuh di bagian 2 |
| 8 | jakisjis, rakaacademy, Azzamwsa233, zhiaa, Archeleus, joyadriansyah, Frenethicc (semua e-commerce-sentiment-bahasa-indonesia) | belasan ribu per cermin | klaim MIT | DITOLAK: cermin dari dataset yang sama dengan AIbnuHibban/ilhamangga yang sudah ditolak di bagian 2 (seimbang sempurna, indikasi sintetis templat) |
| 9 | intanm, Tunaaaasaaaaa, sovrncrypt (semua indonesian-financial-sentiment-analysis) | intanm: latih 1.322 + uji 652 = 1.974 (cek langsung) | TIDAK ADA (cardData null) | DITOLAK: tanpa lisensi dan kecil; tiga repo tampak saling salin tanpa provenance anotasi |
| 10 | Expanic/SENTIMEN_ANALISIS_EKONOMI_INDONESIA_2026_Q1, https://huggingface.co/datasets/Expanic/SENTIMEN_ANALISIS_EKONOMI_INDONESIA_2026_Q1 | 3.376 artikel (cek langsung) | TIDAK ADA | DITOLAK tiga alasan: tanpa lisensi; label AI (kolom ai_confidence); timpang ekstrem NETRAL 3080 dari 3376 (91 persen) |
| 11 | SEACrowd/id_sentiment_analysis, https://huggingface.co/datasets/SEACrowd/id_sentiment_analysis | tidak diukur | license unknown (API) | DITOLAK: lisensi tidak diketahui |
| 12 | Malvintnw/Indonesian_Tourism..., Hadisawara/indonesian-coffee-sentiment-reviews, dwisaji/telecom, Firmawan, Husin23, adamtriwibowo | n kecil atau kosong | bervariasi | DITOLAK: Malvintnw berisi CSV kualitas udara plus app.py (bukan dataset sentimen); Hadisawara tanpa file data; sisanya di bawah 1K sampai kecil dan non domain |

Pencarian web (dataset sentimen Indonesia 3 kelas site huggingface)
tidak menemukan kandidat baru: hanya NusaX, carant-ai, googleplay,
dan SEACrowd yang semuanya sudah dinilai di bagian 2 atau di atas.

Total LOLOS: 0 dataset, 0 baris. Syarat latih cepat (minimal 1 lolos
dan total minimal 30.000) TIDAK terpenuhi, maka TIDAK ada unduhan,
TIDAK ada latih LR, TIDAK ada data_scale2.csv. Percobaan delta STOP
di tahap seleksi sesuai kontrak.

Verdict: plafon data memang sextaria. Pencarian delta 19 Des 2026
menemukan nol dataset baru yang lolos kriteria, dan kandidat terlewat
yang paling relevan domain (mendeley stock sentiment) ternyata adalah
IDSMSA itu sendiri yang sudah dipakai. Domain saham Indonesia per hari
ini hanya punya IDSMSA 3.288 tweet dan data_fresh 578 headline sebagai
data berlabel terverifikasi; tidak ada korpus puluhan ribu. Rekomendasi
tetap seperti bagian 10: produksi bertahan di model gabungan, dan jalan
maju yang realistis adalah anotasi manual data domain baru (headline
pasar, tweet saham, konten Stockbit), bukan berburu dataset umum.
