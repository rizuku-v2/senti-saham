"""Makalah UNINDRA: Klasifikasi Sentimen Saham Indonesia (TF-IDF + Logistic Regression).

Membaca angka dari CSV hasil (hasil_cv_baseline, hasil_tuning, hasil_test,
hasil_fresh_compare, hasil_scale_compare, IDSMSA, data_fresh, data_scale) lalu
menulis Makalah_UNINDRA_RizkiFadhilah.pdf (fpdf2) dan .docx (python-docx).

Gaya makalah kampus: Times New Roman 12, isi rata kiri kanan spasi ganda,
margin 4-3-3-3 cm, cover logo, pengesahan, kata pengantar, daftar isi,
Bab I sampai V, daftar pustaka.
"""
import ast
import csv
import tempfile
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
GAMBAR = BASE / "gambar"
PDF_OUT = BASE / "Makalah_UNINDRA_RizkiFadhilah.pdf"
DOCX_OUT = BASE / "Makalah_UNINDRA_RizkiFadhilah.docx"

JUDUL = "Klasifikasi Sentimen Saham Indonesia Menggunakan TF-IDF dan Logistic Regression"
NAMA, NIM = "Rizki Fadhilah", "202343500303"
PRODI = "Program Studi Teknik Informatika"
FAK = "Fakultas Teknik dan Ilmu Komputer"
UNIV = "Universitas Indraprasta PGRI"
KOTA, BULAN_TAHUN = "Jakarta", "Desember 2026"
DOSEN = "Didik Nurhuda, S.Si., M.Sc"
DOI = "10.1016/j.dib.2025.111571"


