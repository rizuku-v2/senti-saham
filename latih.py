"""Klasifikasi sentimen saham Indonesia: ID-SMSA + data fresh.
Dua skenario: (a) BASELINE = IDSMSA-train saja; (b) GABUNGAN = IDSMSA-train + fresh-train.
Bukti manfaat: kedua skenario diuji di IDSMSA-test DAN fresh-test (hold-out 30%, seed 42).
Ship model = pemenang F1-macro di FRESH-TEST. Jalankan: python latih.py"""
import matplotlib
matplotlib.use("Agg")
import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score, roc_auc_score, roc_curve)
from sklearn.model_selection import (RandomizedSearchCV, StratifiedKFold, GridSearchCV,
                                     cross_validate, train_test_split)
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import label_binarize

BASE = Path(__file__).parent
CSV = BASE / "IDSMSA.csv"
FRESH = BASE / "data_fresh.csv"
GAMBAR = BASE / "gambar"
RANDOM_STATE = 42

TEKS, LABEL = "Sentence", "Sentiment"
FTEKS, FLABEL = "teks", "label"


def make_pipeline(model):
    return Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=3, sublinear_tf=True)),
        ("model", model),
    ])


def make_models():
    return {
        "MultinomialNB": MultinomialNB(),
        "LogisticRegression": LogisticRegression(class_weight="balanced", max_iter=1000,
                                                 random_state=RANDOM_STATE),
        "RandomForest": RandomForestClassifier(class_weight="balanced", random_state=RANDOM_STATE),
        "GradientBoosting": GradientBoostingClassifier(random_state=RANDOM_STATE),
    }


def make_searches():
    return {
        "MultinomialNB": GridSearchCV(make_pipeline(MultinomialNB()),
                                      {"model__alpha": [0.1, 0.5, 1.0]},
                                      cv=skf, scoring="f1_macro", n_jobs=-1),
        "LogisticRegression": GridSearchCV(
            make_pipeline(LogisticRegression(class_weight="balanced", max_iter=1000,
                                             random_state=RANDOM_STATE)),
            {"model__alpha": [0.1, 1, 10], "model__l1_ratio": [0]},
            cv=skf, scoring="f1_macro", n_jobs=-1),
        "RandomForest": RandomizedSearchCV(
            make_pipeline(RandomForestClassifier(class_weight="balanced", random_state=RANDOM_STATE)),
            {"model__n_estimators": [100, 200, 300], "model__max_depth": [None, 10, 20, 30],
             "model__min_samples_leaf": [1, 2, 4]},
            n_iter=8, cv=skf, scoring="f1_macro", random_state=RANDOM_STATE, n_jobs=-1),
        "GradientBoosting": RandomizedSearchCV(
            make_pipeline(GradientBoostingClassifier(random_state=RANDOM_STATE)),
            {"model__n_estimators": [100, 200], "model__learning_rate": [0.05, 0.1, 0.2],
             "model__max_depth": [3, 5, 7]},
            n_iter=8, cv=skf, scoring="f1_macro", random_state=RANDOM_STATE, n_jobs=-1),
    }


def eval_triplet(model, X, y, target_names):
    """(accuracy, F1-macro, ROC-AUC OvR makro) pada satu set uji."""
    pred = model.predict(X)
    acc = accuracy_score(y, pred)
    f1m = f1_score(y, pred, average="macro")
    try:
        y_bin = label_binarize(y, classes=target_names)
        roc_auc = roc_auc_score(y_bin, model.predict_proba(X), average="macro", multi_class="ovr")
    except Exception as e:
        print(f"ROC-AUC gagal: {e}")
        roc_auc = float("nan")
    return acc, f1m, roc_auc


