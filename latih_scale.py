"""Riset skala: baseline vs gabungan vs scale (ID-SMSA + fresh + data_scale.csv).

Protokol SAMA dengan latih.py: 4 model, TF-IDF(1,2) min_df=3, StratifiedKFold 5,
skor F1-macro, seed 42, test beku yang sama. Satu deviasi terdokumentasi:
tuning RF/GB pada skenario scale memakai n_iter=3 (bukan 8) karena biaya CPU
(RF single-fit 723 detik pada 35 ribu teks, 4 core). Lihat SCALE_NOTES.md.
Jalankan: python latih_scale.py"""
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import (GridSearchCV, RandomizedSearchCV,
                                     StratifiedKFold, cross_validate,
                                     train_test_split)
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import label_binarize

BASE = Path(__file__).parent
RANDOM_STATE = 42
TEKS, LABEL = "Sentence", "Sentiment"
FTEKS, FLABEL = "teks", "label"
STEKS, SLABEL = "teks", "label"

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)


def make_pipeline(model):
    return Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=3,
                                  sublinear_tf=True)),
        ("model", model),
    ])


def make_models():
    return {
        "MultinomialNB": MultinomialNB(),
        "LogisticRegression": LogisticRegression(class_weight="balanced", max_iter=1000,
                                                 random_state=RANDOM_STATE),
        "RandomForest": RandomForestClassifier(class_weight="balanced",
                                               random_state=RANDOM_STATE),
        "GradientBoosting": GradientBoostingClassifier(random_state=RANDOM_STATE),
    }


def make_searches(scale=False):
    rf_iter, gb_iter = (3, 3) if scale else (8, 8)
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
            make_pipeline(RandomForestClassifier(class_weight="balanced",
                                                 random_state=RANDOM_STATE)),
            {"model__n_estimators": [100, 200, 300], "model__max_depth": [None, 10, 20, 30],
             "model__min_samples_leaf": [1, 2, 4]},
            n_iter=rf_iter, cv=skf, scoring="f1_macro", random_state=RANDOM_STATE,
            n_jobs=-1),
        "GradientBoosting": RandomizedSearchCV(
            make_pipeline(GradientBoostingClassifier(random_state=RANDOM_STATE)),
            {"model__n_estimators": [100, 200], "model__learning_rate": [0.05, 0.1, 0.2],
             "model__max_depth": [3, 5, 7]},
            n_iter=gb_iter, cv=skf, scoring="f1_macro", random_state=RANDOM_STATE,
            n_jobs=-1),
    }


def eval_triplet(model, X, y, target_names):
    pred = model.predict(X)
    acc = accuracy_score(y, pred)
    f1m = f1_score(y, pred, average="macro")
    try:
        y_bin = label_binarize(y, classes=target_names)
        roc_auc = roc_auc_score(y_bin, model.predict_proba(X), average="macro",
                                multi_class="ovr")
    except Exception as e:
        print(f"ROC-AUC gagal: {e}")
        roc_auc = float("nan")
    return acc, f1m, roc_auc


