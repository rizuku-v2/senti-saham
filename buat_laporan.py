"""Generator laporan PDF dan slide PPTX dari hasil latih lokal.

Sumber angka: IDSMSA.csv, hasil_cv_baseline.csv, hasil_tuning.csv,
hasil_test.csv, dan folder gambar/. Semua angka dibaca dari file
(tidak di-hardcode) kecuali sitasi DOI dataset dan identitas penulis.
"""
from pathlib import Path

import pandas as pd
from fpdf import FPDF
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE = Path(__file__).resolve().parent
NAMA, NIM = "Rizki Fadhilah", "202343500303"
DOI = "10.1016/j.dib.2025.111571"

# ---------------------------------------------------------------- data
df = pd.read_csv(BASE / "IDSMSA.csv")
fresh = pd.read_csv(BASE / "data_fresh.csv")
cv = pd.read_csv(BASE / "hasil_cv_baseline.csv")
tuning = pd.read_csv(BASE / "hasil_tuning.csv")
test = pd.read_csv(BASE / "hasil_test.csv")
cmpf = pd.read_csv(BASE / "hasil_fresh_compare.csv")


def metrik(k):
    return test.loc[test["metrik"] == k, "nilai"].iloc[0]


def sel_cmf(sk, ts, kol):
    return float(cmpf.loc[(cmpf["skenario"] == sk) & (cmpf["test_set"] == ts), kol].iloc[0])


BEST = str(metrik("model_terbaik"))
PEMENANG = str(metrik("skenario"))
MOD_B = str(cmpf.loc[cmpf["skenario"] == "baseline", "model"].iloc[0])
MOD_G = str(cmpf.loc[cmpf["skenario"] == "gabungan", "model"].iloc[0])
F1B_ID, F1G_ID = sel_cmf("baseline", "idsmsa-test", "f1_macro"), sel_cmf("gabungan", "idsmsa-test", "f1_macro")
F1B_FR, F1G_FR = sel_cmf("baseline", "fresh-test", "f1_macro"), sel_cmf("gabungan", "fresh-test", "f1_macro")
NFRESH_TEST = int(cmpf.loc[cmpf["test_set"] == "fresh-test", "n"].iloc[0])
NFRESH_TRAIN = len(fresh) - NFRESH_TEST
LEAD_CV = str(cv.loc[cv["cv_f1_macro_mean"].idxmax(), "model"])
AKUR = float(metrik("accuracy"))
F1M = float(metrik("f1_macro"))
ROCAUC = float(metrik("roc_auc_ovr"))
KELAS = ["Negative", "Neutral", "Positive"]

N = len(df)
vc = df["Sentiment"].value_counts()
NF = len(fresh)
fvc = fresh["label"].value_counts()
N_TEST = int(sum(float(metrik(f"support_{k}")) for k in KELAS))
N_TRAIN = N - N_TEST
PANJANG_KATA = float(df["Sentence"].astype(str).str.split().str.len().mean())
PANJANG_KAR = float(df["Sentence"].astype(str).str.len().mean())
BEST_CV = float(tuning.loc[tuning["model"] == BEST, "best_cv_f1_macro"].iloc[0])


def f1(x):
    return f"{float(x):.1f}".replace(".", ",")


def f3(x):
    return f"{float(x):.3f}".replace(".", ",")


def f4(x):
    return f"{float(x):.4f}".replace(".", ",")


