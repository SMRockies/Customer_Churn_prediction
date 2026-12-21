"""
train.py - Customer Churn Prediction: clean, train, compare, plot and save.

Runs end to end:
    1. Load and clean the IBM Telco Customer Churn CSV.
    2. Impute missing numeric values (median), scale numeric fields and
       one-hot encode categorical fields.
    3. Split the data: stratified 80/20 train-test, plus a validation slice of
       the training set used only to tune the decision threshold.
    4. Train Logistic Regression (baseline), Random Forest and XGBoost with
       class weighting for the churn class.
    5. Evaluate Accuracy, Precision, Recall, F1, ROC-AUC and confusion-matrix
       values on the test set. Select the best model by F1 (Recall breaks ties).
    6. Save presentation plots to plots/ and the best pipeline to model.pkl.

Usage:
    python train.py
    python train.py --data WA_Fn-UseC_-Telco-Customer-Churn.csv
    python train.py --imbalance smote --out model_smote.pkl
"""
import argparse
import os

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score,
                             classification_report, confusion_matrix,
                             f1_score, precision_score, recall_score,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline as SkPipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

RANDOM_STATE = 42
DEFAULT_DATA = "WA_Fn-UseC_-Telco-Customer-Churn.csv"
DOWNLOAD_URL = (
    "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/"
    "master/data/Telco-Customer-Churn.csv"
)
PLOT_DIR = "plots"
MODEL_COLORS = ["#9AA5B1", "#4C78A8", "#E45756"]

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


# ---------------------------------------------------------------- 1. CLEAN
def load_and_clean(path: str):
    """Load the CSV, drop the identifier, parse TotalCharges, map target."""
    df = pd.read_csv(path)

    if "Churn" not in df.columns:
        raise SystemExit(f"'Churn' column not found in {path}. Use the IBM Telco churn CSV.")

    # Remove identifier column
    df = df.drop(columns=[c for c in df.columns if c.lower() == "customerid"], errors="ignore")

    # TotalCharges has blank strings for new customers (tenure = 0)
    if "TotalCharges" in df.columns:
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    # Target: 0 = stays, 1 = leaves
    df["Churn"] = df["Churn"].astype(str).str.strip().str.lower().map(
        {"yes": 1, "no": 0, "1": 1, "0": 0})
    df = df.dropna(subset=["Churn"])
    y = df.pop("Churn").astype(int)

    # Map binary Yes/No and Female/Male fields to 0/1 (SeniorCitizen is already 0/1)
    for col in [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]:
        vals = set(df[col].dropna().unique())
        if vals <= {"Yes", "No"}:
            df[col] = df[col].map({"Yes": 1, "No": 0})
        elif vals <= {"Male", "Female"}:
            df[col] = df[col].map({"Female": 0, "Male": 1})

    return df, y


# --------------------------------------------------- 2. PREPROCESSING
def build_preprocessor(X: pd.DataFrame):
    """Median imputation + scaling for numeric fields, one-hot for categorical."""
    cat_cols = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
    num_cols = [c for c in X.columns if c not in cat_cols]

    numeric = SkPipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    categorical = OneHotEncoder(handle_unknown="ignore")
    pre = ColumnTransformer([
        ("num", numeric, num_cols),
        ("cat", categorical, cat_cols),
    ])
    return pre, num_cols, cat_cols


# ---------------------------------------------------------------- BALANCE
def make_pipeline(pre, model, imbalance: str):
    if imbalance == "smote":
        from imblearn.over_sampling import SMOTE
        from imblearn.pipeline import Pipeline as ImbPipeline
        return ImbPipeline([
            ("pre", pre),
            ("smote", SMOTE(random_state=RANDOM_STATE)),
            ("model", model),
        ])
    return SkPipeline([("pre", pre), ("model", model)])


def get_models(imbalance: str, pos_weight: float):
    """class_weight='balanced' for LR/RF; scale_pos_weight for XGBoost."""
    cw = "balanced" if imbalance == "class_weight" else None
    spw = pos_weight if imbalance == "class_weight" else 1.0
    return {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight=cw),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, min_samples_leaf=3, class_weight=cw,
            n_jobs=-1, random_state=RANDOM_STATE),
        "XGBoost": XGBClassifier(
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, scale_pos_weight=spw,
            eval_metric="logloss", random_state=RANDOM_STATE),
    }


