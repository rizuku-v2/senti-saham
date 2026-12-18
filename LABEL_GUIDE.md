# Panduan Label Sentimen — data_fresh.csv

Anotasi manual 578 headline pasar modal/keuangan Indonesia (18 Des 2026)
dari feed RSS detikFinance (+subkanal bursa/moneter/energi/infrastruktur/bisnis),
CNBC Indonesia (market + news), dan Antara (ekonomi).
Kolom: `teks,label,sumber,tanggal`. Label: `Positive` / `Neutral` / `Negative`.
Satuan anotasi = judul apa adanya (tanpa klik isi berita).

## 1. Positive — kabar baik / optimisme

- Pasar menguat: IHSG/rupiah/emas/saham naik, menguat, melesat, rebound, zona hijau.
- Kinerja emiten baik: laba naik, rekor, tembus target, kontrak/proyek baru,
  ekspansi, produksi naik, penjualan tumbuh, bagi dividen, rights issue terserap.
- Arus dana masuk: asing borong/net buy, investasi baru, suntikan modal.
- Regulasi/kebijakan meringankan: tarif turun, bebas tarif, diskon, insentif,
  kelonggaran/penundaan sanksi, jaminan harga tidak naik.
- Optimisme otoritatif: BI/BEI/OJK/Bos emiten "pede", "kuat", "undervalued",
  target/resolusi positif (mis. utang ditarget kelar).
- Reformasi/penguatan pasar: indeks baru, kerja sama bursa, pengawasan modern,
  restitusi dana ke investor, penjaminan polis.

## 2. Negative — kabar buruk / risiko

- Pasar melemah: IHSG/rupiah melemah, anjlok, terkoreksi, zona merah, transaksi ambruk.
- Kinerja buruk: rugi, gagal bayar, PKPU, delisting, suspensi/gembok, divestasi
  karena desakan utang, pembubaran anak usaha, pimpinan mundur/dipecat.
- Penegakan hukum & kejahatan keuangan: sanksi/denda OJK, pembekuan/pencabutan izin,
  penutupan bank/sekuritas, goreng/poles saham, korupsi, suap, penipuan/scam,
  pinjol ilegal, judol, penyelundupan, barang ilegal.
- Risiko makro: outflow asing, utang membengkak, defisit/shortfall pajak,
  beban subsidi bengkak + sinyal harga naik, PHK, protes/demo, gonjang-ganjing global,
  bencana/kecelakaan operasional, perang/serangan.
- Sinyal dovish-hawkish negatif: kenaikan suku bunga The Fed/BI yang dibingkai
  sebagai tekanan ("dibayangi", "tekanan berlapis", "perang bunga memanas").

## 3. Neutral — faktual tanpa muatan

- Kutipan datar: level kurs/indeks tanpa kata sifat ("dibuka ke Rp18.435",
  "parkir di Rp18.420", "masih betah di Rp18.400").
- Jadwal & operasional rutin: kesiapan Nataru, stok BBM aman, jadwal tol/KRL,
  deadline administratif, daftar UMK/UMP.
- Keputusan bank sentral yang dilaporkan datar tanpa bingkai tekanan
  ("Suku Bunga Acuan BI Naik Jadi 6%", "BoE Pertahankan ... di 4%").
- Klarifikasi/regulasi prosedural, rapat tanpa hasil, peluncuran produk generik,
  promo, CSR/human-interest, konten acara (detikSore), analisis tanpa vonis.
- Aksi korporasi ambigu arahnya tanpa konteks (rights issue, alih aset,
  re-tender, holdingisasi) → Neutral.

## 4. Aturan edge

1. Campur positif+negatif → sisi yang dominan di judul; bila seimbang → Neutral.
2. Konstruksi "Meski X, tapi Y" → ikuti klausa Y (penekanan): "Meski IHSG Merah,
   Tapi Asing Borong 10 Saham Ini" → Positive.
3. "Tunda/longgarkan sanksi" (keringanan bagi emiten) → Positive; "jatuhkan sanksi/
   denda/tutup/bekukan" → Negative.
4. Jaminan eksplisit stabilitas harga ("dijamin tak naik") → Positive; laporan stok/
   logistik murni ("stok aman", "disiapkan", "siaga") → Neutral.
5. Kenaikan biaya/tarif yang dibayar publik (admin bank, pangan) → Negative;
   penagihan/penerimaan pajak yang berhasil (raup, setor, terkumpul) → Positive;
   shortfall/kejar setoran → Negative, kecuali dibingkai percaya diri ("pede kejar").
6. Clickbait ambigu ("Simak...", "Bakl Seperti Ini", "Ini Biang Keroknya?",
   "Buka Suara soal Isu X" tanpa arah) → Neutral.
7. Berita kriminal/ilegal selalu Negative meski pelakunya ditindak
   (fokus pada peristiwanya, konsisten dengan "sanksi OJK → Negative").
8. "Mundur/mengundurkan diri" (pejabat pergi) → Negative; "perubahan kepemimpinan"
   (istilah korporat netral + RUPSLB) → Neutral; promosi/mutasi global → Positive.

## 5. Jejak anotasi — 6 contoh tersulit

1. "Asing Terus Kabur, IHSG Menguat-Rupiah Tertahan di Rp 18.400/USD"
   → **Negative**. Tiga sinyal (kabur=neg, menguat=pos, tertahan=neg); sisi
   negatif dominan 2 lawan 1 (aturan 1).
2. "BEI Tunda Sanksi Free Float ke 83 Emiten, Wajib Penuhi Syarat Ini"
   → **Positive**. "Tunda sanksi" = keringanan bagi emiten (aturan 3),
   mengalahkan bingkai sanksi.
3. "Waskita Mau Lepas Semua Tol buat Bayar Utang" → **Negative**.
   Divestasi bermotif desakan utang = sinyal distress, bukan ekspansi.
4. "Bengkel Pesawat Garuda Mau Terbitkan 22 Miliar Saham Baru" → **Neutral**.
   Penerbitan saham baru ambigu (dilusi vs penghimpunan dana) tanpa konteks
   tujuan → Neutral (aturan Neutral terakhir).
5. "Biaya Admin BCA Naik Mulai 2027, Ini Daftar Terbarunya" → **Negative**.
   Kenaikan biaya dibayar publik = beban (aturan 5), meski baik untuk pendapatan bank.
6. "Arab Saudi Diskon Besar-besaran Harga Minyak, Terendah dalam 20 Tahun!"
   → **Negative**. Dibaca sebagai sinyal lemahnya permintaan (risk-off),
   bukan kabar baik impor murah.

## 6. Kendali mutu

- Blind re-label 10% sampel acak (seed 20261218, n=58, tanpa melihat label
  pertama): agreement **58/58 = 100%**.
- Verifikasi file: 578 baris, tanpa teks kosong/duplikat, label hanya
  Positive/Neutral/Negative. Distribusi: Positive 223, Neutral 188, Negative 167.
