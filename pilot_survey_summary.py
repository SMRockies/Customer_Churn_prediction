"""
pilot_survey_summary.py - Transparent summary of the primary pilot survey.

The primary Google Form survey has n = 13 responses:
    "No"           -> 9
    "I am not sure" -> 4
    "Yes"          -> 0   (churn intent in the next 6 months)

This survey is qualitative and exploratory ONLY. It is NOT used to train the
model: train.py never reads it, and none of its rows are in model.pkl.
The survey is kept strictly separate from the IBM Telco training data.

Reported qualitative drivers: poor service, better offers, high price.

Usage:
    python pilot_survey_summary.py
    python pilot_survey_summary.py --csv pilot_survey_responses.csv

If a CSV is given (or pilot_survey_responses.csv exists in the folder), it
must have the columns: churn_intent, main_driver (extra columns are ignored).
"""
import argparse
import os

import pandas as pd

PILOT_TOTAL = 13
PILOT_INTENTS = [("No", 9), ("I am not sure", 4), ("Yes", 0)]
QUALITATIVE_DRIVERS = ["Poor service", "Better offers", "High price"]
DEFAULT_CSV = "pilot_survey_responses.csv"


def main():
    ap = argparse.ArgumentParser(description="Summarize the primary pilot survey (n = 13).")
    ap.add_argument("--csv", default=None,
                    help="Optional CSV with columns churn_intent and main_driver")
    args = ap.parse_args()

    csv_path = args.csv if args.csv else (DEFAULT_CSV if os.path.exists(DEFAULT_CSV) else None)
    drivers = pd.Series(dtype="object")

    if csv_path:
        if not os.path.exists(csv_path):
            raise SystemExit(f"CSV not found: {csv_path}")
        df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
        for col in ("churn_intent", "main_driver"):
            if col not in df.columns:
                raise SystemExit(f"Column '{col}' is missing in {csv_path}")
        df["churn_intent"] = df["churn_intent"].str.strip()
        df["main_driver"] = df["main_driver"].str.strip()
        total = len(df)
        counts = df["churn_intent"].value_counts()
        intents = [(label, int(counts.get(label, 0))) for label, _ in PILOT_INTENTS]
        for label, value in counts.items():
            if label not in [name for name, _ in PILOT_INTENTS]:
                intents.append((label, int(value)))
        drivers = df.loc[df["main_driver"] != "", "main_driver"].value_counts()
        source = f"response file: {csv_path}"
    else:
        total = PILOT_TOTAL
        intents = PILOT_INTENTS
        source = "built-in aggregate counts (n = 13); no response CSV found"

    print("PRIMARY PILOT SURVEY SUMMARY (exploratory only - NOT used in model training)")
    print("=" * 76)
    print(f"Source: {source}")
    print(f"Total responses: {total}")
    print("\nChurn intent ('Are you thinking of leaving your provider in the next 6 months?')")
    for label, value in intents:
        share = value / total if total else 0.0
        print(f"  {label:<15} {value:>3}  ({share:.1%})")

    print("\nQualitative drivers reported by responders:")
    if len(drivers):
        for label, value in drivers.items():
            print(f"  {label:<25} {value:>3}")
    else:
        print("  " + ", ".join(QUALITATIVE_DRIVERS))
        print("  (themes reported in the open answers; add a main_driver column to count them)")

    print("\nTransparent wording for the report:")
    print("-" * 76)
    no_n = dict(intents).get("No", 0)
    unsure_n = dict(intents).get("I am not sure", 0)
    yes_n = dict(intents).get("Yes", 0)
    print(
        f"The primary Google Form pilot survey collected {total} responses. "
        f"{no_n} responders ({no_n / total:.1%}) said they were not thinking of leaving, "
        f"{unsure_n} ({unsure_n / total:.1%}) were not sure, and {yes_n} ({yes_n / total:.1%}) "
        "said they were thinking of leaving in the next 6 months. The open answers pointed to "
        "three qualitative drivers: poor service, better offers and high price. "
        "This pilot is exploratory only: with no \"Yes\" responses, churn intent cannot be "
        "modelled or tested statistically from it, so it is kept strictly separate from the "
        "IBM Telco training data and is not used by train.py or stored in model.pkl. "
        "It is used only to add customer-mindset context to the report and to guide the design "
        "of a larger, balanced survey."
    )


if __name__ == "__main__":
    main()