def tune_threshold(y_true, proba, min_precision: float = 0.50, beta: float = 2.0):
    """Pick the threshold on validation data with the highest recall while
    precision stays >= min_precision. If no threshold meets the floor, use the
    threshold with the best F-beta score (beta = 2 weights recall more)."""
    candidates = []
    for t in np.arange(0.05, 0.951, 0.01):
        pred = (proba >= t).astype(int)
        prec = precision_score(y_true, pred, zero_division=0)
        rec = recall_score(y_true, pred, zero_division=0)
        candidates.append((round(float(t), 2), prec, rec))

    feasible = [c for c in candidates if c[1] >= min_precision]
    if feasible:
        t, _, _ = max(feasible, key=lambda c: (c[2], c[1], c[0]))
        return t

    def fbeta(c):
        _, prec, rec = c
        if prec + rec == 0:
            return -1.0
        return (1 + beta ** 2) * prec * rec / (beta ** 2 * prec + rec)

    t, _, _ = max(candidates, key=fbeta)
    return t


# ---------------------------------------------------------------- PLOTS
def save_plot(fig, plot_dir: str, name: str):
    os.makedirs(plot_dir, exist_ok=True)
    path = os.path.join(plot_dir, name)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


def plot_class_distribution(y, plot_dir: str):
    counts = y.value_counts().sort_index()
    labels = ["Stay (0)", "Leave (1)"]
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    bars = ax.bar(labels, counts.values, color=["#4C78A8", "#E45756"], width=0.55)
    for bar, value in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + counts.max() * 0.015,
                f"{value:,} ({value / len(y):.1%})", ha="center", va="bottom", fontsize=10)
    ax.set_ylim(0, counts.max() * 1.15)
    ax.set_ylabel("Number of customers")
    ax.set_title(f"Class distribution in the Telco churn dataset (n = {len(y):,})")
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    return save_plot(fig, plot_dir, "churn_distribution.png")


def plot_confusion_matrix(y_true, pred, model_name: str, threshold: float, plot_dir: str):
    cm = confusion_matrix(y_true, pred)
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    disp = ConfusionMatrixDisplay(cm, display_labels=["Stay", "Leave"])
    disp.plot(ax=ax, cmap="Blues", colorbar=False, values_format="d")
    ax.set_title(f"Confusion matrix - {model_name} (threshold {threshold:.2f})")
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("Actual label")
    return save_plot(fig, plot_dir, "confusion_matrix.png"), cm


def get_feature_importance(pipe):
    model = pipe.named_steps["model"]
    names = [n.split("__", 1)[-1]
             for n in pipe.named_steps["pre"].get_feature_names_out()]
    if hasattr(model, "feature_importances_"):
        return pd.Series(model.feature_importances_, index=names), "Feature importance (impurity reduction)"
    if hasattr(model, "coef_"):
        return pd.Series(np.abs(np.ravel(model.coef_)), index=names), "Absolute coefficient value"
    return None, None


def plot_feature_importance(pipe, model_name: str, plot_dir: str, top_n: int = 15):
    imp, xlabel = get_feature_importance(pipe)
    if imp is None:
        return None, None
    top = imp.sort_values(ascending=False).head(top_n).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.8, 5.6))
    bars = ax.barh(top.index, top.values, color="#72B7B2")
    for bar, value in zip(bars, top.values):
        ax.text(value + top.max() * 0.01, bar.get_y() + bar.get_height() / 2,
                f"{value:.3f}", va="center", fontsize=8)
    ax.set_xlim(0, top.max() * 1.16)
    ax.set_xlabel(xlabel)
    ax.set_title(f"Top {top_n} features - {model_name}")
    ax.tick_params(axis="y", labelsize=8.5)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    return save_plot(fig, plot_dir, "feature_importance.png"), imp


