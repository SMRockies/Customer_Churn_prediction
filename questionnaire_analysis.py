"""
questionnaire_analysis.py - See how mindset answers relate to stated intent to leave.

Reads questionnaire_dataset_full.csv (made by questionnaire_to_dataset.py).
Only respondents with a clear answer to Q25 are used (churn_intent = Yes or No).

It shows:
  1. Mean mindset scores for people who plan to leave vs people who plan to stay.
  2. How strongly each mindset score moves with the intent to leave (correlation, -1 to +1).
  3. Leave share by level of satisfaction, price pressure and switching effort.
  4. Leave share by main reason to stay and main reason to leave.

Usage:
    python questionnaire_analysis.py
    python questionnaire_analysis.py --data questionnaire_dataset_full.csv
"""
import argparse

import pandas as pd

OUTCOMES = "churn_intent"

NUMERIC = {
    "satisfaction": "Overall satisfaction (1-5, 5 = best)",
    "value_for_money": "Value for money (1-4, 4 = best)",
    "price_pressure": "Bill feels too high (1-5, 5 = always)",
    "help_ease": "Easy to get help (1-5, 5 = easiest)",
    "switch_effort": "Effort to switch (1-4, 4 = too much)",
    "compared_offers": "Compared other offers (0-2, 2 = more than once)",
    "stay_likelihood": "Likely to stay 6 more months (1-5)",
    "recommend": "Would recommend to a friend (1-5)",
}

BANDS = {
    "satisfaction": [("Low (1-2)", [1, 2]), ("Middle (3)", [3]), ("High (4-5)", [4, 5])],
    "price_pressure": [("Low (1-2)", [1, 2]), ("Middle (3)", [3]), ("High (4-5)", [4, 5])],
    "switch_effort": [("Little (1-2)", [1, 2]), ("A lot (3-4)", [3, 4])],
}

REASONS = {
    "main_reason_stay": "Main reason to stay",
    "main_reason_leave": "Main reason that could make them leave",
}


def mean_table(df, y):
    rows = []
    for col, label in NUMERIC.items():
        if col not in df.columns:
            continue
        s = pd.to_numeric(df[col], errors="coerce")
        leave, stay = s[y == 1].dropna(), s[y == 0].dropna()
        if leave.empty or stay.empty:
            continue
        diff = leave.mean() - stay.mean()
        corr = s.corr(pd.Series(y, index=df.index))
        if pd.isna(corr):
            direction = "no clear link"
        elif abs(corr) < 0.10:
            direction = "very weak"
        elif abs(corr) < 0.30:
            direction = "weak"
        elif abs(corr) < 0.50:
            direction = "moderate"
        else:
            direction = "strong"
        rows.append({
            "Question": label,
            "Leave (mean)": round(leave.mean(), 2),
            "Stay (mean)": round(stay.mean(), 2),
            "Difference": round(diff, 2),
            "Correlation": round(corr, 2) if pd.notna(corr) else None,
            "Link": f"{direction} ({'higher = more leave' if diff > 0 else 'lower = more leave'})"
                    if pd.notna(corr) and abs(corr) >= 0.10 else direction,
        })
    return pd.DataFrame(rows).set_index("Question")


def band_table(df, y):
    out = []
    for col, bands in BANDS.items():
        if col not in df.columns:
            continue
        s = pd.to_numeric(df[col], errors="coerce")
        for name, values in bands:
            mask = s.isin(values)
            n = int(mask.sum())
            if n == 0:
                continue
            out.append({
                "Question": col,
                "Level": name,
                "People": n,
                f"Share who plan to leave": f"{(y[mask] == 1).mean():.0%}",
            })
    return pd.DataFrame(out)


def reason_table(df, y, col):
    s = df[col].fillna("").astype(str).str.strip()
    s = s[s != ""]
    if s.empty:
        return pd.DataFrame()
    t = pd.DataFrame({"reason": s, "leave": y.loc[s.index]})
    g = t.groupby("reason")["leave"].agg(People="count", **{"Share who plan to leave": "mean"})
    g["Share who plan to leave"] = (g["Share who plan to leave"] * 100).round(0).astype(int).astype(str) + "%"
    return g.sort_values("People", ascending=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--data", default="questionnaire_dataset_full.csv",
                    help="Path to the full questionnaire dataset (default: questionnaire_dataset_full.csv)")
    args = ap.parse_args()

    try:
        df = pd.read_csv(args.data, dtype=str, keep_default_na=False)
    except FileNotFoundError:
        raise SystemExit(
            f"File not found: {args.data}\n"
            "Make it first with: python questionnaire_to_dataset.py --responses questionnaire_responses.csv"
        )
    if OUTCOMES not in df.columns:
        raise SystemExit(f"Column '{OUTCOMES}' not found in {args.data}. Is this the *_full.csv file?")

    intent = df[OUTCOMES].str.strip()
    df = df[intent.isin(["Yes", "No"])].reset_index(drop=True)
    y = (df[OUTCOMES].str.strip() == "Yes").astype(int)
    if len(df) == 0:
        raise SystemExit("No respondents with churn_intent = Yes or No. Nothing to analyse.")

    leave_n, stay_n = int((y == 1).sum()), int((y == 0).sum())
    print(f"File: {args.data}")
    print(f"Respondents with a clear answer to Q25: {len(df)} "
          f"({leave_n} plan to leave, {stay_n} plan to stay) = {y.mean():.1%} plan to leave")
    if len(df) < 20:
        print("Note: the sample is small. Treat these numbers as a first idea, not a proven link.")

    # 1 + 2. Mean scores and correlation
    t = mean_table(df, y)
    if not t.empty:
        print("\n1. Mindset scores: people who plan to leave vs people who plan to stay")
        print(t.to_string())

    # 3. Leave share by level
    b = band_table(df, y)
    if not b.empty:
        print("\n2. Share who plan to leave, by level of the answer")
        print(b.to_string(index=False))

    # 4. Reasons
    for i, (col, title) in enumerate(REASONS.items(), start=3):
        if col not in df.columns:
            continue
        r = reason_table(df, y, col)
        if not r.empty:
            print(f"\n{i}. {title}")
            print(r.to_string())

    print("\nReading the correlation: 0 = no link, +1 = score rises with intent to leave, "
          "-1 = score falls. For example, a negative value for satisfaction means people who "
          "plan to leave are less satisfied.")


if __name__ == "__main__":
    main()
