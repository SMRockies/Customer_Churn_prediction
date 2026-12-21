"""
evaluate.py - Refresh results.txt from the saved model.

train.py already writes model.pkl and all plots to plots/. This helper only
prints and saves a text summary (metrics, confusion matrix, top features,
validation results) so you can paste numbers into the report.

Usage:
    python evaluate.py
"""
import argparse
import joblib
import pandas as pd

from train import DEFAULT_DATA, load_and_clean


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DEFAULT_DATA)
    ap.add_argument("--model", default="model.pkl")
    ap.add_argument("--out", default="results.txt")
    args = ap.parse_args()

    art = joblib.load(args.model)
    X, y = load_and_clean(args.data)

    lines = []
    lines.append("Customer Churn Prediction - measured results")
    lines.append("=" * 52)
    lines.append(f"Dataset rows: {len(X):,} | Features: {X.shape[1]} | Churn rate: {y.mean():.1%}")
    lines.append(f"Selected model: {art['model_name']} | Decision threshold: {float(art['threshold']):.2f} "
                 "(tuned on validation data)")
    lines.append(f"Imbalance handling: {art.get('imbalance', 'class_weight')}")

    res = pd.DataFrame(art.get("results", {})).T
    if len(res):
        lines.append("\nTest-set results (tuned validation threshold):")
        lines.append(res.round(3).to_string())
    res_05 = pd.DataFrame(art.get("results_at_0.5", {})).T
    if len(res_05):
        lines.append("\nTest-set results at default threshold 0.50:")
        lines.append(res_05.round(3).to_string())
    val = pd.DataFrame(art.get("validation_results", {})).T
    if len(val):
        lines.append("\nValidation-set threshold tuning:")
        lines.append(val.round(3).to_string())

    conf = art.get("confusion", {})
    if conf:
        lines.append("\nConfusion-matrix values on the test set (TP / FP / FN / TN):")
        for name, cm in conf.items():
            lines.append(f"  {name}: TP={cm['TP']}  FP={cm['FP']}  FN={cm['FN']}  TN={cm['TN']}")

    model = art["pipeline"].named_steps["model"]
    if hasattr(model, "feature_importances_"):
        names = [n.split("__", 1)[-1]
                 for n in art["pipeline"].named_steps["pre"].get_feature_names_out()]
        imp = pd.Series(model.feature_importances_, index=names)
        lines.append(f"\nTop 10 features of {art['model_name']}:")
        lines.append(imp.sort_values(ascending=False).head(10).round(4).to_string())

    lines.append("\nPlots: plots/confusion_matrix.png, plots/feature_importance.png, "
                 "plots/model_comparison.png, plots/roc_curve.png, plots/churn_distribution.png")
    lines.append("Primary pilot survey (n = 13) is kept separate from training; see pilot_survey_summary.py.")

    text = "\n".join(lines)
    print(text)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(f"\nSaved -> {args.out}")


if __name__ == "__main__":
    main()