# ---------------------------------------------------------------- data
def baca_csv(nama):
    with open(BASE / nama, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def kolom(nama, kunci):
    with open(BASE / nama, encoding="utf-8-sig", newline="") as f:
        return [r[kunci] for r in csv.DictReader(f)]


def f3(x):
    return f"{float(x):.3f}".replace(".", ",")


def f2(x):
    return f"{float(x):.2f}".replace(".", ",")


def rib(x):
    return f"{int(float(x)):,}".replace(",", ".")


cv_rows = baca_csv("hasil_cv_baseline.csv")
tuning_rows = baca_csv("hasil_tuning.csv")
test_map = {r["metrik"]: r["nilai"] for r in baca_csv("hasil_test.csv")}
fresh_rows = baca_csv("hasil_fresh_compare.csv")
scale_rows = baca_csv("hasil_scale_compare.csv")

idsmsa_label = Counter(kolom("IDSMSA.csv", "Sentiment"))
fresh_label = Counter(kolom("data_fresh.csv", "label"))
scale_label = Counter(kolom("data_scale.csv", "label"))
N_ID = sum(idsmsa_label.values())
N_FR = sum(fresh_label.values())
N_SC = sum(scale_label.values())

cv_map = {r["model"]: r for r in cv_rows}
tun_map = {r["model"]: r for r in tuning_rows}


def sel(rows, sk, ts, col):
    for r in rows:
        if r["skenario"] == sk and r["test_set"] == ts:
            return r[col]
    raise KeyError((sk, ts, col))


def fmt_params(s):
    d = ast.literal_eval(s)
    out = []
    for k, v in d.items():
        k = k.replace("model__", "")
        if isinstance(v, float):
            v = f"{v:.3f}".replace(".", ",").rstrip("0").rstrip(",")
        out.append(f"{k} {v}")
    return ", ".join(out)


MODELS = ["MultinomialNB", "LogisticRegression", "RandomForest", "GradientBoosting"]
DISP = {"MultinomialNB": "Naive Bayes", "LogisticRegression": "Logistic Regression",
        "RandomForest": "Random Forest", "GradientBoosting": "Gradient Boosting"}

N_TRAIN = int(float(sel(scale_rows, "baseline", "idsmsa-test", "n_latih")))
N_TEST = int(float(sel(scale_rows, "baseline", "idsmsa-test", "n")))
N_FTEST = int(float(sel(fresh_rows, "baseline", "fresh-test", "n")))
N_FTRAIN = N_FR - N_FTEST
N_GAB = int(float(sel(scale_rows, "gabungan", "idsmsa-test", "n_latih")))
N_SCL = int(float(sel(scale_rows, "scale", "idsmsa-test", "n_latih")))

D = dict(
    n_id=rib(N_ID), n_pos=rib(idsmsa_label["Positive"]),
    n_neg=rib(idsmsa_label["Negative"]), n_neu=rib(idsmsa_label["Neutral"]),
    n_fr=rib(N_FR), n_fr_pos=rib(fresh_label["Positive"]),
    n_fr_neg=rib(fresh_label["Negative"]), n_fr_neu=rib(fresh_label["Neutral"]),
    n_sc=rib(N_SC),
    n_train=rib(N_TRAIN), n_test=rib(N_TEST),
    n_ftrain=rib(N_FTRAIN), n_ftest=rib(N_FTEST),
    n_gab=rib(N_GAB), n_scl=rib(N_SCL),
    acc=f3(test_map["accuracy"]), f1=f3(test_map["f1_macro"]),
    auc=f3(test_map["roc_auc_ovr"]),
    p_neg=f3(test_map["precision_Negative"]), r_neg=f3(test_map["recall_Negative"]),
    f_neg=f3(test_map["f1_Negative"]), s_neg=rib(test_map["support_Negative"]),
    p_neu=f3(test_map["precision_Neutral"]), r_neu=f3(test_map["recall_Neutral"]),
    f_neu=f3(test_map["f1_Neutral"]), s_neu=rib(test_map["support_Neutral"]),
    p_pos=f3(test_map["precision_Positive"]), r_pos=f3(test_map["recall_Positive"]),
    f_pos=f3(test_map["f1_Positive"]), s_pos=rib(test_map["support_Positive"]),
)
for m in MODELS:
    D[f"cv_{m}"] = f3(cv_map[m]["cv_f1_macro_mean"])
    D[f"sd_{m}"] = f3(cv_map[m]["cv_f1_macro_std"])
    D[f"ft_{m}"] = f2(cv_map[m]["fit_time_mean"])
    D[f"tu_{m}"] = f3(tun_map[m]["best_cv_f1_macro"])
    D[f"bp_{m}"] = fmt_params(tun_map[m]["best_params"])
for sk in ("baseline", "gabungan", "scale"):
    for ts in ("idsmsa-test", "fresh-test"):
        tag = f"{sk[:1]}_{'id' if ts.startswith('idsmsa') else 'fr'}"
        src = scale_rows if sk == "scale" else fresh_rows
        D[f"acc_{tag}"] = f3(sel(src, sk, ts, "accuracy"))
        D[f"f1_{tag}"] = f3(sel(src, sk, ts, "f1_macro"))
        D[f"auc_{tag}"] = f3(sel(src, sk, ts, "roc_auc_ovr"))


# ---------------------------------------------------------------- isi (satu sumber untuk PDF dan DOCX)
def p(t):
    return ("p", t.format(**D))


PENGANTAR = [
    "Puji syukur penulis panjatkan ke hadirat Tuhan Yang Maha Esa atas rahmat dan "
    "karunia Nya sehingga makalah berjudul \"" + JUDUL + "\" ini dapat diselesaikan "
    "dengan baik. Makalah ini disusun untuk memenuhi tugas proyek akhir mata kuliah "
    "Machine Learning pada " + PRODI + ", " + FAK + ", " + UNIV + ".",
    "Makalah ini membahas penerapan klasifikasi teks berbahasa Indonesia untuk "
    "menilai sentimen percakapan saham. Percobaan dilakukan pada dataset ID-SMSA "
    "sebanyak {n_id} cuitan berlabel serta {n_fr} headline pasar modal yang "
    "dikumpulkan dan dilabeli sendiri pada Desember 2026. Seluruh angka pada "
    "makalah ini dibaca langsung dari berkas hasil latih sehingga dapat dilacak "
    "ulang sampai ke baris datanya.",
    "Penulis menyadari makalah ini masih jauh dari sempurna, baik dari segi isi "
    "maupun penulisan. Oleh karena itu penulis terbuka terhadap kritik dan saran "
    "yang membangun. Penulis berharap makalah sederhana ini memberi manfaat bagi "
    "pembaca dan menjadi pijakan untuk penelitian berikutnya.",
]
PENGANTAR = [("p", t.format(**D)) for t in PENGANTAR]

BABS = [
    ("BAB I", "PENDAHULUAN", "bab1", [
        ("h2", "1.1", "Latar Belakang", "h11"),
        p("Pasar modal Indonesia tumbuh cepat dalam beberapa tahun terakhir dan "
          "bersamaan dengan itu percakapan tentang saham di media sosial semakin "
          "ramai. Cuitan tentang emiten, rumor aksi korporasi, sampai keluhan "
          "tentang sekuritas muncul setiap menit dan ikut membentuk persepsi "
          "publik terhadap suatu saham. Bagi investor ritel, membaca ratusan "
          "cuitan satu per satu sebelum mengambil keputusan jelas tidak praktis "
          "sehingga dibutuhkan cara otomatis untuk merangkum arah sentimen."),
        p("Analisis sentimen menjawab kebutuhan tersebut dengan mengklasifikasikan "
          "teks ke dalam kelas seperti positif, netral, atau negatif. Untuk teks "
          "berbahasa Inggris, tugas ini sudah mapan. Untuk teks saham berbahasa "
          "Indonesia, tantangannya lebih besar karena bahasanya campur aduk: "
          "singkatan emiten, istilah pasar seperti cuan dan anjlok, bahasa gaul, "
          "serta cuitan dwibahasa. Dataset ID-SMSA yang berisi {n_id} cuitan "
          "saham berlabel menjadi titik awal yang baik, tetapi cuitan media "
          "sosial berbeda gaya bahasanya dengan headline berita pasar modal "
          "yang lebih baku."),
        p("Penelitian pada makalah ini membandingkan empat algoritma klasik "
          "berbasis TF-IDF, yaitu Logistic Regression, Multinomial Naive Bayes, "
          "Random Forest, dan Gradient Boosting, dengan protokol validasi silang "
          "lima lipatan dan metrik utama F1-macro. Selain itu makalah ini menguji "
          "dua pertanyaan praktis. Pertama, apakah menambah {n_ftrain} headline "
          "fresh ke data latih memperbaiki hasil pada headline baru yang belum "
          "pernah dilihat model. Kedua, apakah menambah puluhan ribu teks umum "
          "di luar domain saham justru merusak model. Kedua pertanyaan ini "
          "penting karena model yang hanya bagus di atas kertas tetapi gagal "
          "pada data baru tidak ada gunanya."),
        p("Hasilnya menunjukkan Logistic Regression sebagai model terbaik dengan "
          "akurasi {acc}, F1-macro {f1}, dan ROC-AUC {auc} pada data uji ID-SMSA. "
          "Penambahan headline fresh menaikkan F1-macro pada headline baru dari "
          "{f1_b_fr} menjadi {f1_g_fr}, sedangkan penambahan data skala besar "
          "di luar domain justru menurunkan hasil. Temuan ini menegaskan bahwa "
          "kecocokan domain data lebih menentukan daripada sekadar jumlah data."),
        ("h2", "1.2", "Rumusan Masalah", "h12"),
        ("items", [
            "Algoritma klasik berbasis TF-IDF manakah yang mencapai F1-macro "
            "tertinggi untuk klasifikasi sentimen saham berbahasa Indonesia?".format(**D),
            "Seberapa besar pengaruh penambahan headline pasar modal ke data "
            "latih terhadap kemampuan generalisasi model pada headline baru?",
            "Apakah penambahan puluhan ribu teks umum di luar domain saham "
            "membantu atau justru merusak kinerja model?",
            "Kelemahan apa yang masih tersisa pada model terbaik, dilihat dari "
            "kesalahan per kelas dan token yang paling berpengaruh?",
        ]),
        ("h2", "1.3", "Tujuan", "h13"),
        ("items", [
            "Membandingkan Logistic Regression, Multinomial Naive Bayes, Random "
            "Forest, dan Gradient Boosting untuk sentimen saham Indonesia "
            "dengan protokol yang adil dan dapat direproduksi.",
            "Mengukur manfaat data latih tambahan berupa headline pasar modal "
            "pada data uji yang benar benar baru.",
            "Menguji batas pendekatan TF-IDF klasik melalui eksperimen skala "
            "besar serta mendokumentasikan kegagalannya secara jujur.",
        ]),
        ("h2", "1.4", "Manfaat", "h14"),
        p("Secara akademis, makalah ini memberi contoh lengkap alur kerja "
          "klasifikasi teks berbahasa Indonesia mulai dari eksplorasi data, "
          "validasi silang, penalaan hiperparameter, sampai evaluasi di luar "
          "domain. Secara praktis, model yang dihasilkan sudah dikemas menjadi "
          "aplikasi web sehingga investor ritel dan mahasiswa dapat mencoba "
          "langsung klasifikasi sentimen cuitan maupun headline. Secara umum, "
          "pembahasan tentang kegagalan uji skala besar diharapkan mencegah "
          "peneliti lain mengulang kesalahan yang sama."),
        ("h2", "1.5", "Batasan Masalah", "h15"),
        ("items", [
            "Teks yang dipakai hanya bahasa Indonesia dari ID-SMSA dan headline "
            "media nasional, bukan laporan keuangan atau prospektus.",
            "Kelas sentimen dibatasi pada tiga kelas: positif, netral, negatif.",
            "Model dibatasi pada empat algoritma klasik berbasis TF-IDF tanpa "
            "model deep learning atau transformer.",
            "Keluaran model adalah skor sentimen opini publik, bukan rekomendasi "
            "jual atau beli saham.",
        ]),
    ]),
    ("BAB II", "TINJAUAN PUSTAKA", "bab2", [
        ("h2", "2.1", "Analisis Sentimen Teks", "h21"),
        p("Analisis sentimen adalah cabang pengolahan bahasa alami yang bertujuan "
          "menentukan sikap atau opini yang terkandung dalam teks. Pada level "
          "dokumen, satu teks diberi satu label kelas. Tugas ini terlihat mudah "
          "bagi manusia tetapi sulit bagi mesin karena makna sering bergantung "
          "pada konteks, ironi, dan pengetahuan domain. Pada domain saham, "
          "kesulitan bertambah karena kata yang sama dapat bermakna berbeda: "
          "kata koreksi bernada negatif untuk pasar tetapi netral dalam bahasa "
          "sehari hari."),
        p("Pendekatan klasik menyelesaikan tugas ini dalam dua tahap: teks diubah "
          "menjadi vektor fitur numerik, lalu vektor tersebut diklasifikasikan "
          "oleh algoritma pembelajaran mesin. Pendekatan ini tetap relevan "
          "karena murah dihitung, mudah dijelaskan, dan sering kali cukup akurat "
          "untuk teks pendek seperti cuitan. Itulah alasan makalah ini memakai "
          "jalur klasik TF-IDF sebelum mempertimbangkan model yang lebih berat."),
        ("h2", "2.2", "TF-IDF", "h22"),
        p("TF-IDF atau Term Frequency Inverse Document Frequency adalah cara "
          "pembobotan kata yang mempertimbangkan dua hal sekaligus. Komponen TF "
          "mengukur seberapa sering sebuah kata muncul dalam satu dokumen, "
          "sedangkan komponen IDF menurunkan bobot kata yang muncul di hampir "
          "semua dokumen seperti kata dan atau yang. Hasilnya, kata yang sering "
          "muncul pada satu dokumen tetapi jarang di dokumen lain mendapat "
          "bobot tinggi karena dianggap paling membedakan dokumen tersebut."),
        p("Pada makalah ini TF-IDF dihitung untuk unigram dan bigram dengan "
          "pemotongan kata yang muncul kurang dari tiga kali serta penskalaan "
          "sublinear pada TF. Artinya kemunculan kata ke sepuluh tidak diberi "
          "bobot sepuluh kali lipat melainkan diredam secara logaritmik. "
          "Konfigurasi ini standar untuk teks pendek karena menekan derau dari "
          "pengulangan kata tanpa menghilangkan sinyal frasa seperti saham BCA "
          "atau gagal bayar."),
        ("h2", "2.3", "Logistic Regression", "h23"),
        p("Logistic Regression adalah model linear yang memetakan kombinasi "
          "berbobot dari fitur ke peluang tiap kelas melalui fungsi softmax. "
          "Walaupun namanya mengandung kata regresi, model ini dipakai untuk "
          "klasifikasi. Keunggulannya pada teks berdimensi tinggi adalah "
          "ketahanan terhadap overfit lewat regularisasi serta koefisien yang "
          "dapat dibaca langsung sebagai penanda kata pendukung tiap kelas. "
          "Pada percobaan ini dipakai pembobot kelas balanced agar kelas "
          "minoritas tidak dikorbankan."),
        ("h2", "2.4", "Multinomial Naive Bayes", "h24"),
        p("Multinomial Naive Bayes adalah pengklasifikasi probabilistik yang "
          "mengasumsikan kemunculan tiap kata saling bebas bersyarat pada "
          "kelasnya. Asumsi bebas ini memang jarang benar secara bahasa, tetapi "
          "modelnya sangat cepat dilatih dan sering memberi garis dasar yang "
          "kuat untuk klasifikasi teks. Parameter pemulus alpha disetel pada "
          "percobaan ini karena alpha terlalu besar membuat model tumpul "
          "sedangkan alpha terlalu kecil membuat model kaku pada kata langka."),
        ("h2", "2.5", "Random Forest", "h25"),
        p("Random Forest adalah ansambel banyak pohon keputusan yang masing "
          "masing dilatih pada cuplikan data dan fitur yang berbeda lalu "
          "digabung lewat pemungutan suara. Cara ini menekan varians pohon "
          "tunggal yang mudah overfit. Kelemahannya pada fitur TF-IDF yang "
          "encer dan berdimensi ribuan adalah pohon menjadi dalam dan lambat "
          "sementara pemisahan tiap simpul hanya melihat sedikit fitur yang "
          "relevan, sehingga model linear sering menang pada data teks."),
        ("h2", "2.6", "Gradient Boosting", "h26"),
        p("Gradient Boosting membangun pohon secara berurutan dengan tiap pohon "
          "baru memperbaiki sisa kesalahan pohon sebelumnya. Model ini sangat "
          "kuat pada data tabular berfitur padat, tetapi pada teks encer ia "
          "cenderung lambat dan sensitif terhadap hiperparameter seperti laju "
          "belajar dan kedalaman pohon. Percobaan ini menyertakannya sebagai "
          "pembanding untuk memastikan model linear sederhana memang pilihan "
          "yang tepat dan bukan sekadar kalah saing karena pembandingnya lemah."),
        ("h2", "2.7", "Penelitian Terkait", "h27"),
        p("Dataset utama makalah ini berasal dari artikel data ID-SMSA oleh "
          "Hartanto dan kawan kawan yang diterbitkan pada Data in Brief tahun "
          "2025. Artikel tersebut melepas {n_id} cuitan saham Indonesia berlabel "
          "positif, netral, dan negatif beserta terjemahan Inggrisnya. Dataset "
          "ini dipilih karena spesifik pada domain saham Indonesia, sedangkan "
          "kebanyakan dataset sentimen Indonesia bersifat umum seperti ulasan "
          "produk dan film. Komposisi kelasnya tidak seimbang karena kelas "
          "positif sebanyak {n_pos} jauh melebihi kelas negatif {n_neg} dan "
          "netral {n_neu}.".format(**D)),
        p("Untuk eksperimen skala besar dipakai korpus SmSA dari benchmark "
          "IndoNLU yang berisi puluhan ribu ulasan umum berbahasa Indonesia. "
          "Korpus ini sengaja dipilih dari luar domain saham untuk menguji "
          "hipotesis bahwa data besar yang tidak cocok domainnya dapat merusak "
          "model. Sepanjang penelusuran penulis, belum ada proyek ujung ke ujung "
          "yang memakai ID-SMSA lengkap dengan evaluasi di luar domain dan "
          "aplikasi demo, sehingga celah inilah yang diisi oleh makalah ini."),
    ]),
    ("BAB III", "METODOLOGI", "bab3", [
        ("h2", "3.1", "Data", "h31"),
        p("Penelitian ini memakai tiga sumber data. Pertama, dataset ID-SMSA "
          "sebanyak {n_id} cuitan dengan label positif {n_pos}, negatif {n_neg}, "
          "dan netral {n_neu}. Cuitan sudah dinormalisasi sebagian oleh penyusun "
          "dataset: tautan diganti URL, tagar diganti HASHTAG, dan sebutan akun "
          "diganti USERNAME. Kedua, {n_fr} headline pasar modal dari umpan RSS "
          "publik Detik Finance, CNBC Indonesia, dan Antara yang dikumpulkan "
          "pada Desember 2026 dan dilabeli manual mengikuti panduan pelabelan "
          "tertulis dengan komposisi positif {n_fr_pos}, netral {n_fr_neu}, dan "
          "negatif {n_fr_neg}. Ketiga, {n_sc} teks umum dari korpus SmSA IndoNLU "
          "yang hanya dipakai pada skenario skala besar.".format(**D)),
        ("fig", "gbr_eda", "gambar/eda.png",
         "Gambar 1. Eksplorasi data ID-SMSA: distribusi kelas, sebaran panjang "
         "teks, dan token paling sering per kelas.", 140),
        p("Gambar 1 merangkum eksplorasi data. Distribusi kelas timpang ke arah "
          "positif sehingga metrik evaluasi harus tahan terhadap "
          "ketidakseimbangan. Panjang teks berpusat pada belasan kata dengan "
          "ekor sampai lima puluhan kata, khas cuitan. Token paling sering "
          "adalah kata saham beserta penanda URL, HASHTAG, dan USERNAME, "
          "sedangkan nama emiten seperti BBRI, BMRI, dan BYAN menandakan "
          "pembicaraan terkonsentrasi pada saham saham besar."),
        ("h2", "3.2", "Pembagian Data", "h32"),
        p("Data ID-SMSA dibagi 80:20 secara stratified dengan seed 42 sehingga "
          "diperoleh {n_train} teks latih dan {n_test} teks uji dengan proporsi "
          "kelas yang sama. Data fresh dibagi 70:30 secara stratified dengan "
          "seed yang sama sehingga diperoleh {n_ftrain} teks latih dan {n_ftest} "
          "teks uji. Bagian uji fresh tidak pernah dipakai untuk latih maupun "
          "pemilihan model pada skenario baseline, sehingga ia berfungsi sebagai "
          "uji generalisasi yang jujur. Seluruh pembagian memakai seed tetap "
          "agar dapat direproduksi persis.".format(**D)),
        ("h2", "3.3", "Pipeline Praproses dan Fitur", "h33"),
        p("Teks dimasukkan apa adanya ke dalam pipeline scikit-learn berisi "
          "TfidfVectorizer dan model klasifikasi. Vektorisasi memakai huruf "
          "kecil semua, unigram dan bigram, frekuensi dokumen minimum tiga, "
          "dan TF sublinear. Penanda URL, HASHTAG, dan USERNAME sengaja "
          "dipertahankan karena frekuensinya berbeda antar kelas dan terbukti "
          "membantu. Tidak dipakai stemming, stopword removal, atau kamus "
          "khusus agar hasilnya menjadi garis dasar yang murni: perbaikan apa "
          "pun di masa depan dapat diukur terhadap titik awal yang sederhana "
          "dan terdokumentasi."),
        ("h2", "3.4", "Model dan Validasi Silang", "h34"),
        p("Empat model dibandingkan: Logistic Regression, Multinomial Naive "
          "Bayes, Random Forest, dan Gradient Boosting. Logistic Regression "
          "dan Random Forest memakai pembobot kelas balanced untuk "
          "mengimbangi dominasi kelas positif. Setiap model dinilai dengan "
          "validasi silang lima lipatan berstrata di atas data latih dengan "
          "metrik utama F1-macro, yaitu rata rata F1 ketiga kelas yang memberi "
          "bobot setara pada kelas minoritas. Waktu latih tiap lipatan juga "
          "dicatat sebagai bahan pertimbangan efisiensi."),
        ("h2", "3.5", "Penalaan Hiperparameter", "h35"),
        p("Penalaan memakai pencarian grid untuk Naive Bayes atas alpha 0,1, "
          "0,5, dan 1,0 serta untuk Logistic Regression atas alpha 0,1, 1, dan "
          "10. Random Forest dan Gradient Boosting yang ruang parameternya "
          "lebih besar disetel dengan pencarian acak delapan iterasi memakai "
          "lipatan dan metrik yang sama. Prosedur ini adil karena setiap model "
          "mendapat kesempatan disetel sebelum dibandingkan, bukan hanya "
          "dibandingkan pada setelan bawaan pabrik."),
        ("h2", "3.6", "Aturan Keputusan", "h36"),
        p("Keputusan kelas diambil dengan aturan argmax atas peluang keluaran "
          "model tanpa ambang batas khusus. Artinya teks diklasifikasikan ke "
          "kelas dengan peluang tertinggi apa pun nilainya. Pilihan ini paling "
          "sederhana dan cocok untuk perbandingan model. Sebagai pelengkap, "
          "dilaporkan pula ROC-AUC one-vs-rest makro yang mengukur kualitas "
          "peringkat peluang tanpa bergantung pada satu ambang tertentu."),
        ("h2", "3.7", "Skenario Percobaan", "h37"),
        p("Tiga skenario latih dibandingkan. Skenario baseline hanya memakai "
          "{n_train} teks latih ID-SMSA. Skenario gabungan memakai {n_gab} teks "
          "yaitu latih ID-SMSA ditambah {n_ftrain} latih fresh. Skenario skala "
          "memakai {n_scl} teks yaitu gabungan ditambah seluruh korpus umum. "
          "Setiap skenario diuji pada dua perangkat uji: uji ID-SMSA dan uji "
          "fresh. Model produksi dipilih dari skenario dengan F1-macro tertinggi "
          "pada uji fresh karena kemampuan pada data baru adalah tujuan utama, "
          "bukan sekadar nilai tertinggi pada data sejenis latih.".format(**D)),
        ("h2", "3.8", "Perangkat dan Reproduksibilitas", "h38"),
        p("Seluruh percobaan ditulis dengan Python memakai scikit-learn untuk "
          "pemodelan dan Streamlit untuk aplikasi demo klasifikasi. Seed acak "
          "ditetapkan 42 pada semua titik yang memakai keacakan. Data, panduan "
          "pelabelan, berkas hasil, dan model tersimpan dalam satu repositori "
          "sehingga setiap angka pada makalah ini dapat dilacak sampai ke "
          "berkas CSV sumbernya."),
    ]),
    ("BAB IV", "HASIL DAN PEMBAHASAN", "bab4", [
        ("h2", "4.1", "Validasi Silang Skenario Baseline", "h41"),
        p("Tabel 1 menyajikan F1-macro validasi silang lima lipatan pada "
          "skenario baseline. Logistic Regression memimpin dengan {cv_LogisticRegression} "
          "diikuti Random Forest {cv_RandomForest}, Gradient Boosting "
          "{cv_GradientBoosting}, dan Naive Bayes {cv_MultinomialNB}. Simpangan "
          "baku yang kecil pada semua model menunjukkan hasilnya stabil antar "
          "lipatan. Dari sisi kecepatan, Naive Bayes tercepat dengan {ft_MultinomialNB} "
          "detik per lipatan sedangkan Gradient Boosting terlambat dengan "
          "{ft_GradientBoosting} detik, hampir dua puluh kali lipat waktu Logistic "
          "Regression. Kombinasi akurasi tertinggi dan waktu latih yang ringan "
          "menjadikan Logistic Regression kandidat terkuat sejak awal.".format(**D)),
        ("table", "tbl_cv", "Tabel 1",
         "Hasil validasi silang 5 lipatan skenario baseline.",
         ["Model", "F1-macro", "Simpangan baku", "Waktu latih (detik)"],
         [[DISP[m], D[f"cv_{m}"], D[f"sd_{m}"], D[f"ft_{m}"]] for m in MODELS]),
        ("h2", "4.2", "Hasil Penalaan Hiperparameter", "h42"),
        p("Tabel 2 menunjukkan parameter terbaik tiap model. Naive Bayes naik "
          "paling besar dari {cv_MultinomialNB} menjadi {tu_MultinomialNB} "
          "dengan alpha 0,1 yang membuktikan setelan bawaan terlalu memuluskan "
          "distribusi kata. Gradient Boosting naik dari {cv_GradientBoosting} "
          "menjadi {tu_GradientBoosting}. Logistic Regression tetap pada "
          "{tu_LogisticRegression} yang berarti setelan awalnya memang sudah "
          "tepat, sedangkan Random Forest sedikit turun ke {tu_RandomForest} "
          "yang wajar karena pencarian acak tidak menjamin perbaikan. Urutan "
          "pemenang tidak berubah: Logistic Regression tetap terbaik setelah "
          "semua model disetel.".format(**D)),
        ("table", "tbl_tuning", "Tabel 2",
         "Parameter terbaik dan F1-macro validasi silang tiap model.",
         ["Model", "Parameter terbaik", "F1-macro"],
         [[DISP[m], D[f"bp_{m}"], D[f"tu_{m}"]] for m in MODELS]),
        ("fig", "gbr_model", "gambar/perbandingan_model.png",
         "Gambar 2. Perbandingan F1-macro validasi silang sebelum dan sesudah "
         "penalaan untuk keempat model.", 125),
        p("Gambar 2 memvisualkan perbandingan sebelum dan sesudah penalaan. "
          "Batang Naive Bayes menunjukkan lompatan terbesar dan menegaskan "
          "bahwa model sederhana pun layak disetel sebelum disimpulkan. Namun "
          "kesimpulannya jelas: tidak ada model yang menyalip Logistic "
          "Regression sehingga model inilah yang dibawa ke evaluasi uji."),
        ("h2", "4.3", "Evaluasi pada Data Uji ID-SMSA", "h43"),
        p("Tabel 3 adalah evaluasi satu kali model gabungan terbaik pada {n_test} "
          "data uji ID-SMSA: akurasi {acc}, F1-macro {f1}, dan ROC-AUC one-vs-rest "
          "{auc}. Tabel 4 merinci hasil per kelas. Kelas positif paling mudah "
          "dengan F1 {f_pos} karena jumlah contohnya paling banyak. Kelas "
          "negatif mencapai F1 {f_neg} dan kelas netral paling sulit dengan F1 "
          "{f_neu}. Pola ini masuk akal: teks netral seperti pengumuman promo "
          "sering memakai kata kata yang juga muncul pada teks positif.".format(**D)),
        ("table", "tbl_test", "Tabel 3",
         "Metrik model gabungan terbaik pada data uji ID-SMSA.",
         ["Metrik", "Nilai"],
         [["Akurasi", D["acc"]], ["F1-macro", D["f1"]],
          ["ROC-AUC one-vs-rest", D["auc"]]]),
        ("table", "tbl_kelas", "Tabel 4",
         "Presisi, recall, F1, dan dukungan tiap kelas pada data uji ID-SMSA.",
         ["Kelas", "Presisi", "Recall", "F1", "Dukungan"],
         [["Negatif", D["p_neg"], D["r_neg"], D["f_neg"], D["s_neg"]],
          ["Netral", D["p_neu"], D["r_neu"], D["f_neu"], D["s_neu"]],
          ["Positif", D["p_pos"], D["r_pos"], D["f_pos"], D["s_pos"]]]),
        ("fig", "gbr_cm", "gambar/confusion_matrix.png",
         "Gambar 3. Matriks kebingungan model terbaik pada data uji ID-SMSA.",
         120),
        ("fig", "gbr_roc", "gambar/kurva_roc_ovr.png",
         "Gambar 4. Kurva ROC one-vs-rest tiap kelas pada data uji ID-SMSA.",
         125),
        p("Gambar 3 memperlihatkan kesalahan terbesar terjadi antara kelas "
          "netral dan positif yang saling tertukar. Gambar 4 menunjukkan kurva "
          "ROC ketiga kelas jauh di atas garis diagonal dengan nilai AUC makro "
          "{auc}, artinya peringkat peluang model dapat diandalkan walaupun "
          "keputusan argmax masih salah pada sekitar seperempat data.".format(**D)),
        ("h2", "4.4", "Generalisasi ke Headline Fresh", "h44"),
        p("Tabel 5 adalah inti makalah ini. Pada uji ID-SMSA, skenario gabungan "
          "sedikit di bawah baseline dengan F1 {f1_g_id} berbanding {f1_b_id} "
          "karena kapasitas model terbagi untuk dua gaya bahasa. Namun pada uji "
          "fresh yang benar benar baru, gabungan menang jelas dengan F1 {f1_g_fr} "
          "berbanding {f1_b_fr} dan AUC {auc_g_fr} berbanding {auc_b_fr}. "
          "Karena kriteria pemilihan model adalah F1 pada uji fresh, skenario "
          "gabungan ditetapkan sebagai model produksi.".format(**D)),
        ("table", "tbl_fresh", "Tabel 5",
         "Perbandingan skenario baseline dan gabungan pada dua perangkat uji.",
         ["Skenario", "Perangkat uji", "Akurasi", "F1-macro", "ROC-AUC"],
         [["Baseline", "Uji ID-SMSA", D["acc_b_id"], D["f1_b_id"], D["auc_b_id"]],
          ["Baseline", "Uji fresh", D["acc_b_fr"], D["f1_b_fr"], D["auc_b_fr"]],
          ["Gabungan", "Uji ID-SMSA", D["acc_g_id"], D["f1_g_id"], D["auc_g_id"]],
          ["Gabungan", "Uji fresh", D["acc_g_fr"], D["f1_g_fr"], D["auc_g_fr"]]]),
        ("fig", "gbr_fresh", "gambar/perbandingan_fresh.png",
         "Gambar 5. F1-macro skenario baseline dan gabungan pada tiap perangkat "
         "uji. Kriteria pemenang adalah uji fresh.", 125),
        p("Gambar 5 menegaskan pola yang sehat: sedikit berkorban pada data "
          "sejenis latih demi keuntungan besar pada data baru. Perlu dicatat "
          "secara jujur bahwa F1 {f1_g_fr} pada headline fresh masih jauh dari "
          "sempurna. Artinya hampir separuh headline baru masih salah "
          "diklasifikasikan sehingga keluaran model harus diperlakukan sebagai "
          "sinyal kasar, bukan vonis.".format(**D)),
        ("h2", "4.5", "Uji Skala Tiga Puluh Lima Ribu Data", "h45"),
        p("Tabel 6 menambahkan skenario skala dengan {n_scl} teks latih. "
          "Hasilnya mengecewakan secara informatif: F1 pada uji ID-SMSA turun "
          "ke {f1_s_id} dan pada uji fresh hanya {f1_s_fr}, keduanya di bawah "
          "skenario gabungan. Penambahan puluhan ribu teks umum tidak membantu "
          "sama sekali. Penyebabnya adalah ketidaksesuaian domain: ulasan umum "
          "memakai kata sifat seperti enak dan bagus yang jarang muncul pada "
          "teks saham, sehingga model justru mempelajari pola yang salah "
          "kaprah. Eksperimen ini memang dirancang untuk gagal dan "
          "kegagalannya menjadi bukti empiris bahwa kualitas dan kecocokan "
          "domain mengalahkan kuantitas.".format(**D)),
        ("table", "tbl_scale", "Tabel 6",
         "Perbandingan tiga skenario pada dua perangkat uji.",
         ["Skenario", "Latih", "Perangkat uji", "Akurasi", "F1-macro", "ROC-AUC"],
         [["Baseline", D["n_train"], "Uji ID-SMSA", D["acc_b_id"], D["f1_b_id"], D["auc_b_id"]],
          ["Baseline", D["n_train"], "Uji fresh", D["acc_b_fr"], D["f1_b_fr"], D["auc_b_fr"]],
          ["Gabungan", D["n_gab"], "Uji ID-SMSA", D["acc_g_id"], D["f1_g_id"], D["auc_g_id"]],
          ["Gabungan", D["n_gab"], "Uji fresh", D["acc_g_fr"], D["f1_g_fr"], D["auc_g_fr"]],
          ["Skala", D["n_scl"], "Uji ID-SMSA", D["acc_s_id"], D["f1_s_id"], D["auc_s_id"]],
          ["Skala", D["n_scl"], "Uji fresh", D["acc_s_fr"], D["f1_s_fr"], D["auc_s_fr"]]]),
        ("h2", "4.6", "Pembahasan", "h46"),
        ("fig", "gbr_token", "gambar/top_token.png",
         "Gambar 6. Sepuluh token berkoefisien terbesar tiap kelas pada model "
         "Logistic Regression.", 140),
        p("Gambar 6 membuka kotak hitam model lewat koefisien tiap kelas. Kelas "
          "negatif ditandai kata pasar yang tajam seperti melemah, turun, "
          "anjlok, koreksi, dan asing. Kelas positif ditandai menguat, naik, "
          "borong, cuan, dan dividen. Pola ini meyakinkan karena sesuai dengan "
          "nalar pelaku pasar. Kelas netral ditandai kata tanya dan kata ganti "
          "seperti untuk, apakah, soal, berapa, dan atau yang menandakan "
          "kalimat tanya atau pengumuman, bukan opini."),
        p("Namun gambar yang sama menyingkap bias. Nama emiten seperti BMRI, "
          "BBRI, dan BCA muncul sebagai penanda positif sehingga teks tentang "
          "emiten tersebut cenderung diprediksi positif apa pun isinya. Ini "
          "adalah artefak data latih yang didominasi pujian untuk bank bank "
          "besar, bukan pengetahuan ekonomi yang benar. Selain itu kata saham "
          "sendiri menjadi penanda positif terkuat yang berarti model belajar "
          "bahwa sekadar membahas saham itu kabar baik. Kedua bias ini menjelaskan "
          "mengapa kelas netral paling sering salah dan menjadi pekerjaan "
          "rumah utama: penyeimbangan contoh per emiten serta pemisahan nama "
          "entitas dari fitur sentimen."),
    ]),
    ("BAB V", "PENUTUP", "bab5", [
        ("h2", "5.1", "Kesimpulan", "h51"),
        ("items", [
            "Logistic Regression berbasis TF-IDF adalah model terbaik dengan "
            "F1-macro validasi silang {cv_LogisticRegression} serta akurasi {acc}, "
            "F1-macro {f1}, dan ROC-AUC {auc} pada data uji ID-SMSA.".format(**D),
            "Penambahan {n_ftrain} headline pasar modal ke data latih menaikkan "
            "F1-macro pada headline baru dari {f1_b_fr} menjadi {f1_g_fr} "
            "dengan sedikit penurunan pada uji ID-SMSA.".format(**D),
            "Penambahan puluhan ribu teks umum di luar domain menurunkan hasil "
            "pada kedua perangkat uji sehingga skenario skala dinyatakan gagal "
            "dan tidak dipakai.",
            "Kelemahan utama model adalah bias positif: nama emiten besar dan "
            "kata saham dipelajari sebagai penanda positif sehingga kelas "
            "netral paling sering salah diklasifikasikan.",
        ]),
        ("h2", "5.2", "Saran", "h52"),
        ("items", [
            "Menambah data latih headline terutama untuk kelas netral dan "
            "negatif agar bias positif berkurang.",
            "Mengganti atau melengkapi TF-IDF dengan representasi yang memahami "
            "konteks seperti IndoBERT untuk menangani ironi dan singkatan pasar.",
            "Menambahkan fitur tingkat entitas agar sentimen dihitung per "
            "emiten, bukan per dokumen, untuk teks yang menyebut banyak saham.",
            "Memasang ambang kepercayaan pada aplikasi sehingga prediksi ragu "
            "ragu ditandai untuk pemeriksaan manual.",
        ]),
    ]),
]

REFS = [
    "Hartanto, J., Liundi, T., Sutoyo, R., dan Andangsari, E. W. (2025). "
    "ID-SMSA: Indonesian stock market dataset for sentiment analysis. "
    "Data in Brief, 60, 111571. https://doi.org/" + DOI,
    "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., "
    "Grisel, O., dkk. (2011). Scikit-learn: Machine learning in Python. "
    "Journal of Machine Learning Research, 12, 2825-2830. "
    "https://scikit-learn.org",
    "Sparck Jones, K. (1972). A statistical interpretation of term specificity "
    "and its application in retrieval. Journal of Documentation, 28(1), 11-21.",
    "Streamlit Inc. (2024). Streamlit documentation. https://docs.streamlit.io",
    "Wilie, B., Vincentio, K., Winata, G. I., Cahyawijaya, S., Li, X., Lim, Z. "
    "Y., dkk. (2020). IndoNLU: Benchmark and resources for evaluating Indonesian "
    "natural language understanding. Proceedings of AACL-IJCNLP, 843-857.",
]

TOC_FRONT = [("LEMBAR PENGESAHAN", "pengesahan", 0), ("KATA PENGANTAR", "pengantar", 0),
             ("DAFTAR ISI", "toc", 0), ("DAFTAR GAMBAR", "daftargambar", 0),
             ("DAFTAR TABEL", "daftartabel", 0)]
TOC_BACK = [("DAFTAR PUSTAKA", "pustaka", 0),
            ("LAMPIRAN A. TAUTAN PROYEK DAN DATA", "lampiran", 0)]

TAUTAN = [
    ("Kode sumber dan data", "https://github.com/rizuku-v2/senti-saham"),
    ("Aplikasi demo", "https://senti-saham.streamlit.app/"),
    ("Dataset ID-SMSA", "https://github.com/rhiosutoyo/ID-SMSA-Indonesian-stock-market-dataset-for-sentiment-analysis"),
    ("Artikel data ID-SMSA", "https://doi.org/10.1016/j.dib.2025.111571"),
    ("Dataset IndoNLU SmSA", "https://github.com/indobenchmark/indonlu/tree/master/dataset/smsa_doc-sentiment-prosa"),
    ("Dataset id-review-gen", "https://huggingface.co/datasets/jakartaresearch/id-review-gen"),
    ("RSS Detik Finance", "https://finance.detik.com/rss"),
    ("RSS market CNBC Indonesia", "https://www.cnbcindonesia.com/market/rss"),
    ("RSS ekonomi Antara", "https://www.antaranews.com/rss/ekonomi"),
]


def toc_entries():
    out = list(TOC_FRONT)
    for bab, judul, key, isi in BABS:
        out.append((f"{bab} {judul.title()}", key, 0))
        for b in isi:
            if b[0] == "h2":
                out.append((f"{b[1]} {b[2]}", b[3], 1))
    out.extend(TOC_BACK)
    return out


def fig_entries():
    out = []
    for _, _, _, isi in BABS:
        for b in isi:
            if b[0] == "fig":
                out.append((b[3].replace("  ", " "), b[1]))
    return out


def tab_entries():
    out = []
    for _, _, _, isi in BABS:
        for b in isi:
            if b[0] == "table":
                out.append((f"{b[2]}. {b[3]}", b[1]))
    return out


# ---------------------------------------------------------------- logo
def logo_putih():
    im = __import__("PIL.Image", fromlist=["Image"]).open(GAMBAR / "logo_unindra.png")
    im = im.convert("RGBA")
    bg = __import__("PIL.Image", fromlist=["Image"]).new("RGB", im.size, "white")
    bg.paste(im, mask=im.split()[3])
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    bg.save(tmp.name)
    tmp.close()
    return tmp.name


def ukuran_gambar(path):
    Image = __import__("PIL.Image", fromlist=["Image"])
    with Image.open(path) as im:
        return im.size


def romawi(n):
    tabel = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in tabel:
        while n >= v:
            out += s
            n -= v
    return out


# ---------------------------------------------------------------- PDF
from fpdf import FPDF

LH = 8.5  # spasi ganda untuk 12pt
LS = 6.0  # spasi tunggal


class PDF(FPDF):
    def __init__(self):
        super().__init__("P", "mm", "A4")
        self.set_margins(40, 30, 30)
        self.set_auto_page_break(True, 30)
        self.rec = {}
        self.body_start = 10 ** 9

    def mark(self, key):
        self.rec[key] = self.page_no()

    def multi_cell(self, *args, **kwargs):
        kwargs.setdefault("new_x", "LMARGIN")
        kwargs.setdefault("new_y", "NEXT")
        return super().multi_cell(*args, **kwargs)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-20)
        self.set_font("Times", "", 12)
        n = self.page_no()
        txt = romawi(n - 1) if n < self.body_start else str(n - self.body_start + 1)
        self.cell(0, 10, txt, align="C")

    def bab(self, bab, judul, key):
        self.add_page()
        self.mark(key)
        self.set_font("Times", "B", 12)
        self.cell(0, LH, bab, align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, LH, judul, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def front_head(self, judul, key):
        self.add_page()
        self.mark(key)
        self.set_font("Times", "B", 12)
        self.cell(0, LH, judul, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def h2(self, nomor, judul, key):
        if self.get_y() > 240:
            self.add_page()
        self.mark(key)
        self.set_font("Times", "B", 12)
        self.multi_cell(0, LH, f"{nomor} {judul}", align="L")
        self.ln(2)

    def para(self, teks):
        self.set_font("Times", "", 12)
        self.multi_cell(0, LH, teks, align="J")
        self.ln(2)

    def items(self, daftar):
        self.set_font("Times", "", 12)
        for i, t in enumerate(daftar, 1):
            x0 = self.get_x()
            self.set_x(x0 + 10)
            self.multi_cell(0, LH, f"{i}. {t}", align="J")
            self.ln(1)

    def _lebar_kolom(self, n):
        pw = self.w - self.l_margin - self.r_margin
        if n == 2:
            f = [0.45, 0.55]
        elif n == 3:
            f = [0.30, 0.45, 0.25]
        elif n == 4:
            f = [0.28, 0.24, 0.24, 0.24]
        elif n == 5:
            f = [0.20, 0.26, 0.17, 0.17, 0.20]
        else:
            f = [0.17, 0.12, 0.21, 0.15, 0.15, 0.20][:n]
            s = sum(f)
            f = [x / s for x in f]
        return [pw * x for x in f]

    def _tinggi_baris(self, widths, row, h, size, bold):
        self.set_font("Times", "B" if bold else "", size)
        n = 1
        for i, c in enumerate(row):
            garis = self.multi_cell(widths[i], h, str(c), dry_run=True,
                                    output="LINES")
            n = max(n, len(garis))
        return h * n

    def _baris(self, widths, row, h, rh, size, bold, fill):
        self.set_font("Times", "B" if bold else "", size)
        y0 = self.get_y()
        xs = [self.l_margin + sum(widths[:i]) for i in range(len(row))]
        if fill:
            self.set_fill_color(225, 225, 225)
            for i in range(len(row)):
                self.rect(xs[i], y0, widths[i], rh, style="F")
        for i, c in enumerate(row):
            self.set_xy(xs[i], y0)
            self.multi_cell(widths[i], h, str(c), border=0,
                            align="C" if (i or bold) else "L")
        for i in range(len(row)):
            self.rect(xs[i], y0, widths[i], rh, style="D")
        self.set_xy(self.l_margin, y0 + rh)

    def tabel(self, key, label, judul, head, rows):
        n = len(head)
        widths = self._lebar_kolom(n)
        h = 7
        hs = 12 if n <= 4 else 11
        bs = 12 if n <= 4 else 11
        rh_head = self._tinggi_baris(widths, head, h, hs, True)
        rh_rows = [self._tinggi_baris(widths, r, h, bs, False) for r in rows]
        need = rh_head + sum(rh_rows) + 20
        if self.get_y() + need > self.h - self.b_margin:
            self.add_page()
        self.mark(key)
        self.set_font("Times", "B", 12)
        self.multi_cell(0, LS, f"{label}. {judul}", align="C")
        self.ln(2)
        self._baris(widths, head, h, rh_head, hs, True, True)
        for r, rh in zip(rows, rh_rows):
            if self.get_y() + rh > self.h - self.b_margin:
                self.add_page()
            self._baris(widths, r, h, rh, bs, False, False)
        self.ln(6)

    def gambar(self, key, rel, caption, lebar):
        path = BASE / rel
        iw, ih = ukuran_gambar(path)
        h = lebar * ih / iw
        if self.get_y() + h + 24 > self.h - self.b_margin:
            self.add_page()
        self.mark(key)
        x = (self.w - lebar) / 2
        self.image(str(path), x=x, y=self.get_y(), w=lebar)
        self.set_y(self.get_y() + h + 2)
        self.set_font("Times", "", 12)
        self.multi_cell(0, LS, caption.replace("  ", " "), align="C")
        self.ln(6)

    def tautan(self, label, url):
        self.set_font("Times", "", 12)
        self.set_text_color(0, 0, 0)
        self.write(LH, f"{label}: ")
        self.set_text_color(0, 0, 180)
        self.set_font("Times", "U", 12)
        self.write(LH, url, link=url)
        self.set_text_color(0, 0, 0)
        self.ln(LH + 4)

    def baris_daftar(self, teks, halaman, indent, h=LS):
        self.set_font("Times", "", 12)
        num_w = 14
        x0 = self.l_margin + indent
        avail = self.w - self.l_margin - self.r_margin - indent - num_w
        t = " ".join(teks.split())
        while self.get_string_width(t) > avail and len(t) > 4:
            t = t[:-1]
        dots = "." * max(3, int((avail - self.get_string_width(t))
                                / self.get_string_width(".") + 0.5) - 2)
        self.set_x(x0)
        self.cell(avail, h, f"{t} {dots}", align="L")
        self.cell(num_w, h, halaman, align="R")
        self.ln()


def render_pdf(logo_path, pages):
    pdf = PDF()
    pdf.set_title(JUDUL)
    pdf.set_author(f"{NAMA} ({NIM})")
    if pages:
        pdf.body_start = pages["__body__"]

    def pgnum(key):
        if not pages:
            return ""
        n = pages[key]
        return romawi(n - 1) if n < pages["__body__"] else str(n - pages["__body__"] + 1)

    # sampul
    pdf.add_page()
    pdf.set_font("Times", "B", 14)
    pdf.multi_cell(0, 8, JUDUL.upper(), align="C")
    pdf.ln(4)
    pdf.set_font("Times", "", 12)
    pdf.multi_cell(0, LH, "Makalah ini disusun untuk memenuhi tugas proyek akhir "
                          "mata kuliah Machine Learning", align="C")
    pdf.ln(4)
    iw, ih = ukuran_gambar(logo_path)
    w = 38
    pdf.image(logo_path, x=(210 - w) / 2, y=pdf.get_y(), w=w)
    pdf.set_y(pdf.get_y() + w * ih / iw + 8)
    pdf.multi_cell(0, LH, f"Oleh:\n{NAMA}\nNIM {NIM}", align="C")
    pdf.ln(6)
    pdf.set_font("Times", "B", 12)
    pdf.multi_cell(0, LH, f"{PRODI.upper()}\n{FAK.upper()}\n{UNIV.upper()}\n"
                          f"{KOTA.upper()}\n{BULAN_TAHUN.upper()}", align="C")

    # pengesahan
    pdf.front_head("LEMBAR PENGESAHAN", "pengesahan")
    pdf.set_font("Times", "", 12)
    for baris in [f"Judul: {JUDUL}", f"Nama: {NAMA}", f"NIM: {NIM}",
                  f"Program Studi: {PRODI}, {FAK}",
                  f"Institusi: {UNIV}"]:
        pdf.multi_cell(0, LH, baris, align="L")
    pdf.ln(2)
    pdf.multi_cell(0, LH, "Makalah ini telah diperiksa dan disetujui.", align="L")
    pdf.ln(4)
    pdf.multi_cell(0, LH, f"{KOTA}, {BULAN_TAHUN}\nMenyetujui,\nDosen Pembimbing\n\n\n\n"
                          f"{DOSEN}", align="L")
    pdf.ln(2)
    pdf.multi_cell(0, LH, f"Penulis\n\n\n\n{NAMA}\nNIM {NIM}", align="L")

    # pengantar
    pdf.front_head("KATA PENGANTAR", "pengantar")
    for _, t in PENGANTAR:
        pdf.para(t)
    pdf.ln(2)
    pdf.set_font("Times", "", 12)
    pdf.multi_cell(0, LH, f"{KOTA}, {BULAN_TAHUN}\n\nPenulis\n\n{NAMA}", align="R")

    # daftar isi
    pdf.front_head("DAFTAR ISI", "toc")
    for teks, key, lv in toc_entries():
        pdf.baris_daftar(teks, pgnum(key), lv * 10, 5.5)
    pdf.front_head("DAFTAR GAMBAR", "daftargambar")
    for teks, key in fig_entries():
        pdf.baris_daftar(teks, pgnum(key), 0)
    pdf.front_head("DAFTAR TABEL", "daftartabel")
    for teks, key in tab_entries():
        pdf.baris_daftar(teks, pgnum(key), 0)

    # bab
    for bab, judul, key, isi in BABS:
        pdf.bab(bab, judul, key)
        for b in isi:
            if b[0] == "h2":
                pdf.h2(b[1], b[2], b[3])
            elif b[0] == "p":
                pdf.para(b[1])
            elif b[0] == "items":
                pdf.items(b[1])
            elif b[0] == "table":
                pdf.tabel(b[1], b[2], b[3], b[4], b[5])
            elif b[0] == "fig":
                pdf.gambar(b[1], b[2], b[3].format(**D), b[4])

    # pustaka
    pdf.front_head("DAFTAR PUSTAKA", "pustaka")
    pdf.set_font("Times", "", 12)
    for r in REFS:
        pdf.multi_cell(0, LS, r, align="L")
        pdf.ln(4)

    # lampiran tautan
    pdf.front_head("LAMPIRAN A", "lampiran")
    pdf.set_font("Times", "B", 12)
    pdf.multi_cell(0, LH, "TAUTAN PROYEK DAN DATA", align="C")
    pdf.ln(2)
    pdf.para("Seluruh kode, data, dan hasil yang dibahas pada makalah ini "
             "tersedia publik pada tautan berikut (diakses 19 Desember 2026).")
    for label, url in TAUTAN:
        pdf.tautan(label, url)
    return pdf


# ---------------------------------------------------------------- DOCX
def render_docx(logo_path):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    doc = Document()
    for s in doc.sections:
        s.top_margin, s.bottom_margin = Cm(3), Cm(3)
        s.left_margin, s.right_margin = Cm(4), Cm(3)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 2.0
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.space_before = Pt(0)
    for hn in ("Heading 1", "Heading 2"):
        st = doc.styles[hn]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.font.bold = True
        st.font.color.rgb = None
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    # nomor halaman tengah bawah
    par = doc.sections[0].footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = par.add_run()
    for tag in ("begin", "end"):
        f = run._r.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): tag})
        run._r.append(f)
        if tag == "begin":
            ins = run._r.makeelement(qn("w:instrText"),
                                     {qn("xml:space"): "preserve"})
            ins.text = "PAGE"
            run._r.append(ins)

    def center(teks, bold=False, size=12, spacing=2.0, spasi_after=0):
        pr = doc.add_paragraph()
        pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pr.paragraph_format.line_spacing = spacing
        pr.paragraph_format.space_after = Pt(spasi_after)
        for i, baris in enumerate(teks.split("\n")):
            if i:
                pr.add_run().add_break()
            r = pr.add_run(baris)
            r.bold = bold
            r.font.size = Pt(size)
        return pr

    def isi(teks):
        pr = doc.add_paragraph(teks)
        pr.paragraph_format.space_after = Pt(6)
        return pr

    def h1(bab, judul):
        center(f"{bab}\n{judul}", bold=True)

    def h2(nomor, judul):
        pr = doc.add_paragraph()
        r = pr.add_run(f"{nomor} {judul}")
        r.bold = True

    def items(daftar):
        for i, t in enumerate(daftar, 1):
            isi(f"{i}. {t}")

    def tabel(label, judul, head, rows):
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.line_spacing = 1.0
        r = cap.add_run(f"{label}. {judul}")
        r.bold = True
        tb = doc.add_table(rows=1 + len(rows), cols=len(head))
        tb.style = "Table Grid"
        for j, h in enumerate(head):
            c = tb.cell(0, j)
            c.text = ""
            r = c.paragraphs[0].add_run(h)
            r.bold = True
            r.font.size = Pt(11)
        for i, row in enumerate(rows, 1):
            for j, v in enumerate(row):
                c = tb.cell(i, j)
                c.text = ""
                r = c.paragraphs[0].add_run(str(v))
                r.font.size = Pt(11)
        doc.add_paragraph()

    def gambar(rel, caption):
        pr = doc.add_paragraph()
        pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pr.paragraph_format.line_spacing = 1.0
        pr.add_run().add_picture(str(BASE / rel), width=Cm(12))
        cap = doc.add_paragraph(" ".join(caption.split()))
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.line_spacing = 1.0
        cap.paragraph_format.space_after = Pt(12)

    def ganti_halaman():
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # sampul
    center(JUDUL.upper(), bold=True, size=14)
    center("Makalah ini disusun untuk memenuhi tugas proyek akhir mata kuliah "
           "Machine Learning")
    pr = doc.add_paragraph()
    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr.add_run().add_picture(logo_path, width=Cm(4))
    center(f"Oleh:\n{NAMA}\nNIM {NIM}")
    center(f"{PRODI.upper()}\n{FAK.upper()}\n{UNIV.upper()}\n"
           f"{KOTA.upper()}\n{BULAN_TAHUN.upper()}", bold=True)
    ganti_halaman()

    # pengesahan
    center("LEMBAR PENGESAHAN", bold=True)
    for baris in [f"Judul: {JUDUL}", f"Nama: {NAMA}", f"NIM: {NIM}",
                  f"Program Studi: {PRODI}, {FAK}", f"Institusi: {UNIV}"]:
        isi(baris)
    isi("Makalah ini telah diperiksa dan disetujui.")
    isi(f"{KOTA}, {BULAN_TAHUN}\nMenyetujui,\nDosen Pembimbing\n\n\n{DOSEN}")
    isi(f"Penulis\n\n\n{NAMA}\nNIM {NIM}")
    ganti_halaman()

    # pengantar
    center("KATA PENGANTAR", bold=True)
    for _, t in PENGANTAR:
        isi(t)
    pr = doc.add_paragraph(f"{KOTA}, {BULAN_TAHUN}\n\nPenulis\n\n{NAMA}")
    pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    ganti_halaman()

    # daftar isi manual
    center("DAFTAR ISI", bold=True)
    for teks, _, lv in toc_entries():
        pr = doc.add_paragraph()
        pr.paragraph_format.line_spacing = 1.0
        pr.paragraph_format.space_after = Pt(2)
        r = pr.add_run(("        " if lv else "") + teks)
        r.font.size = Pt(12)
    note = doc.add_paragraph()
    r = note.add_run("Catatan: daftar isi manual tanpa nomor halaman. Pada "
                     "berkas PDF yang menyertai, daftar isi memuat nomor halaman.")
    r.italic = True
    ganti_halaman()

    center("DAFTAR GAMBAR", bold=True)
    for teks, _ in fig_entries():
        pr = doc.add_paragraph(" ".join(teks.split()))
        pr.paragraph_format.line_spacing = 1.0
        pr.paragraph_format.space_after = Pt(2)
    center("DAFTAR TABEL", bold=True)
    for teks, _ in tab_entries():
        pr = doc.add_paragraph(teks)
        pr.paragraph_format.line_spacing = 1.0
        pr.paragraph_format.space_after = Pt(2)
    ganti_halaman()

    for bab, judul, _, isi_bab in BABS:
        h1(bab, judul)
        for b in isi_bab:
            if b[0] == "h2":
                h2(b[1], b[2])
            elif b[0] == "p":
                isi(b[1])
            elif b[0] == "items":
                items(b[1])
            elif b[0] == "table":
                tabel(b[2], b[3], b[4], b[5])
            elif b[0] == "fig":
                gambar(b[2], b[3].format(**D))
        ganti_halaman()

    center("DAFTAR PUSTAKA", bold=True)
    for r in REFS:
        pr = doc.add_paragraph(r)
        pr.paragraph_format.line_spacing = 1.0
        pr.paragraph_format.space_after = Pt(8)

    def hyperlink(pr, url):
        part = pr.part
        r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        tag = part.element.makeelement(qn("w:hyperlink"), {qn("r:id"): r_id})
        run = pr.add_run()
        run.text = url
        run.font.color.rgb = None
        run.font.underline = True
        tag.append(run._r)
        pr._p.append(tag)
        return run

    ganti_halaman()
    center("LAMPIRAN A", bold=True)
    center("TAUTAN PROYEK DAN DATA", bold=True)
    isi("Seluruh kode, data, dan hasil yang dibahas pada makalah ini tersedia "
        "publik pada tautan berikut (diakses 19 Desember 2026).")
    for label, url in TAUTAN:
        pr = doc.add_paragraph()
        pr.paragraph_format.line_spacing = 1.0
        pr.paragraph_format.space_after = Pt(4)
        pr.add_run(f"{label}: ")
        hyperlink(pr, url)

    doc.save(DOCX_OUT)


# ---------------------------------------------------------------- main
if __name__ == "__main__":
    import os
    logo = logo_putih()
    try:
        draf = render_pdf(logo, None)
        pages = dict(draf.rec)
        pages["__body__"] = draf.rec["bab1"]
        pdf = render_pdf(logo, pages)
        pdf.output(PDF_OUT)
        print(f"PDF: {PDF_OUT.name} {pdf.pages_count} halaman")
        render_docx(logo)
        print(f"DOCX: {DOCX_OUT.name}")
        print("Angka kunci: acc {acc} F1 {f1} AUC {auc} | fresh {f1_b_fr} -> "
              "{f1_g_fr} | skala-fr {f1_s_fr}".format(**D))
    finally:
        os.unlink(logo)
