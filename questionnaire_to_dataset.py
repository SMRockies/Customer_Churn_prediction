"""
questionnaire_to_dataset.py - Turn questionnaire answers into a dataset.

Input:  a CSV with one row per respondent and one answer letter (A, B, C ...)
        in columns Q1 to Q30. See questionnaire_responses_template.csv.

Output: <prefix>_model.csv - columns match the IBM Telco file (train.py/app.py ready)
        <prefix>_full.csv  - all survey answers + derived fields, for mindset analysis

Usage:
    python questionnaire_to_dataset.py --responses questionnaire_responses.csv
    python questionnaire_to_dataset.py --responses answers.csv --prefix my_data
"""
import argparse

import pandas as pd

from questionnaire_schema import QUESTIONS, MODEL_COLUMNS, FULL_COLUMNS, AGE_GROUPS

Q = {q["id"]: q for q in QUESTIONS}
Q_IDS = [q["id"] for q in QUESTIONS]


def to_record(row):
    """Map one row of answer letters to coded columns. Return (record, problems)."""
    rec, problems = {}, []
    for qid, q in Q.items():
        letter = str(row.get(qid, "")).strip().upper()
        codes = {k.upper(): code for k, _, code in q["options"]}
        if letter not in codes:
            problems.append(f"{qid}='{row.get(qid, '')}'")
            continue
        rec[q["column"]] = codes[letter]
    return rec, problems


def derive(rec):
    """Add model fields that are computed from answers or fixed defaults."""
    rec = dict(rec)
    rec["SeniorCitizen"] = 1 if rec.get("age_group") == "65+" else 0
    monthly = pd.to_numeric(rec.get("MonthlyCharges"), errors="coerce")
    tenure = pd.to_numeric(rec.get("tenure"), errors="coerce")
    rec["TotalCharges"] = float(monthly * tenure) if pd.notna(monthly) and pd.notna(tenure) else ""
    intent = rec.get("churn_intent", "")
    rec["Churn"] = {"Yes": "Yes", "No": "No"}.get(intent, "")
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--responses", default="questionnaire_responses.csv",
                    help="CSV with respondent_id and Q1..Q30 answer letters")
    ap.add_argument("--prefix", default="questionnaire_dataset",
                    help="Output file prefix (default: questionnaire_dataset)")
    args = ap.parse_args()

    raw = pd.read_csv(args.responses, dtype=str, keep_default_na=False)
    missing = [c for c in ["respondent_id"] + Q_IDS if c not in raw.columns]
    if missing:
        raise SystemExit(f"Missing columns in {args.responses}: {', '.join(missing)}")

    full_rows, problems_all = [], []
    for _, row in raw.iterrows():
        rec, problems = to_record(row)
        if problems:
            problems_all.append(f"  {row['respondent_id']}: " + ", ".join(problems))
            continue
        rec["respondent_id"] = row["respondent_id"]
        full_rows.append(derive(rec))

    if problems_all:
        print(f"Skipped {len(problems_all)} row(s) with missing or invalid answers:")
        print("\n".join(problems_all))
    if not full_rows:
        raise SystemExit("No valid rows found. Check the answer letters (A, B, C ...).")

    full = pd.DataFrame(full_rows)[FULL_COLUMNS]

    # Model file: same schema as the IBM Telco file. Gender is not asked (anonymous).
    model = pd.DataFrame({
        "gender": ["Male"] * len(full),
        "SeniorCitizen": full["SeniorCitizen"],
        "Partner": full["Partner"],
        "Dependents": full["Dependents"],
        "tenure": full["tenure"],
        "PhoneService": full["PhoneService"],
        "MultipleLines": full["MultipleLines"],
        "InternetService": full["InternetService"],
        "OnlineSecurity": full["OnlineSecurity"],
        "OnlineBackup": full["OnlineBackup"],
        "DeviceProtection": full["DeviceProtection"],
        "TechSupport": full["TechSupport"],
        "StreamingTV": full["StreamingTV"],
        "StreamingMovies": full["StreamingMovies"],
        "Contract": full["Contract"],
        "PaperlessBilling": full["PaperlessBilling"],
        "PaymentMethod": full["PaymentMethod"],
        "MonthlyCharges": full["MonthlyCharges"],
        "TotalCharges": full["TotalCharges"],
        "Churn": full["Churn"],
    })[MODEL_COLUMNS]
    model_labeled = model[model["Churn"].isin(["Yes", "No"])]

    out_full, out_model = f"{args.prefix}_full.csv", f"{args.prefix}_model.csv"
    full.to_csv(out_full, index=False)
    model.to_csv(out_model, index=False)

    # ---------------------------------------------------------- summary
    print(f"\nValid responses: {len(full)}")
    print(f"Saved {out_full} and {out_model}")
    print(f"Model file rows with a Churn label: {len(model_labeled)} "
          f"(rows with 'Not sure' on Q25 keep no label)")

    labeled = full[full["churn_intent"].isin(["Yes", "No"])]
    if len(labeled):
        rate = (labeled["churn_intent"] == "Yes").mean()
        print(f"\nStated intent to leave (Q25 = Yes): {rate:.1%} of {len(labeled)} labelled respondents")
        by_age = (labeled.groupby("age_group")["churn_intent"]
                  .apply(lambda s: (s == "Yes").mean()).reindex(AGE_GROUPS).dropna())
        print("\nShare who plan to leave, by age group:")
        for age, val in by_age.items():
            n = int((labeled["age_group"] == age).sum())
            print(f"  {age:<8} {val:6.1%}  (n={n})")

    sat = pd.to_numeric(full["satisfaction"], errors="coerce").dropna()
    if len(sat):
        print(f"\nMean satisfaction (1 = very dissatisfied ... 5 = very satisfied): {sat.mean():.2f}")
    for col, title in [("main_reason_stay", "Top reasons to stay"),
                       ("main_reason_leave", "Top reasons to leave")]:
        top = full[col][full[col] != ""].value_counts().head(3)
        if len(top):
            print(f"\n{title}: " + ", ".join(f"{k} ({v})" for k, v in top.items()))


if __name__ == "__main__":
    main()