def plot_model_comparison(results: pd.DataFrame, plot_dir: str):
    metrics = ["Accuracy", "Precision", "Recall", "F1"]
    models = list(results.index)
    xpos = np.arange(len(metrics))
    width = 0.8 / len(models)
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    for i, name in enumerate(models):
        values = [float(results.loc[name, m]) for m in metrics]
        offset = (i - (len(models) - 1) / 2) * width
        bars = ax.bar(xpos + offset, values, width * 0.94, label=name,
                      color=MODEL_COLORS[i % len(MODEL_COLORS)])
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.012, f"{value:.3f}",
                    ha="center", va="bottom", fontsize=7.5, rotation=90)
    ax.set_xticks(xpos, metrics)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Test-set score")
    ax.set_title("Model comparison on the test set (Accuracy, Precision, Recall, F1)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=len(models), frameon=False)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    return save_plot(fig, plot_dir, "model_comparison.png")


def plot_roc_curve(y_true, probas: dict, aucs: dict, best_name: str, plot_dir: str):
    fig, ax = plt.subplots(figsize=(6.2, 5.4))
    for i, (name, proba) in enumerate(probas.items()):
        fpr, tpr, _ = roc_curve(y_true, proba)
        ax.plot(fpr, tpr, lw=2.6 if name == best_name else 1.8,
                color=MODEL_COLORS[i % len(MODEL_COLORS)],
                label=f"{name} (AUC = {aucs[name]:.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1, label="Random guess (AUC = 0.500)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate (recall)")
    ax.set_title("ROC curves on the test set")
    ax.legend(loc="lower right", fontsize=8.5)
    ax.grid(alpha=0.25)
    ax.set_axisbelow(True)
    return save_plot(fig, plot_dir, "roc_curve.png")


# ---------------------------------------------------------------- MAIN
def main():
    ap = argparse.ArgumentParser(description="Train and compare churn models.")
    ap.add_argument("--data", default=DEFAULT_DATA,
                    help=f"Path to the IBM Telco churn CSV (default: {DEFAULT_DATA})")
    ap.add_argument("--imbalance", default="class_weight",
                    choices=["class_weight", "smote", "none"],
                    help="How to handle the minority churn class (default: class_weight)")
    ap.add_argument("--out", default="model.pkl", help="Where to save the best pipeline")
    ap.add_argument("--plots", default=PLOT_DIR, help="Folder for the plots (default: plots)")
    ap.add_argument("--min-precision", type=float, default=0.50,
                    help="Precision floor for threshold tuning on validation data (default: 0.50)")
    ap.add_argument("--threshold-beta", type=float, default=2.0,
                    help="Recall weight if the precision floor cannot be met (default: 2.0 = F2)")
    args = ap.parse_args()

    # Fallback note when the CSV is missing
    if not os.path.exists(args.data):
        raise SystemExit(
            f"\nDataset not found: {args.data}\n"
            "Download the IBM Telco Customer Churn CSV and save it with this name:\n"
            f"  curl -L -o {DEFAULT_DATA} {DOWNLOAD_URL}\n"
            "Or pass another path:  python train.py --data path/to/churn.csv\n"
        )

    # 1. Load and clean
    X, y = load_and_clean(args.data)
    print(f"Rows: {len(X):,} | Features: {X.shape[1]} | Churn rate: {y.mean():.1%}")
    saved_plots = [plot_class_distribution(y, args.plots)]

    # 2. Stratified 80/20 train-test split, then a validation slice for threshold tuning
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
    X_fit, X_val, y_fit, y_val = train_test_split(
        X_train, y_train, test_size=0.20, stratify=y_train, random_state=RANDOM_STATE)
    print(f"Split: {len(X_fit):,} fit | {len(X_val):,} validation | {len(X_test):,} test")

    pre, num_cols, cat_cols = build_preprocessor(X)
    pos_weight = (y_train == 0).sum() / max((y_train == 1).sum(), 1)

    # 3. Train each model, tune its threshold on validation data, refit on full train set
    fitted, thresholds, val_rows = {}, {}, []
    for name, model in get_models(args.imbalance, pos_weight).items():
        pipe = make_pipeline(pre, model, args.imbalance)
        pipe.fit(X_fit, y_fit)
        val_proba = pipe.predict_proba(X_val)[:, 1]
        thr = tune_threshold(y_val, val_proba, args.min_precision, args.threshold_beta)
        thresholds[name] = thr
        val_pred = (val_proba >= thr).astype(int)
        val_rows.append({
            "Model": name,
            "Threshold": thr,
            "Val Accuracy": accuracy_score(y_val, val_pred),
            "Val Precision": precision_score(y_val, val_pred, zero_division=0),
            "Val Recall": recall_score(y_val, val_pred),
            "Val F1": f1_score(y_val, val_pred),
        })
        pipe.fit(X_train, y_train)
        fitted[name] = pipe

    val_res = pd.DataFrame(val_rows).set_index("Model")
    print(f"\n=== Validation threshold tuning (max recall with precision >= {args.min_precision:.2f}) ===")
    print(val_res.round(3).to_string())

    # 4. Evaluate every model on the test set at its tuned threshold
    rows, rows_05, probas, aucs, confusion = [], [], {}, {}, {}
    for name, pipe in fitted.items():
        proba = pipe.predict_proba(X_test)[:, 1]
        probas[name] = proba
        aucs[name] = roc_auc_score(y_test, proba)
        thr = thresholds[name]
        pred = (proba >= thr).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        confusion[name] = {"TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn)}
        rows.append({
            "Model": name, "Threshold": thr,
            "Accuracy": accuracy_score(y_test, pred),
            "Precision": precision_score(y_test, pred, zero_division=0),
            "Recall": recall_score(y_test, pred),
            "F1": f1_score(y_test, pred),
            "ROC-AUC": aucs[name],
            "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn),
        })
        pred_05 = (proba >= 0.5).astype(int)
        rows_05.append({
            "Model": name,
            "Accuracy": accuracy_score(y_test, pred_05),
            "Precision": precision_score(y_test, pred_05, zero_division=0),
            "Recall": recall_score(y_test, pred_05),
            "F1": f1_score(y_test, pred_05),
            "ROC-AUC": aucs[name],
        })

    df_test = pd.DataFrame(rows).set_index("Model")
    df_05 = pd.DataFrame(rows_05).set_index("Model")

    display = df_test.copy()
    display["Threshold"] = display["Threshold"].map(lambda v: f"{v:.2f}")
    for col in ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]:
        display[col] = display[col].map(lambda v: f"{v:.3f}")
    print("\n=== Test-set summary (tuned validation threshold) ===")
    print(display.to_string())
    print("TP = caught churners | FN = missed churners | FP = loyal customers flagged | TN = loyal customers kept")

    print("\n=== Test-set metrics at default threshold 0.50 ===")
    print(df_05.round(3).to_string())

    # 5. Select the best model by F1-score, with Recall as tie-breaker
    ranked = df_test.sort_values(["F1", "Recall", "Precision"], ascending=False)
    best_name = str(ranked.index[0])
    best = fitted[best_name]
    tuned_thr = float(thresholds[best_name])
    print(f"\nSelected model: {best_name} "
          f"(best F1 = {df_test.loc[best_name, 'F1']:.3f}, "
          f"Recall = {df_test.loc[best_name, 'Recall']:.3f}, threshold = {tuned_thr:.2f})")

    pred = (probas[best_name] >= tuned_thr).astype(int)
    print("\n" + classification_report(y_test, pred, target_names=["Stay", "Leave"], digits=3))

    cm_path, cm = plot_confusion_matrix(y_test, pred, best_name, tuned_thr, args.plots)
    saved_plots.append(cm_path)
    tn, fp, fn, tp = [int(v) for v in cm.ravel()]
    print(f"Confusion matrix ({best_name}, threshold {tuned_thr:.2f}): "
          f"TP={tp}  FN={fn} (missed churners)  FP={fp} (wasted outreach)  TN={tn}")

    saved_plots.append(plot_model_comparison(df_test[["Accuracy", "Precision", "Recall", "F1"]], args.plots))
    fi_path, imp = plot_feature_importance(best, best_name, args.plots)
    if fi_path:
        saved_plots.append(fi_path)
    saved_plots.append(plot_roc_curve(y_test, probas, aucs, best_name, args.plots))

    print("\nSaved plots:")
    for path in saved_plots:
        print(f"  {path}")
    if imp is not None:
        print("\nTop 10 features of the selected model:")
        print(imp.sort_values(ascending=False).head(10).round(4).to_string())

    # 6. Save the fitted pipeline plus metadata used by the Streamlit app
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
        "metrics": df_test.loc[best_name].to_dict(),
        "results": df_test.round(3).to_dict(orient="index"),
        "results_at_0.5": df_05.round(3).to_dict(orient="index"),
        "validation_results": val_res.round(3).to_dict(orient="index"),
        "confusion": confusion,
        "ranking": ranked.index.tolist(),
        "threshold": tuned_thr,
        "thresholds": thresholds,
        "threshold_min_precision": args.min_precision,
        "threshold_beta": args.threshold_beta,
        "imbalance": args.imbalance,
    }
    joblib.dump(meta, args.out)
    print(f"\nSaved pipeline -> {args.out}")


if __name__ == "__main__":
    main()