def main():
    t0 = time.time()
    df = pd.read_csv(BASE / "IDSMSA.csv")
    df = df.dropna(subset=[TEKS, LABEL]).copy()
    df[TEKS] = df[TEKS].astype(str)
    fr = pd.read_csv(BASE / "data_fresh.csv")
    fr = fr.dropna(subset=[FTEKS, FLABEL]).copy()
    fr[FTEKS] = fr[FTEKS].astype(str)
    sc = pd.read_csv(BASE / "data_scale.csv")
    sc = sc.dropna(subset=[STEKS, SLABEL]).copy()
    sc[STEKS] = sc[STEKS].astype(str)
    print(f"Data: IDSMSA {len(df)} | fresh {len(fr)} | scale {len(sc)}")
    print(sc[SLABEL].value_counts().to_string())

    X = df[TEKS].to_numpy(dtype=str)
    y = df[LABEL].to_numpy(dtype=str)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)
    Xf = fr[FTEKS].to_numpy(dtype=str)
    yf = fr[FLABEL].to_numpy(dtype=str)
    Xf_train, Xf_test, yf_train, yf_test = train_test_split(
        Xf, yf, test_size=0.3, stratify=yf, random_state=RANDOM_STATE)
    Xs = sc[STEKS].to_numpy(dtype=str)
    ys = sc[SLABEL].to_numpy(dtype=str)
    print(f"Split IDSMSA: latih {len(X_train)}, uji {len(X_test)}")
    print(f"Split fresh: latih {len(Xf_train)}, FRESH-TEST {len(Xf_test)}")

    skenario = {
        "baseline": (X_train, y_train),
        "gabungan": (np.concatenate([X_train, Xf_train]),
                     np.concatenate([y_train, yf_train])),
        "scale": (np.concatenate([X_train, Xf_train, Xs]),
                  np.concatenate([y_train, yf_train, ys])),
    }

    hasil = {}
    for sk, (Xtr, ytr) in skenario.items():
        print(f"===== Skenario {sk.upper()} (n_latih={len(Xtr)}) =====", flush=True)
        for nama, mdl in make_models().items():
            r = cross_validate(make_pipeline(mdl), Xtr, ytr, cv=skf, scoring="f1_macro",
                               n_jobs=-1)
            print(f"Baseline {nama}: F1-macro {r['test_score'].mean():.4f} "
                  f"(+/-{r['test_score'].std():.4f}) fit {r['fit_time'].mean():.1f}s",
                  flush=True)
        tun_rows, tuned = [], {}
        for nama, gs in make_searches(scale=(sk == "scale")).items():
            gs.fit(Xtr, ytr)
            tuned[nama] = gs.best_estimator_
            tun_rows.append({"model": nama, "best_cv_f1_macro": gs.best_score_})
            print(f"Tuning {nama}: F1 {gs.best_score_:.4f} params={gs.best_params_}",
                  flush=True)
        df_tun = pd.DataFrame(tun_rows)
        best_name = df_tun.sort_values("best_cv_f1_macro", ascending=False).iloc[0]["model"]
        best = tuned[best_name]
        target_names = [str(c) for c in best.classes_]
        print(f"Model terbaik {sk} (CV F1-macro): {best_name}")
        hasil[sk] = {"best_name": best_name, "best": best, "target_names": target_names,
                     "n_latih": len(Xtr)}

    cmp_rows = []
    for sk in ("baseline", "gabungan", "scale"):
        best, tn = hasil[sk]["best"], hasil[sk]["target_names"]
        for set_nama, Xe, ye in (("idsmsa-test", X_test, y_test),
                                 ("fresh-test", Xf_test, yf_test)):
            acc, f1m, roc_auc = eval_triplet(best, Xe, ye, tn)
            cmp_rows.append({"skenario": sk, "model": hasil[sk]["best_name"],
                             "test_set": set_nama, "n_latih": hasil[sk]["n_latih"],
                             "n": len(Xe), "accuracy": acc, "f1_macro": f1m,
                             "roc_auc_ovr": roc_auc})
            print(f"{sk} @ {set_nama}: acc {acc:.4f} | F1 {f1m:.4f} | AUC {roc_auc:.4f}")
    pd.DataFrame(cmp_rows).to_csv(BASE / "hasil_scale_compare.csv", index=False)
    print("Simpan hasil_scale_compare.csv")

    sanity = ["IHSG melesat 2 persen didorong aksi beli investor asing",
              "OJK menjatuhkan sanksi denda kepada sekuritas nakal",
              "Rapat dewan gubernur BI akan digelar pekan depan"]
    print(f"Sanity 3 kalimat (model scale/{hasil['scale']['best_name']}):")
    for s in sanity:
        print(f"  [{hasil['scale']['best'].predict([s])[0]}] {s}")
    print(f"Selesai ({time.time()-t0:.1f}s)")


if __name__ == "__main__":
    main()
