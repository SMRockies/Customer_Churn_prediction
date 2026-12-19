"""
train.py - Customer Churn Prediction: preprocess, compare models, save best pipeline.

Usage:
    python train.py --data WA_Fn-UseC_-Telco-Customer-Churn.csv
    python train.py --data churn.csv --imbalance smote      # or class_weight (default) / none
"""
import argparse
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score,
                             ConfusionMatrixDisplay)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline as SkPipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

RANDOM_STATE = 42


# ---------------------------------------------------------------- 1. CLEAN
def load_and_clean(path: str):
    df = pd.read_csv(path)

    # Remove identifier
    df = df.drop(columns=[c for c in df.columns if c.lower() == "customerid"], errors="ignore")

    # Parse TotalCharges (blank strings in the Telco dataset) and handle missing values
    if "TotalCharges" in df.columns:
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    # Target: 0 = stays, 1 = leaves
    df["Churn"] = df["Churn"].astype(str).str.strip().str.lower().map(
        {"yes": 1, "no": 0, "1": 1, "0": 0})
    df = df.dropna(subset=["Churn"])
    y = df.pop("Churn").astype(int)

    # Map binary Yes/No fields to 0/1 (SeniorCitizen is already 0/1)
    for col in [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]:
        vals = set(df[col].dropna().unique())
        if vals <= {"Yes", "No"}:
            df[col] = df[col].map({"Yes": 1, "No": 0})
        elif vals <= {"Male", "Female"}:
            df[col] = df[col].map({"Female": 0, "Male": 1})

    return df, y


# --------------------------------------------------- 2. ENCODE + 3. SCALE
def build_preprocessor(X: pd.DataFrame):
    cat_cols = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
    num_cols = [c for c in X.columns if c not in cat_cols]

    numeric = SkPipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    categorical = OneHotEncoder(handle_unknown="ignore")   # one-hot for multi-class fields
    return ColumnTransformer([("num", numeric, num_cols),
                              ("cat", categorical, cat_cols)]), num_cols, cat_cols


# ---------------------------------------------------------------- 5. BALANCE
def make_pipeline(pre, model, imbalance: str):
    if imbalance == "smote":
        from imblearn.over_sampling import SMOTE
        from imblearn.pipeline import Pipeline as ImbPipeline
        return ImbPipeline([("pre", pre), ("smote", SMOTE(random_state=RANDOM_STATE)),
                            ("model", model)])
    return SkPipeline([("pre", pre), ("model", model)])


def tune_threshold(y_true, proba, min_precision: float = 0.50, beta: float = 2.0):
    """Choose the decision threshold on validation data to improve recall.

    Rule: take the highest recall with precision >= min_precision. This keeps
    false alarms acceptable while catching more real churners. If no threshold
    meets the precision floor, fall back to the threshold that maximises F-beta
    (beta = 2 gives recall twice the weight of precision).
    """
    candidates = []
    for t in np.arange(0.05, 0.951, 0.01):
        pred = (proba >= t).astype(int)
        prec = precision_score(y_true, pred, zero_division=0)
        rec = recall_score(y_true, pred, zero_division=0)
        candidates.append((round(float(t), 2), prec, rec))

    feasible = [c for c in candidates if c[1] >= min_precision]
    if feasible:
        # highest recall, then higher precision, then higher threshold
        t, _, _ = max(feasible, key=lambda c: (c[2], c[1], c[0]))
        return t

    def fbeta(c):
        _, prec, rec = c
        if prec + rec == 0:
            return -1.0
        return (1 + beta ** 2) * prec * rec / (beta ** 2 * prec + rec)

    t, _, _ = max(candidates, key=fbeta)
    return t


def get_models(imbalance: str, pos_weight: float):
    cw = "balanced" if imbalance == "class_weight" else None
    spw = pos_weight if imbalance == "class_weight" else 1.0
    return {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight=cw),
        "Random Forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                                class_weight=cw, n_jobs=-1,
                                                random_state=RANDOM_STATE),
        "XGBoost": XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05,
                                 subsample=0.8, colsample_bytree=0.8,
                                 scale_pos_weight=spw, eval_metric="logloss",
                                 random_state=RANDOM_STATE),
    }