def main():
    t0 = time.time()
    global skf
    GAMBAR.mkdir(exist_ok=True)
    df = pd.read_csv(CSV)
    df = df.dropna(subset=[TEKS, LABEL]).copy()
    df[TEKS] = df[TEKS].astype(str)
    fr = pd.read_csv(FRESH)
    fr = fr.dropna(subset=[FTEKS, FLABEL]).copy()
    fr[FTEKS] = fr[FTEKS].astype(str)
    print(f"Data IDSMSA: {len(df)} baris | fresh: {len(fr)} baris")
    print(df[LABEL].value_counts().to_string())
    print(fr[FLABEL].value_counts().to_string())

    # ---------- 1. EDA ----------
    panjang = df[TEKS].str.len()
    n_kata = df[TEKS].str.split().str.len()
    print(f"Panjang teks: mean {panjang.mean():.1f} karakter, {n_kata.mean():.1f} kata")

    kelas = sorted(df[LABEL].unique().tolist())
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    fig.suptitle("EDA ID-SMSA: distribusi kelas, panjang teks, top token", fontsize=13)
    vc = df[LABEL].value_counts()
    axes[0, 0].bar(vc.index.tolist(), vc.values.tolist(), color=["#e74c3c", "#95a5a6", "#2ecc71"])
    axes[0, 0].set_title("Distribusi kelas")
    axes[0, 0].set_ylabel("Jumlah")
    for i, v in enumerate(vc.values):
        axes[0, 0].text(i, v, str(v), ha="center", va="bottom")
    axes[0, 1].hist(n_kata, bins=30, color="#3498db", edgecolor="white")
    axes[0, 1].set_title("Distribusi panjang teks (kata)")
    axes[0, 1].set_xlabel("Jumlah kata")
    axes[0, 1].set_ylabel("Frekuensi")
    for ax in (axes[1, 0], axes[1, 1]):
        ax.axis("off")
    top_per_kelas = {}
    for k in kelas:
        teks_k = df.loc[df[LABEL] == k, TEKS].tolist()
        cv = CountVectorizer(lowercase=True, token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
                             stop_words="english", max_features=5000)
        Xk = cv.fit_transform(teks_k)
        freq = np.asarray(Xk.sum(axis=0)).ravel()
        tok = np.array(cv.get_feature_names_out())
        idx = np.argsort(freq)[::-1][:10]
        top_per_kelas[k] = list(zip(tok[idx], freq[idx]))
    axes[1, 0].axis("on")
    axes[1, 0].set_title("Top-10 token per kelas")
    axes[1, 0].axis("tight")
    axes[1, 0].axis("off")
    tbl = [[k] + [f"{w} ({c})" for w, c in top_per_kelas[k][:5]] for k in kelas]
    axes[1, 0].table(cellText=tbl, colLabels=["Kelas"] + [f"Top-{i+1}" for i in range(5)],
                     loc="center", fontsize=8)
    mayor = vc.idxmax()
    words, counts = zip(*top_per_kelas[mayor])
    axes[1, 1].axis("on")
    axes[1, 1].barh(range(len(words) - 1, -1, -1), list(counts)[::-1], color="#9b59b6")
    axes[1, 1].set_yticks(range(len(words)))
    axes[1, 1].set_yticklabels(list(words)[::-1], fontsize=8)
    axes[1, 1].set_title(f"Top-10 token kelas {mayor}")
    axes[1, 1].set_xlabel("Frekuensi")
    fig.tight_layout()
    fig.savefig(GAMBAR / "eda.png", dpi=130)
    plt.close(fig)
    print("Simpan gambar/eda.png")

    # ---------- 2. Split ----------
    X = df[TEKS].to_numpy(dtype=str)
    y = df[LABEL].to_numpy(dtype=str)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)
    print(f"Split IDSMSA: latih {len(X_train)}, uji {len(X_test)} (stratified 80:20)")
    Xf = fr[FTEKS].to_numpy(dtype=str)
    yf = fr[FLABEL].to_numpy(dtype=str)
    Xf_train, Xf_test, yf_train, yf_test = train_test_split(
        Xf, yf, test_size=0.3, stratify=yf, random_state=RANDOM_STATE)
    print(f"Split fresh: latih {len(Xf_train)}, FRESH-TEST {len(Xf_test)} (stratified 70:30)")

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    skenario = {
        "baseline": (X_train, y_train),
        "gabungan": (np.concatenate([X_train, Xf_train]), np.concatenate([y_train, yf_train])),
    }

    hasil = {}
    for sk, (Xtr, ytr) in skenario.items():
        print(f"===== Skenario {sk.upper()} (n_latih={len(Xtr)}) =====")
        # Baseline CV
        base_rows = []
        for nama, mdl in make_models().items():
            r = cross_validate(make_pipeline(mdl), Xtr, ytr, cv=skf, scoring="f1_macro", n_jobs=-1)
            base_rows.append({"model": nama, "cv_f1_macro_mean": r["test_score"].mean(),
                              "cv_f1_macro_std": r["test_score"].std(),
                              "fit_time_mean": r["fit_time"].mean()})
            print(f"Baseline {nama}: F1-macro {r['test_score'].mean():.4f} (+/-{r['test_score'].std():.4f})")
        df_base = pd.DataFrame(base_rows)
        # Tuning
        tun_rows, tuned = [], {}
        for nama, gs in make_searches().items():
            gs.fit(Xtr, ytr)
            tuned[nama] = gs.best_estimator_
            tun_rows.append({"model": nama, "best_params": str(gs.best_params_),
                            "best_cv_f1_macro": gs.best_score_})
            print(f"Tuning {nama}: F1 {gs.best_score_:.4f} params={gs.best_params_}")
        df_tun = pd.DataFrame(tun_rows)
        best_name = df_tun.sort_values("best_cv_f1_macro", ascending=False).iloc[0]["model"]
        best = tuned[best_name]
        target_names = [str(c) for c in best.classes_]
        print(f"Model terbaik {sk} (CV F1-macro): {best_name}")
        hasil[sk] = {"df_base": df_base, "df_tun": df_tun, "tuned": tuned,
                     "best_name": best_name, "best": best, "target_names": target_names}

    # ---------- 3. Evaluasi 2x2: skenario x test-set ----------
    cmp_rows = []
    for sk in ("baseline", "gabungan"):
        best, tn = hasil[sk]["best"], hasil[sk]["target_names"]
        for set_nama, Xe, ye in (("idsmsa-test", X_test, y_test), ("fresh-test", Xf_test, yf_test)):
            acc, f1m, roc_auc = eval_triplet(best, Xe, ye, tn)
            cmp_rows.append({"skenario": sk, "model": hasil[sk]["best_name"], "test_set": set_nama,
                             "n": len(Xe), "accuracy": acc, "f1_macro": f1m, "roc_auc_ovr": roc_auc})
            print(f"{sk} @ {set_nama}: acc {acc:.4f} | F1 {f1m:.4f} | AUC {roc_auc:.4f}")
    df_cmp = pd.DataFrame(cmp_rows)
    df_cmp.to_csv(BASE / "hasil_fresh_compare.csv", index=False)

    # ---------- 4. Ship model = pemenang F1-macro fresh-test ----------
    f_fresh = df_cmp[df_cmp["test_set"] == "fresh-test"].set_index("skenario")["f1_macro"]
    pemenang = str(f_fresh.idxmax())
    print(f"Pemenang (F1-macro fresh-test): {pemenang} "
          f"({f_fresh['baseline']:.4f} vs {f_fresh['gabungan']:.4f})")
    h = hasil[pemenang]
    df_base, df_tun = h["df_base"], h["df_tun"]
    df_base.to_csv(BASE / "hasil_cv_baseline.csv", index=False)
    df_tun.to_csv(BASE / "hasil_tuning.csv", index=False)
    best_name, best, tuned = h["best_name"], h["best"], h["tuned"]
    target_names = h["target_names"]

    # ---------- 5. Evaluasi uji IDSMSA (skenario pemenang) ----------
    y_pred = best.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    f1m = f1_score(y_test, y_pred, average="macro")
    rep = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    try:
        y_bin = label_binarize(y_test, classes=target_names)
        p_bin = best.predict_proba(X_test)
        roc_auc = roc_auc_score(y_bin, p_bin, average="macro", multi_class="ovr")
    except Exception as e:
        print(f"ROC-AUC gagal: {e}")
        roc_auc, y_bin, p_bin = float("nan"), None, None
    print(f"Uji IDSMSA ({pemenang}/{best_name}): acc {acc:.4f} | F1 {f1m:.4f} | AUC {roc_auc:.4f}")
    print(classification_report(y_test, y_pred, zero_division=0))

    rows = [{"metrik": "accuracy", "nilai": acc},
            {"metrik": "f1_macro", "nilai": f1m},
            {"metrik": "roc_auc_ovr", "nilai": roc_auc}]
    for k in target_names:
        rows += [{"metrik": f"precision_{k}", "nilai": rep[k]["precision"]},
                 {"metrik": f"recall_{k}", "nilai": rep[k]["recall"]},
                 {"metrik": f"f1_{k}", "nilai": rep[k]["f1-score"]},
                 {"metrik": f"support_{k}", "nilai": rep[k]["support"]}]
    rows.append({"metrik": "model_terbaik", "nilai": best_name})
    rows.append({"metrik": "skenario", "nilai": pemenang})
    pd.DataFrame(rows).to_csv(BASE / "hasil_test.csv", index=False)

    # Perbandingan model (skenario pemenang)
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(df_base))
    w = 0.35
    base_map = dict(zip(df_base["model"], df_base["cv_f1_macro_mean"]))
    tun_map = dict(zip(df_tun["model"], df_tun["best_cv_f1_macro"]))
    names = df_base["model"].tolist()
    ax.bar(x - w / 2, [base_map[n] for n in names], w, label="Baseline CV")
    ax.bar(x + w / 2, [tun_map[n] for n in names], w, label="Tuning CV")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=12)
    ax.set_ylabel("F1-macro (CV 5-fold)")
    ax.set_title(f"Perbandingan F1-macro CV: baseline vs tuning ({pemenang})")
    ax.legend()
    for i, n in enumerate(names):
        ax.text(i - w / 2, base_map[n], f"{base_map[n]:.3f}", ha="center", va="bottom", fontsize=8)
        ax.text(i + w / 2, tun_map[n], f"{tun_map[n]:.3f}", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(GAMBAR / "perbandingan_model.png", dpi=130)
    plt.close(fig)

    # Perbandingan fresh: grouped bar F1-macro (skenario x test-set)
    piv = df_cmp.pivot(index="test_set", columns="skenario", values="f1_macro")
    piv = piv.reindex(["idsmsa-test", "fresh-test"])
    fig, ax = plt.subplots(figsize=(8, 5))
    xs = np.arange(len(piv))
    w = 0.35
    for i, sk in enumerate(("baseline", "gabungan")):
        vals = piv[sk].tolist()
        ax.bar(xs + (i - 0.5) * w, vals, w, label=sk)
        for j, v in enumerate(vals):
            ax.text(xs[j] + (i - 0.5) * w, v, f"{v:.3f}", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(xs)
    ax.set_xticklabels(piv.index.tolist())
    ax.set_ylabel("F1-macro")
    ax.set_title("Baseline vs gabungan: F1-macro di tiap test-set (pemenang = fresh-test)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(GAMBAR / "perbandingan_fresh.png", dpi=130)
    plt.close(fig)
    print("Simpan gambar/perbandingan_fresh.png")

    # Confusion matrix 3x3
    cm = confusion_matrix(y_test, y_pred, labels=target_names)
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(cm, cmap="Blues")
    fig.colorbar(im, ax=ax)
    ax.set_xticks(range(len(target_names)))
    ax.set_yticks(range(len(target_names)))
    ax.set_xticklabels(target_names)
    ax.set_yticklabels(target_names)
    ax.set_xlabel("Prediksi")
    ax.set_ylabel("Aktual")
    ax.set_title(f"Confusion matrix uji ({best_name})")
    for i in range(len(target_names)):
        for j in range(len(target_names)):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    fig.tight_layout()
    fig.savefig(GAMBAR / "confusion_matrix.png", dpi=130)
    plt.close(fig)

    # ROC OvR
    if y_bin is not None:
        fig, ax = plt.subplots(figsize=(6, 5))
        for i, k in enumerate(target_names):
            fpr, tpr, _ = roc_curve(y_bin[:, i], p_bin[:, i])
            auc_k = roc_auc_score(y_bin[:, i], p_bin[:, i])
            ax.plot(fpr, tpr, label=f"{k} (AUC {auc_k:.3f})")
        ax.plot([0, 1], [0, 1], "k--", label="Acak")
        ax.set_xlabel("False Positive Rate")
        ax.set_ylabel("True Positive Rate")
        ax.set_title(f"Kurva ROC OvR uji ({best_name})")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(GAMBAR / "kurva_roc_ovr.png", dpi=130)
        plt.close(fig)

    # Top-10 token per kelas dari koefisien LR (skenario pemenang)
    lr_pipe = tuned["LogisticRegression"]
    vec = lr_pipe.named_steps["tfidf"]
    clf = lr_pipe.named_steps["model"]
    feats = np.array(vec.get_feature_names_out())
    coef = np.asarray(clf.coef_)
    lr_kelas = list(clf.classes_)
    fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharex=False)
    fig.suptitle("Top-10 token per kelas (koefisien LogisticRegression)", fontsize=12)
    for ax, k, c in zip(axes, lr_kelas, coef):
        idx = np.argsort(c)[::-1][:10]
        ax.barh(range(9, -1, -1), c[idx][::-1], color="#16a085")
        ax.set_yticks(range(10))
        ax.set_yticklabels(feats[idx][::-1], fontsize=8)
        ax.set_title(k)
        ax.set_xlabel("Koefisien")
    fig.tight_layout()
    fig.savefig(GAMBAR / "top_token.png", dpi=130)
    plt.close(fig)
    print("Simpan gambar/perbandingan_model.png, confusion_matrix.png, kurva_roc_ovr.png, top_token.png")

    # ---------- 6. Artefak ----------
    artefak = {"pipeline": best, "model_name": best_name, "target_names": target_names,
               "threshold": None,
               "classes_info": {"Positive": "Sentimen positif: optimis/cuan/naik.",
                                "Neutral": "Sentimen netral: faktual/informatif.",
                                "Negative": "Sentimen negatif: pesimis/rugi/turun."},
               "skenario": pemenang,
               "data": f"ID-SMSA ({len(df)}) + fresh-train ({len(Xf_train)}); pemenang F1-macro fresh-test."}
    joblib.dump(artefak, BASE / "model_sentimen.joblib")
    print("Simpan model_sentimen.joblib")

    # ---------- 7. Sanity check ----------
    contoh = [("IHSG terbang BBCA cuan besar", "Positive"),
              ("rugi bandar busuk", "Negative"),
              ("IHSG ditutup di level 7000", "Neutral")]
    for teks, harap in contoh:
        pred = best.predict([teks])[0]
        mark = "OK" if pred == harap else "MELESET"
        print(f"[{mark}] '{teks}' -> {pred} (harap {harap})")

    print(f"Selesai ({time.time()-t0:.1f}s)")


if __name__ == "__main__":
    main()
