"""
evaluate.py - Report assets for Customer Churn Prediction.

Loads model.pkl and the CSV, re-creates the same stratified 80/20 test split,
then writes:
    - figures/churn_distribution.png
    - figures/model_comparison.png
    - figures/roc_curve.png
    - figures/feature_importance.png
    - results.txt  (metrics + demo profile probabilities)

Usage:
    python evaluate.py --data WA_Fn-UseC_-Telco-Customer-Churn.csv
"""
import argparse
import json
import os

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve, roc_auc_score
from sklearn.model_selection import train_test_split

from train import RANDOM_STATE, load_and_clean

FIG_DIR = "figures"
os.makedirs(FIG_DIR, exist_ok=True)


def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", default="model.pkl")
    args = ap.parse_args()

    art = joblib.load(args.model)
    pipe, cols = art["pipeline"], art["columns"]
    X, y = load_and_clean(args.data)

    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)
    thr = float(art.get("threshold", 0.5))
    proba = pipe.predict_proba(X_test[cols])[:, 1]
    pred = (proba >= thr).astype(int)

    lines = []
    lines.append(f"Selected model: {art['model_name']} | decision threshold: {thr:.2f} (tuned on validation data)")
    lines.append(f"Test rows: {len(y_test)} | Churn rate in test: {y_test.mean():.3f}")
    lines.append(f"ROC-AUC (test): {roc_auc_score(y_test, proba):.3f}")

    # 1. Class distribution
    fig, ax = plt.subplots(figsize=(6, 4))
    counts = y.value_counts().sort_index()
    bars = ax.bar(["Stays (0)", "Leaves (1)"], counts.values, color=["#4C78A8", "#E45756"])
    for b, v in zip(bars, counts.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 40, f"{v} ({v / len(y):.1%})",
                ha="center", fontsize=10)
    ax.set_title("Class distribution in the Telco churn dataset (n = 7,043)")
    ax.set_ylabel("Customers")
    ax.set_ylim(0, max(counts.values) * 1.12)
    save(fig, "churn_distribution.png")

    # 2. Model comparison (metrics saved by train.py)
    res = pd.DataFrame(art.get("results", {})).T
    if len(res):
        metrics = ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]
        res = res[metrics].astype(float)
        lines.append(f"\nAll-model test results (tuned threshold, per model):")
        lines.append(res.round(3).to_string())
        fig, ax = plt.subplots(figsize=(8, 4.5))
        xpos = np.arange(len(metrics))
        width = 0.26
        colors = ["#9AA5B1", "#4C78A8", "#E45756"]
        for i, (name, row) in enumerate(res.iterrows()):
            ax.bar(xpos + (i - 1) * width, row.values, width, label=name, color=colors[i % 3])
        ax.set_xticks(xpos, metrics)
        ax.set_ylim(0, 1)
        ax.set_ylabel("Score")
        ax.set_title("Model comparison on the 20% test set (tuned thresholds)")
        ax.legend(loc="lower right", fontsize=9)
        ax.grid(axis="y", alpha=0.3)
        save(fig, "model_comparison.png")

    # 3. ROC curve for the selected model
    fpr, tpr, _ = roc_curve(y_test, proba)
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.plot(fpr, tpr, color="#4C78A8", lw=2,
            label=f"{art['model_name']} (AUC = {roc_auc_score(y_test, proba):.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1, label="Random guess")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate (recall)")
    ax.set_title("ROC curve - selected model")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    save(fig, "roc_curve.png")

    # 4. Feature importance (Random Forest)
    model = pipe.named_steps["model"]
    if hasattr(model, "feature_importances_"):
        names = pipe.named_steps["pre"].get_feature_names_out()
        imp = pd.Series(model.feature_importances_, index=names)
        imp.index = [n.split("__", 1)[-1] for n in imp.index]
        top = imp.sort_values(ascending=False).head(15).iloc[::-1]
        fig, ax = plt.subplots(figsize=(7, 5.5))
        ax.barh(top.index, top.values, color="#72B7B2")
        ax.set_title("Top 15 feature importances - Random Forest")
        ax.set_xlabel("Importance")
        ax.tick_params(axis="y", labelsize=8)
        save(fig, "feature_importance.png")
        lines.append("\nTop 10 features:")
        lines.append(imp.sort_values(ascending=False).head(10).round(4).to_string())

    # 5. Demo profiles from the presentation deck
    def profile(overrides):
        row = {}
        for c in cols:
            if c in overrides:
                row[c] = overrides[c]
            elif c in art["cat_defaults"]:
                row[c] = art["cat_defaults"][c]
            else:
                row[c] = art["num_defaults"][c]
        row = {k: (int(v) if c not in art["cat_options"] and float(v).is_integer() else v)
               for k, v in row.items() for c in [k]}
        # keep numeric types consistent with the widgets
        for c in art["num_cols"]:
            lo, hi = art["num_ranges"][c]
            if float(lo).is_integer() and float(hi).is_integer():
                row[c] = int(row[c])
            else:
                row[c] = float(row[c])
        return row

    high = profile({"tenure": 2, "Contract": "Month-to-month",
                    "MonthlyCharges": 95.0, "TechSupport": "No"})
    low = profile({"tenure": 48, "Contract": "Two year",
                   "MonthlyCharges": 45.0, "TechSupport": "Yes"})

    demo = {}
    for label, row in [("High-risk profile", high), ("Low-risk profile", low)]:
        p = float(pipe.predict_proba(pd.DataFrame([row])[cols])[0, 1])
        demo[label] = p
        lines.append(f"\n{label}: churn probability = {p:.1%} -> "
                     f"{'LEAVES (churn risk)' if p >= thr else 'STAYS'} (threshold {thr:.2f})")

    lines.append("\nDemo profile inputs:")
    lines.append(json.dumps({"high_risk": high, "low_risk": low}, indent=2, default=str))

    with open("results.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