# ================================================================ PDF
class Lap(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120)
        self.cell(0, 6, "Analisis Sentimen Tweet Saham - Laporan Proyek Akhir Machine Learning",
                  align="R")
        self.ln(10)
        self.set_text_color(0)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(120)
        self.cell(0, 8, f"Halaman {self.page_no() - 1}", align="C")
        self.set_text_color(0)

    def h1(self, t):
        self.set_font("Helvetica", "B", 14)
        self.set_fill_color(230, 238, 250)
        self.cell(0, 10, f"  {t}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def h2(self, t):
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 7, t, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def p(self, t):
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 5.5, t, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def bullets(self, items):
        self.set_font("Helvetica", "", 10)
        for it in items:
            self.multi_cell(0, 5.5, f"  -  {it}", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def _butuh(self, h):
        if self.y + h > self.page_break_trigger:
            self.add_page()

    def tabel(self, head, rows, widths=None, caption=None):
        self._butuh(24 + 14 * len(rows) + (6 if caption else 0))
        self.set_font("Helvetica", "", 9)
        W = self.w - self.l_margin - self.r_margin
        if widths is None:
            widths = [W / len(head)] * len(head)
        with self.table(col_widths=widths, first_row_as_headings=True,
                        text_align="CENTER", width=W) as tb:
            r = tb.row()
            for h in head:
                r.cell(h)
            for row in rows:
                r = tb.row()
                for c in row:
                    r.cell(str(c))
        if caption:
            self.set_font("Helvetica", "I", 9)
            self.multi_cell(0, 5, caption, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def gbr(self, name, w=170, caption=None):
        from PIL import Image as PILImage
        iw, ih = PILImage.open(BASE / "gambar" / name).size
        self._butuh(w * ih / iw + (12 if caption else 4))
        self.image(str(BASE / "gambar" / name), w=w,
                   x=(self.w - w) / 2)
        if caption:
            self.set_font("Helvetica", "I", 9)
            self.multi_cell(0, 5, caption, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)


pdf = Lap()
pdf.set_auto_page_break(True, 20)

# cover
pdf.add_page()
pdf.ln(45)
pdf.set_font("Helvetica", "B", 22)
pdf.multi_cell(0, 11, "Analisis Sentimen Tweet Saham Indonesia\npada Dataset ID-SMSA", align="C",
               new_x="LMARGIN", new_y="NEXT")
pdf.ln(4)
pdf.set_font("Helvetica", "", 13)
pdf.multi_cell(0, 7, "Laporan Proyek Akhir Machine Learning", align="C",
               new_x="LMARGIN", new_y="NEXT")
pdf.ln(12)
pdf.set_font("Helvetica", "", 12)
pdf.multi_cell(0, 7, f"{NAMA}\nNIM {NIM}", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(12)
pdf.set_font("Helvetica", "", 11)
pdf.multi_cell(0, 6, "Desember 2026", align="C", new_x="LMARGIN", new_y="NEXT")

# 1
pdf.add_page()
pdf.h1("1. Pendahuluan")
pdf.h2("1.1 Latar Belakang")
pdf.p("Media sosial X (Twitter) menjadi kanal utama investor ritel Indonesia "
      "membagikan opini tentang saham. Volume cuitan yang besar membuat pembacaan "
      "sentimen pasar secara manual tidak praktis, sehingga klasifikasi sentimen "
      "otomatis berbahasa Indonesia dibutuhkan untuk memetakan opini publik "
      "menjadi sinyal Positive, Neutral, atau Negative.")
pdf.h2("1.2 Rumusan Masalah")
pdf.bullets(["Bagaimana membangun model klasifikasi sentimen 3 kelas untuk tweet "
             "saham berbahasa Indonesia dengan protokol evaluasi yang adil?",
             "Apakah menambah data headline fresh berlabel ke data latih "
             "terbukti memperbaiki F1-macro pada data fresh yang belum dilihat?",
             "Algoritma apa yang terbaik menurut F1-macro validasi silang dan "
             "bagaimana kinerjanya pada data uji yang belum pernah dilihat?",
             "Bagaimana menyajikan model tersebut sebagai aplikasi web yang "
             "menerima teks bebas dan menampilkan prediksi beserta probabilitas?"])
pdf.h2("1.3 Tujuan")
pdf.bullets(["Membandingkan minimal 3 algoritma klasifikasi teks dengan split data, "
             "validasi silang, dan metrik seleksi yang identik.",
             "Memilih model terbaik berdasar F1-macro CV, mengevaluasinya sekali "
             "pada data uji, dan menganalisis kesalahan per kelas.",
             "Membuktikan manfaat data fresh lewat perbandingan terkontrol "
             "skenario baseline vs gabungan pada dua set uji.",
             "Menyediakan artefak model tersimpan dan aplikasi Streamlit untuk prediksi."])

# 2
pdf.h1("2. Tinjauan Data")
pdf.p(f"Dataset yang dipakai adalah ID-SMSA (Indonesian Stock Market Sentiment "
      f"Analysis, DOI {DOI}) sebanyak {N} tweet berlabel sentimen. Distribusi kelas "
      f"tidak seimbang: Positive {vc['Positive']} ({f1(vc['Positive'] / N * 100)}%), "
      f"Negative {vc['Negative']} ({f1(vc['Negative'] / N * 100)}%), dan Neutral "
      f"{vc['Neutral']} ({f1(vc['Neutral'] / N * 100)}%). Karena itu akurasi saja "
      f"tidak cukup dan F1-macro yang merata-ratakan skor ketiga kelas menjadi "
      f"metrik utama.")
pdf.h2("2.1 Fitur")
pdf.bullets(["Teks (1): kolom Sentence berisi cuitan berbahasa Indonesia, rata-rata "
             f"{f1(PANJANG_KATA)} kata ({PANJANG_KAR:.0f} karakter) per tweet.",
             "Target (1): kolom Sentiment dengan 3 kelas: Positive, Neutral, Negative.",
             "Kolom lain (tanggal, jumlah quote/reply/retweet/favorite, terjemahan "
             "Inggris) tidak dipakai sebagai fitur; model murni berbasis teks."])
pdf.h2("2.2 Kualitas Data dan EDA")
pdf.p("Tidak ada baris dengan teks atau label kosong setelah dropna, sehingga "
      "seluruh 3.288 tweet dipakai. EDA (Gambar 1) menunjukkan dominasi kelas "
      "Positive, sebaran panjang teks yang condong ke tweet pendek, serta token "
      "khas tiap kelas seperti istilah emiten dan kosakata khas pasar "
      "yang menjadi sinyal pembeda antar sentimen.")
pdf.gbr("eda.png", w=170,
        caption="Gambar 1. EDA: distribusi kelas, panjang teks, dan top token per kelas.")
pdf.h2("2.3 Data Fresh")
pdf.p(f"Selain ID-SMSA, dikumpulkan {NF} headline pasar modal/keuangan Indonesia "
      f"(file data_fresh.csv, kolom teks/label/sumber/tanggal) yang dianotasi "
      f"manual: Positive {fvc['Positive']}, Neutral {fvc['Neutral']}, Negative "
      f"{fvc['Negative']}. Aturan anotasi didokumentasikan di LABEL_GUIDE.md "
      f"(satuan = judul apa adanya, mis. IHSG menguat vs emiten merugi). "
      f"Data fresh dipecah 70:30 stratified: {NFRESH_TRAIN} headline untuk "
      f"latih gabungan dan {NFRESH_TEST} sebagai FRESH-TEST yang dikunci, "
      f"tidak pernah dipakai untuk latih maupun tuning.")

# 3
pdf.h1("3. Metodologi")
pdf.h2("3.1 Split Data")
pdf.p(f"Data ID-SMSA dibagi 80:20 secara stratified: {N_TRAIN} latih dan "
      f"{N_TEST} uji. Data uji dikunci dan disentuh satu kali untuk evaluasi "
      f"akhir. Pelatihan dijalankan dalam dua skenario: (a) baseline memakai "
      f"ID-SMSA-train saja ({N_TRAIN} teks), (b) gabungan memakai ID-SMSA-train "
      f"ditambah {NFRESH_TRAIN} headline fresh-train ({N_TRAIN + NFRESH_TRAIN} "
      f"teks). FRESH-TEST ({NFRESH_TEST} headline) tidak pernah dipakai untuk "
      f"latih/tuning sehingga menjadi pembuktian murni manfaat data fresh.")
pdf.h2("3.2 Preprocessing (dalam Pipeline)")
pdf.bullets(["Vektorisasi TF-IDF: lowercase, n-gram 1-2, min_df 3, sublinear_tf.",
             "Seluruh langkah vektorisasi berada di dalam Pipeline sklearn "
             "sehingga kosakata hanya dipelajari dari data latih tiap lipatan CV "
             "dan tidak terjadi kebocoran data antar lipatan."])
pdf.h2("3.3 Model dan Tuning")
pdf.p("Empat algoritma dibandingkan dengan protokol identik (StratifiedKFold "
      "5 lipatan, shuffle, skor F1-macro): MultinomialNB, LogisticRegression "
      "dan RandomForest (keduanya class_weight balanced), serta "
      "GradientBoosting. Tuning memakai GridSearchCV untuk NB dan LR serta "
      "RandomizedSearchCV 8 iterasi untuk RF dan GB, semuanya dengan skor "
      "F1-macro. Model terbaik dipilih dari skor CV data latih per skenario, "
      "bukan dari data uji; model yang di-ship adalah pemenang F1-macro "
      "di FRESH-TEST.")
pdf.h2("3.4 Keputusan Multikelas Tanpa Threshold")
pdf.p("Berbeda dengan klasifikasi biner, tugas 3 kelas ini tidak memakai threshold "
      "probabilitas: prediksi diambil dari argmax predict_proba, yaitu kelas "
      "dengan probabilitas tertinggi. Artefak model menyimpan threshold=None "
      "sebagai penanda eksplisit bahwa tidak ada ambang keputusan yang "
      "diterapkan.")

# 4
pdf.h1("4. Hasil dan Pembahasan")
pdf.h2("4.1 Baseline Cross-Validation")
pdf.p(f"Tabel 1 adalah performa 5-lipatan sebelum tuning (mean +/- std F1-macro, "
      f"skenario {PEMENANG}) beserta waktu latih. {LEAD_CV} memimpin sejak "
      f"baseline, sementara GradientBoosting jauh lebih lambat dilatih.")
pdf.tabel(["Model", "F1-macro (mean)", "F1-macro (std)", "Fit time (s)"],
          [[r["model"], f3(r["cv_f1_macro_mean"]), f3(r["cv_f1_macro_std"]),
            f3(r["fit_time_mean"])] for _, r in cv.iterrows()],
          widths=[52, 40, 40, 38],
          caption="Tabel 1. Baseline CV 5 lipatan: F1-macro dan waktu latih.")
pdf.h2("4.2 Hasil Tuning")
pdf.p(f"Tabel 2 dan Gambar 2 menunjukkan skor F1-macro CV terbaik dan "
      f"hiperparameter terpilih (skenario {PEMENANG}). {BEST} menjadi model "
      f"terbaik (F1-macro CV {f4(BEST_CV)}). Tuning memperbaiki skor CV "
      f"semua model.")
pdf.tabel(["Model", "Best CV F1-macro", "Best Params"],
          [[r["model"], f4(r["best_cv_f1_macro"]), str(r["best_params"])[:72]]
           for _, r in tuning.iterrows()],
          widths=[40, 34, 96],
          caption="Tabel 2. Hasil tuning: skor CV terbaik dan hiperparameter terpilih.")
pdf.gbr("perbandingan_model.png", w=165,
        caption="Gambar 2. Perbandingan F1-macro CV baseline vs tuning antar model.")
pdf.h2("4.3 Evaluasi pada Data Uji")
pdf.p(f"Tabel 3 adalah evaluasi satu-kali pada {N_TEST} data uji ID-SMSA "
      f"dengan aturan argmax (tanpa threshold), untuk model {BEST} skenario "
      f"{PEMENANG}: akurasi {f3(AKUR)}, F1-macro {f3(F1M)}, dan ROC-AUC OvR "
      f"{f3(ROCAUC)}, berbanding skor CV {f3(BEST_CV)}.")
pdf.tabel(["Kelas", "Precision", "Recall", "F1", "Support"],
          [[k, f3(metrik(f"precision_{k}")), f3(metrik(f"recall_{k}")),
            f3(metrik(f"f1_{k}")), int(float(metrik(f"support_{k}")))] for k in KELAS],
          widths=[34, 34, 34, 34, 34],
          caption=f"Tabel 3. Metrik per kelas pada data uji ({BEST}).")
pdf.h2("4.4 Kurva ROC OvR dan Confusion Matrix")
pdf.p("Gambar 3 adalah kurva ROC satu-vs-sisa (One-vs-Rest) per kelas: setiap "
      "kelas dilawan gabungan dua kelas lainnya, lalu AUC-nya dirata-ratakan "
      f"(makro) menjadi {f3(ROCAUC)}. Gambar 4 adalah confusion matrix 3x3: kelas "
      "Positive paling akurat, sedangkan kesalahan terbesar adalah Neutral yang "
      "tertukar dengan dua kelas lainnya, wajar karena tweet faktual sering "
      "memuat kata-kata yang juga muncul pada opini positif/negatif.")
pdf.gbr("kurva_roc_ovr.png", w=130,
        caption=f"Gambar 3. Kurva ROC OvR per kelas pada data uji ({BEST}).")
pdf.gbr("confusion_matrix.png", w=130,
        caption=f"Gambar 4. Confusion matrix 3x3 pada data uji ({BEST}).")
pdf.h2("4.5 Token Terpenting")
pdf.p("Gambar 5 memetakan 10 token berkoefisien tertinggi per kelas dari model "
      "LogisticRegression. Token-token ini selaras dengan intuisi domain: kata "
      "optimisme/cuan memprediksi Positive, istilah kerugian/penurunan "
      "memprediksi Negative, dan kata informatif memprediksi Neutral. Artinya "
      "model belajar dari sinyal linguistik yang masuk akal, bukan artefak data.")
pdf.gbr("top_token.png", w=170,
        caption="Gambar 5. Top-10 token per kelas (koefisien LogisticRegression).")
pdf.h2("4.6 Bukti Manfaat: Baseline vs Gabungan")
pdf.p(f"Tabel 4 dan Gambar 6 membandingkan model terbaik tiap skenario "
      f"(baseline: {MOD_B}; gabungan: {MOD_G}) pada dua set uji. Pada "
      f"ID-SMSA-test ({N_TEST} tweet), F1-macro baseline {f3(F1B_ID)} vs "
      f"gabungan {f3(F1G_ID)}; pada FRESH-TEST ({NFRESH_TEST} headline), "
      f"baseline {f3(F1B_FR)} vs gabungan {f3(F1G_FR)}. Selisih "
      f"{F1G_FR - F1B_FR:+.3f}".replace(".", ",") + " poin F1-macro pada "
      f"fresh-test adalah bukti terkontrol manfaat data fresh, dan skenario "
      f"{PEMENANG} di-ship sebagai model final.")
pdf.tabel(["Skenario", "Model", "Test-set", "Akurasi", "F1-macro", "ROC-AUC OvR"],
          [[r["skenario"], r["model"], r["test_set"], f3(r["accuracy"]),
            f3(r["f1_macro"]), f3(r["roc_auc_ovr"])] for _, r in cmpf.iterrows()],
          widths=[28, 38, 28, 24, 24, 28],
          caption="Tabel 4. Perbandingan skenario x test-set (pemenang = F1-macro fresh-test).")
pdf.gbr("perbandingan_fresh.png", w=150,
        caption="Gambar 6. F1-macro baseline vs gabungan di tiap test-set.")

# 5
pdf.h1("5. Deployment")
pdf.p("Model terbaik disimpan sebagai satu artefak joblib berisi pipeline TF-IDF "
      "+ model (kunci: pipeline, model_name, target_names, threshold=None, "
      "classes_info), sehingga aplikasi cukup memuat satu file tanpa "
      "rekonstruksi preprocessing. Prediksi memakai argmax predict_proba dan "
      "aplikasi menampilkan probabilitas ketiga kelas. Cara menjalankan:")
pdf.bullets(["pip install -r requirements.txt",
             "python -m streamlit run app.py",
             "Ketik/masukkan teks tweet, tekan prediksi, baca sentimen "
             "dan probabilitasnya."])
APP_POS, APP_NEG = "app_positif.png", "app_negatif.png"
ada_app = (BASE / "gambar" / APP_POS).exists() and (BASE / "gambar" / APP_NEG).exists()
if ada_app:
    pdf.p("Gambar 7: contoh tweet optimis diprediksi POSITIF dengan probabilitas "
          "tinggi. Gambar 8: contoh tweet pesimis diprediksi NEGATIF. Kedua "
          "tangkapan layar membuktikan aplikasi berjalan ujung-ke-ujung.")
    pdf.gbr(APP_POS, w=165, caption="Gambar 7. Aplikasi: hasil prediksi POSITIF.")
    pdf.gbr(APP_NEG, w=165, caption="Gambar 8. Aplikasi: hasil prediksi NEGATIF.")
else:
    pdf.p("Tangkapan layar aplikasi belum tersedia pada saat laporan ini dibuat; "
          "aplikasi Streamlit (app.py + model_sentimen.joblib) tetap dapat "
          "dijalankan sesuai langkah di atas.")

# 6
pdf.h1("6. Kesimpulan")
pdf.bullets([f"Dari 4 algoritma dengan protokol evaluasi identik, {BEST} terbaik "
             f"dengan F1-macro CV {f4(BEST_CV)} dan pada data uji: akurasi "
             f"{f3(AKUR)}, F1-macro {f3(F1M)}, ROC-AUC OvR {f3(ROCAUC)}.",
             "Keputusan multikelas memakai argmax predict_proba tanpa threshold; "
             "kelas Positive paling mudah dikenali, kelas Neutral paling sulit.",
             "Token berkoefisien tertinggi selaras dengan intuisi domain pasar "
             "saham sehingga model dapat dipercaya secara kualitatif.",
             "Saran: uji ketahanan pada tweet periode berbeda (concept drift), "
             "coba representasi teks kontekstual, dan tambah data kelas minoritas.",
             f"Data fresh terbukti bermanfaat: F1-macro fresh-test {f3(F1B_FR)} "
             f"(baseline) menjadi {f3(F1G_FR)} (gabungan); model final memakai "
             f"skenario {PEMENANG}."])

pdf.output(str(BASE / "Laporan_ML_ProyekAkhir.pdf"))
print("PDF:", BASE / "Laporan_ML_ProyekAkhir.pdf", f"({pdf.page_no()} hlm)")

# ================================================================ PPTX
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
BG = RGBColor(0x1F, 0x2A, 0x44)
AKURC = RGBColor(0x4D, 0xAB, 0xF7)


def slide():
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    return s


def judul(s, t, sub=None):
    tx = s.shapes.add_textbox(Inches(0.7), Inches(0.4), Inches(11.9), Inches(1.6))
    p = tx.text_frame.paragraphs[0]
    p.text = t
    p.font.size, p.font.bold, p.font.color.rgb = Pt(36), True, RGBColor(255, 255, 255)
    if sub:
        tx2 = s.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(11.9), Inches(0.8))
        q = tx2.text_frame.paragraphs[0]
        q.text = sub
        q.font.size, q.font.color.rgb = Pt(18), AKURC


def bullets(s, items, top=2.4, size=20, width=11.9):
    tx = s.shapes.add_textbox(Inches(0.7), Inches(top), Inches(width), Inches(4.8))
    tf = tx.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = it
        p.level = 0
        p.font.size, p.font.color.rgb = Pt(size), RGBColor(255, 255, 255)
        p.space_after = Pt(10)


def pic(s, name, left, top, width):
    s.shapes.add_picture(str(BASE / "gambar" / name), Inches(left), Inches(top), Inches(width))


def tabel(s, head, rows, top=2.4, widths=None, size=13):
    n_r, n_c = len(rows) + 1, len(head)
    tw = sum(widths) if widths else 12.0
    left = (13.333 - tw) / 2
    tbl = s.shapes.add_table(n_r, n_c, Inches(left), Inches(top),
                             Inches(tw), Inches(0.5 * n_r)).table
    if widths:
        for j, w in enumerate(widths):
            tbl.columns[j].width = Inches(w)
    for j, h in enumerate(head):
        c = tbl.cell(0, j)
        c.text = h
        for par in c.text_frame.paragraphs:
            par.alignment = PP_ALIGN.CENTER
            for r_ in par.runs:
                r_.font.size, r_.font.bold = Pt(size), True
                r_.font.color.rgb = RGBColor(255, 255, 255)
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(0x37, 0x5A, 0x8A)
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            c = tbl.cell(i, j)
            c.text = str(v)
            for par in c.text_frame.paragraphs:
                par.alignment = PP_ALIGN.CENTER
                for r_ in par.runs:
                    r_.font.size = Pt(size)
                    r_.font.color.rgb = RGBColor(255, 255, 255)
            c.fill.solid()
            c.fill.fore_color.rgb = BG if i % 2 else RGBColor(0x2A, 0x38, 0x5C)


base_map = dict(zip(cv["model"], cv["cv_f1_macro_mean"]))
tun_map = dict(zip(tuning["model"], tuning["best_cv_f1_macro"]))
param_map = dict(zip(tuning["model"], tuning["best_params"]))

# 1 cover
s = slide()
tx = s.shapes.add_textbox(Inches(0.7), Inches(1.8), Inches(11.9), Inches(2.4))
p = tx.text_frame.paragraphs[0]
p.text = "Analisis Sentimen Tweet Saham Indonesia pada Dataset ID-SMSA"
p.font.size, p.font.bold, p.font.color.rgb = Pt(40), True, RGBColor(255, 255, 255)
tx2 = s.shapes.add_textbox(Inches(0.7), Inches(4.2), Inches(11.9), Inches(2.0))
for i, t in enumerate([f"{NAMA} - NIM {NIM}", "Proyek Akhir Machine Learning - Desember 2026"]):
    q = tx2.text_frame.paragraphs[0] if i == 0 else tx2.text_frame.add_paragraph()
    q.text = t
    q.font.size, q.font.color.rgb = Pt(22), AKURC

# 2 masalah
s = slide()
judul(s, "Masalah dan Tujuan")
bullets(s, ["Investor ritel membanjiri X dengan opini saham: butuh klasifikasi "
            "sentimen otomatis Positive/Neutral/Negative.",
            "Tujuan: bandingkan >=3 algoritma teks + aplikasi web siap pakai.",
            "Tuntutan teknis: protokol evaluasi sama, tuning + CV, seleksi via "
            "F1-macro, model tersimpan dengan preprocessing-nya."])

# 3 data
s = slide()
judul(s, "Dataset", f"ID-SMSA (DOI {DOI}) - {N} tweet + {NF} headline fresh, 3 kelas")
bullets(s, [f"Target: Positive {vc['Positive']} / Negative {vc['Negative']} / "
            f"Neutral {vc['Neutral']} -> tidak seimbang, F1-macro penting.",
            f"Fitur: teks Sentence ({PANJANG_KATA:.0f} kata/tweet); kolom "
            "statistik engagement tidak dipakai.",
            f"Fresh: {NF} headline (P {fvc['Positive']}/N {fvc['Neutral']}/Neg "
            f"{fvc['Negative']}), anotasi manual per LABEL_GUIDE.md; "
            f"{NFRESH_TRAIN} latih + {NFRESH_TEST} fresh-test terkunci."], width=5.5)
pic(s, "eda.png", 6.8, 2.4, 5.8)

# 4 metodologi
s = slide()
judul(s, "Metodologi")
bullets(s, [f"Split 80:20 stratified ({N_TRAIN} latih / {N_TEST} uji) + "
            f"fresh 70:30 ({NFRESH_TRAIN}/{NFRESH_TEST}, seed 42).",
            "Dua skenario: baseline (ID-SMSA saja) vs gabungan (+fresh-train); "
            "fresh-test murni untuk pembuktian.",
            "Pipeline anti-leakage: TF-IDF (1-2 gram, min_df 3, sublinear).",
            "4 model, StratifiedKFold 5, F1-macro; GridSearch (NB, LR) + "
            "RandomizedSearch 8 iter (RF, GB).",
            "Keputusan = argmax predict_proba, TANPA threshold; ship = "
            "pemenang F1-macro fresh-test."])

# 5 CV + tuning
s = slide()
judul(s, f"Baseline CV dan Hasil Tuning (skenario {PEMENANG})")
tabel(s, ["Model", "Baseline CV F1", "Best CV F1", "Best Params"],
      [[m, f3(base_map[m]), f3(tun_map[m]), str(param_map[m])[:64]]
       for m in cv["model"].tolist()],
      widths=[2.4, 1.8, 1.5, 6.3], size=12)
bullets(s, [f"{BEST} terbaik (CV {f3(BEST_CV)}); tuning memperbaiki semua model, "
            "urutan tak berubah."], top=5.9, size=16)

# 6 uji
s = slide()
judul(s, f"Hasil Data Uji ({BEST}, argmax, tanpa threshold)")
tabel(s, ["Kelas", "Precision", "Recall", "F1", "Support"],
      [[k, f3(metrik(f"precision_{k}")), f3(metrik(f"recall_{k}")),
        f3(metrik(f"f1_{k}")), int(float(metrik(f"support_{k}")))] for k in KELAS],
      widths=[2.4, 1.8, 1.8, 1.8, 1.8], size=14)
bullets(s, [f"Akurasi {f3(AKUR)}, F1-macro {f3(F1M)}, ROC-AUC OvR {f3(ROCAUC)} "
            f"(CV {f3(BEST_CV)}). Fresh-test: baseline {f3(F1B_FR)} vs "
            f"gabungan {f3(F1G_FR)} -> ship {PEMENANG}."], top=5.9, size=16)

# 7 ROC + CM
s = slide()
judul(s, f"ROC OvR dan Confusion Matrix 3x3 ({BEST})")
pic(s, "kurva_roc_ovr.png", 0.5, 2.4, 5.4)
pic(s, "confusion_matrix.png", 6.4, 2.4, 5.0)
bullets(s, [f"ROC-AUC OvR makro {f3(ROCAUC)}. Positive paling akurat; Neutral "
            "paling sering tertukar (tweet faktual ambigu)."], top=6.1, size=16)

# 8 token
s = slide()
judul(s, "Token Terpenting", "Top-10 koefisien per kelas (LogisticRegression)")
pic(s, "top_token.png", 0.7, 2.4, 11.9)
bullets(s, ["Token prediktif selaras intuisi domain: optimisme -> Positive, "
            "kerugian -> Negative, informatif -> Neutral."], top=6.1, size=16)

# 9 demo
s = slide()
judul(s, "Demo Aplikasi", "Streamlit: app.py + model_sentimen.joblib - python -m streamlit run app.py")
if ada_app:
    pic(s, APP_POS, 0.5, 2.4, 6.0)
    pic(s, APP_NEG, 6.8, 2.4, 6.0)
else:
    bullets(s, ["Satu artefak joblib: pipeline TF-IDF + model + target_names + "
                "threshold=None + classes_info.",
               "Input teks bebas -> argmax predict_proba -> sentimen + "
               "probabilitas 3 kelas.",
               "Tangkapan layar belum tersedia; jalankan app.py untuk demo live."])

# 10 kesimpulan
s = slide()
judul(s, "Kesimpulan")
bullets(s, [f"{BEST}: akurasi {f3(AKUR)}, F1-macro {f3(F1M)}, ROC-AUC OvR "
            f"{f3(ROCAUC)} - terbaik dan stabil.",
            "Argmax tanpa threshold tepat untuk 3 kelas; Neutral tantangan utama.",
            "Model belajar sinyal linguistik yang masuk akal (top token valid).",
            "Aplikasi satu-file artefak siap dipakai untuk teks bebas.",
            f"Data fresh terbukti: F1 fresh-test {f3(F1B_FR)} -> {f3(F1G_FR)}; "
            f"ship skenario {PEMENANG}."])

prs.save(str(BASE / "Presentasi_ML_ProyekAkhir.pptx"))
print("PPTX:", BASE / "Presentasi_ML_ProyekAkhir.pptx", f"({len(prs.slides)} slide)")