# ---------------------------------------------------------------- MAIN
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="Path to churn CSV")
    ap.add_argument("--imbalance", default="class_weight",
                    choices=["class_weight", "smote", "none"],
                    help="How to handle the minority churn class")
    ap.add_argument("--out", default="model.pkl")
    ap.add_argument("--min-precision", type=float, default=0.50,
                    help="Precision floor for threshold tuning on validation data (default: 0.50)")
    ap.add_argument("--threshold-beta", type=float, default=2.0,
                    help="Recall weight if the precision floor cannot be met (default: 2.0 = F2)")
    args = ap.parse_args()

    X, y = load_and_clean(args.data)
    print(f"Rows: {len(X)} | Features: {X.shape[1]} | Churn rate: {y.mean():.1%}")

    # ---------------------------------------------------------------- 4. SPLIT
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)

    # Validation set for threshold tuning (20% of the training data)
    X_fit, X_val, y_fit, y_val = train_test_split(
        X_train, y_train, test_size=0.20, stratify=y_train, random_state=RANDOM_STATE)
    print(f"Train: {len(X_fit)} fit | {len(X_val)} validation | {len(X_test)} test")

    pre, num_cols, cat_cols = build_preprocessor(X)
    pos_weight = (y_train == 0).sum() / max((y_train == 1).sum(), 1)

    fitted, thresholds, val_rows = {}, {}, []
    for name, model in get_models(args.imbalance, pos_weight).items():
        pipe = make_pipeline(pre, model, args.imbalance)
        # Fit on the fit-split, tune threshold on validation data
        pipe.fit(X_fit, y_fit)
        val_proba = pipe.predict_proba(X_val)[:, 1]
        thr = tune_threshold(y_val, val_proba, args.min_precision, args.threshold_beta)
        thresholds[name] = thr
        val_pred = (val_proba >= thr).astype(int)
        val_rows.append({
            "Model": name,
            "Threshold": thr,
            "Val Recall@0.5": recall_score(y_val, (val_proba >= 0.5).astype(int)),
            "Val Recall": recall_score(y_val, val_pred),
            "Val Precision": precision_score(y_val, val_pred, zero_division=0),
            "Val F1": f1_score(y_val, val_pred),
        })
        # Refit on the full training set with the tuned threshold fixed
        pipe.fit(X_train, y_train)
        fitted[name] = pipe

    val_res = pd.DataFrame(val_rows).set_index("Model").round(3)
    print(f"\n=== Validation-set threshold tuning (max recall with precision >= {args.min_precision:.2f}) ===")
    print(val_res.to_string())

    results, results_05 = [], []
    for name, pipe in fitted.items():
        proba = pipe.predict_proba(X_test)[:, 1]
        thr = thresholds[name]
        for store, t in [(results_05, 0.5), (results, thr)]:
            pred = (proba >= t).astype(int)
            store.append({
                "Model": name,
                "Threshold": t,
                "Accuracy": accuracy_score(y_test, pred),
                "Precision": precision_score(y_test, pred, zero_division=0),
                "Recall": recall_score(y_test, pred),
                "F1": f1_score(y_test, pred),
                "ROC-AUC": roc_auc_score(y_test, proba),
            })

    res_05 = pd.DataFrame(results_05).set_index("Model").round(3)
    res = pd.DataFrame(results).set_index("Model").round(3)
    print("\n=== Test-set results (threshold 0.5) ===")
    print(res_05.to_string())
    print("\n=== Test-set results (tuned validation threshold) ===")
    print(res.to_string())

    # Business priority: don't miss real churners -> pick best by F1 at the tuned threshold
    best_name = res["F1"].idxmax()
    best = fitted[best_name]
    tuned_thr = thresholds[best_name]
    print(f"\nSelected model: {best_name} (threshold {tuned_thr:.2f} tuned on validation data)")

    proba = best.predict_proba(X_test)[:, 1]
    pred = (proba >= tuned_thr).astype(int)
    print("\n" + classification_report(y_test, pred, target_names=["Stay", "Leave"]))

    # Confusion matrix
    cm = confusion_matrix(y_test, pred)
    ConfusionMatrixDisplay(cm, display_labels=["Stay", "Leave"]).plot(cmap="Blues")
    plt.title(f"Confusion Matrix - {best_name} (threshold {tuned_thr:.2f})")
    plt.savefig("confusion_matrix.png", dpi=150, bbox_inches="tight")
    tn, fp, fn, tp = cm.ravel()
    print(f"TP={tp}  FN={fn} (missed churners)  FP={fp} (wasted outreach)  TN={tn}")

    # Metadata so the app can match the training schema
    meta = {
        "pipeline": best,
        "model_name": best_name,
        "columns": X.columns.tolist(),
        "num_cols": num_cols,
        "cat_cols": cat_cols,
        "num_defaults": X[num_cols].median().to_dict(),
        "num_ranges": {c: (float(X[c].min()), float(X[c].max())) for c in num_cols},
        "cat_options": {c: sorted(X[c].dropna().unique().tolist()) for c in cat_cols},
        "cat_defaults": {c: X[c].mode()[0] for c in cat_cols},
        "metrics": res.loc[best_name].to_dict(),
        "results": res.to_dict(orient="index"),
        "results_at_0.5": res_05.to_dict(orient="index"),
        "validation_results": val_res.to_dict(orient="index"),
        "threshold": tuned_thr,
        "thresholds": thresholds,
        "threshold_min_precision": args.min_precision,
        "threshold_beta": args.threshold_beta,
    }
    joblib.dump(meta, args.out)
    print(f"\nSaved pipeline -> {args.out}")


if __name__ == "__main__":
    main()
