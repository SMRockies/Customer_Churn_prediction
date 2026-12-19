"""
make_guide.py - Build the updated team speaking guide (Team_Speaking_Guide_Updated.docx).

Updates against the original guide:
  - Imbalance: class weights are the default; SMOTE is optional (--imbalance smote).
  - Threshold: tuned on a validation set (highest recall with precision >= 0.50); saved as app default.
  - Demo: measured probabilities 70.9% (high risk) and 20.2% (low risk); support calls are not in the dataset.
  - Results: measured test metrics are included.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = "Team_Speaking_Guide_Updated.docx"
doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Inches(0.9)
    s.top_margin = s.bottom_margin = Inches(0.8)
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
for lvl, size in [(1, 16), (2, 13)]:
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)


def p(text, bold=False, italic=False):
    par = doc.add_paragraph()
    r = par.add_run(text)
    r.bold = bold
    r.italic = italic
    return par


def b(text):
    return doc.add_paragraph(text, style="List Bullet")


def n(text):
    return doc.add_paragraph(text, style="List Number")


def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = ""
        t.rows[0].cells[i].paragraphs[0].add_run(h).bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = str(v)
    doc.add_paragraph()


t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Customer Churn Prediction — Team Speaking Guide & Project Notes (Updated)")
r.bold = True
r.font.size = Pt(18)
p("This document is the internal speaking script and technical reference for the Customer Churn Prediction "
  "presentation and viva defence. It matches the updated deck (Customer_Churn_Prediction_Updated.pptx) and "
  "the measured results from model.pkl.", italic=True)

doc.add_heading("1. Quick Project Gist (Elevator Pitch)", level=1)
p("Our project is an end-to-end machine learning pipeline that predicts whether a customer is likely to "
  "cancel their subscription or service. It uses historical account behaviour, contract type and service "
  "interactions. It shifts retention from reactive diagnostics to proactive early warnings, so retention "
  "teams can target high-risk accounts before churn occurs. The solution runs as a local Streamlit web app: "
  "non-technical users can enter a customer profile and see the churn probability.")
p("Measured result: the selected Random Forest model reaches recall 81.8%, precision 50.0%, accuracy 73.5%, "
  "F1-score 62.1% and ROC-AUC 0.837 on the test set, using a decision threshold of 0.41 tuned on validation data.",
  bold=True)

doc.add_heading("2. Suggested Team Speaking Split", level=1)
table(["Speaker", "Stage", "Core ownership areas"],
      [["Speaker 1", "Problem & Data", "Business context, cost of churn, dataset schema, target variable."],
       ["Speaker 2", "ML Pipeline", "Preprocessing, encoding, scaling, class imbalance, split, threshold tuning."],
       ["Speaker 3", "Modeling & Code", "Model comparison, evaluation metrics, code structure (train.py, model.pkl)."],
       ["Speaker 4", "UI Demo & Viva Lead", "Live Streamlit walkthrough (app.py), scenario simulations, viva."]])

doc.add_heading("3. Slide-by-Slide Talking Points", level=1)

doc.add_heading("Section A — Problem Statement & Business Context", level=2)
b("Definition of churn: loss of clients or subscribers who stop using the service (telecom, SaaS, banking).")
b("Financial imperative: acquiring a new customer costs about 5 to 7 times more than retaining an existing one. "
  "Churn reduces recurring revenue and raises acquisition cost pressure.")
b("Paradigm shift: exit surveys are reactive. Machine learning gives proactive early warnings.")
b("Presenter cue: \"Instead of asking why our customers left last quarter, our model shows who is on the verge "
  "of leaving tomorrow, so retention teams have time to act.\"")

doc.add_heading("Section B — Dataset & Key Features", level=2)
b("Target variable: Churn (binary: 1 = customer leaves, 0 = customer stays). Dataset: IBM Telco Customer Churn, "
  "7,043 customers, 26.5% churners (1,869 leave, 5,174 stay).")
b("Tenure: months with the company. Lower tenure is linked to higher churn risk.")
b("Contract type: Month-to-month has the highest churn hazard; One-year and Two-year have lower churn.")
b("Monthly charges: high bills without clear value create pricing friction.")
b("Support contacts: frequently mentioned in the brief as a dissatisfaction signal. The Telco dataset does not "
  "have a support-calls column, so the demo profiles use the fields that exist. This is a known data gap.")
b("Payment method and billing: Electronic check users show higher churn than automatic payment users.")
b("Internet and add-ons: Fiber optic without tech support or online security shows higher churn.")

doc.add_heading("Section C — Data Preprocessing & Feature Engineering Pipeline", level=2)
b("Step 1 — Cleaning: remove customerID; parse TotalCharges to numeric (11 blanks imputed with the median).")
b("Step 2 — Categorical encoding: one-hot encoding for multi-class fields; binary mapping for Yes/No and gender.")
b("Step 3 — Feature scaling: standard normalization for numeric fields. Tree models do not need scaling, but the "
  "pipeline includes it for the Logistic Regression baseline.")
b("Step 4 — Train-test split: stratified 80/20 split (5,634 train, 1,409 test), random state 42.")
b("Step 5 — Class imbalance handling: the DEFAULT method is class weights — class_weight='balanced' for Logistic "
  "Regression and Random Forest, and scale_pos_weight for XGBoost. SMOTE is available as an option with "
  "--imbalance smote. The results in this presentation use the default class-weight setting.")
b("Step 6 — Threshold tuning (new): the training set is split again into 4,507 fit rows and 1,127 validation rows. "
  "Each model is trained on the fit split, then the threshold is chosen on the validation set with the rule: "
  "highest recall while precision stays at 0.50 or more. Tuned thresholds: Logistic Regression 0.47, Random Forest "
  "0.41, XGBoost 0.40. Each model is then refitted on the full training set, and the selected model's threshold "
  "(0.41) is saved in model.pkl and becomes the app's default.")
p("Viva note: the earlier deck said SMOTE. The code supports SMOTE, but the default and the measured results use "
  "class weights, so the deck now says class weights with SMOTE as an option.", italic=True)

doc.add_heading("Section D — Model Architecture & Algorithm Selection", level=2)
b("Problem: supervised binary classification on tabular data.")
b("Logistic Regression: transparent linear baseline. Limited by linear decision boundaries.")
b("Random Forest (bagging): many decorrelated trees using bootstrap sampling and random feature subsets. "
  "Reduces variance and resists noise.")
b("XGBoost (gradient boosting): trees built one after another, each correcting errors of earlier trees. Strong "
  "on structured tabular data.")
b("Model selection: on the test set at each model's tuned threshold, Random Forest had the best F1 (0.621), so it "
  "was selected. Logistic Regression had F1 0.614 (recall 0.816). XGBoost had F1 0.612 (recall 0.829).")

doc.add_heading("Section E — System Architecture & Code Walkthrough", level=2)
b("train.py: loads and cleans the CSV, builds the preprocessing pipeline, splits data into fit/validation/test, "
  "trains the three models, tunes the threshold on validation data, refits on the training set, evaluates on the "
  "test set and saves the selected pipeline with its threshold and schema to model.pkl.")
b("model.pkl: serialized model pipeline plus metadata (feature names, category options, ranges, metrics, "
  "threshold 0.41). It decouples training from prediction.")
b("app.py: Streamlit interface. It builds interactive inputs, matches the training schema, loads model.pkl, "
  "uses threshold 0.41 as the default in the slider, and shows the churn probability, stay probability, predicted "
  "class and a risk message.")
b("evaluate.py: rebuilds the test split and produces the report plots and demo probabilities.")

doc.add_heading("Section F — Live UI Demo Script (Step-by-Step)", level=2)
b("Run: streamlit run app.py  (then open http://127.0.0.1:8501).")

doc.add_heading("Test Case 1: High-Risk Profile (measured)", level=2)
b("Inputs: Contract = Month-to-month; Tenure = 2 months; MonthlyCharges = $95.00; TechSupport = No; other fields "
  "at training defaults.")
b("Measured output: churn probability 70.9%; prediction: LEAVES (churn risk), because 70.9% >= threshold 0.41.")
b("Business context: recommend a loyalty discount or priority outreach by a customer success representative.")
b("Note: the original script listed 4 support calls. The dataset has no support-calls field, so this input "
  "cannot be entered. Also, TotalCharges uses the training median ($1,397.48); if set to a realistic 2 x $95 = "
  "$190, the high-risk probability rises to 79.3%.")

doc.add_heading("Test Case 2: Low-Risk Profile (measured)", level=2)
b("Inputs: Contract = Two year; Tenure = 48 months; MonthlyCharges = $45.00; TechSupport = Yes; other fields at "
  "training defaults.")
b("Measured output: churn probability 20.2%; prediction: STAYS (stable), because 20.2% < threshold 0.41.")
b("Business context: the account is stable; a good target for cross-selling premium tiers.")
p("Important: use these measured values (70.9% and 20.2%) in the presentation, not the earlier estimates of "
  ">75% and <15%.", bold=True)

doc.add_heading("Section G — Evaluation Metrics (Explanation & Rationale)", level=2)
b("The accuracy paradox: with 73.5% stay and 26.5% churn, a model that always predicts Stay gets 73.5% accuracy "
  "but catches zero churners.")
b("Precision = TP / (TP + FP). Of customers flagged as churn, the share that really churn.")
b("Recall = TP / (TP + FN). Of all real churners, the share the model catches. Business priority: high recall, "
  "because a missed churner (false negative) is lost revenue.")
b("F1-score (also written CF1) = 2 x Precision x Recall / (Precision + Recall). The combined balance of the two.")
b("ROC-AUC: how well the model ranks churners above non-churners across all thresholds. Measured: 0.837.")
b("Confusion matrix reference: True Positive = predicted churn and churned (caught in time); False Positive = "
  "predicted churn but stayed (unnecessary offer); False Negative = predicted stay but churned (lost customer); "
  "True Negative = predicted stay and stayed.")

doc.add_heading("Measured Results (selected Random Forest)", level=2)
table(["Threshold", "Accuracy", "Precision", "Recall", "F1-score (CF1)", "ROC-AUC"],
      [["0.50 (before tuning)", "0.767", "0.545", "0.749", "0.631", "0.837"],
       ["0.41 (tuned on validation, app default)", "0.735", "0.500", "0.818", "0.621", "0.837"]])
p("Confusion matrix at threshold 0.41 (test set of 1,409 customers): TP = 306, FN = 68, FP = 306, TN = 729. "
  "The model catches 306 of the 374 real churners (81.8%) and misses 68. It flags 306 loyal customers.")
table(["Model", "Tuned threshold", "Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC"],
      [["Logistic Regression", "0.47", "0.727", "0.492", "0.816", "0.614", "0.841"],
       ["Random Forest (selected)", "0.41", "0.735", "0.500", "0.818", "0.621", "0.837"],
       ["XGBoost", "0.40", "0.721", "0.485", "0.829", "0.612", "0.841"]])
p("Validation-set tuning summary (max recall with precision >= 0.50): Logistic Regression 0.47 (validation recall "
  "0.809, precision 0.509); Random Forest 0.41 (0.809, 0.502); XGBoost 0.40 (0.833, 0.501).")

doc.add_heading("4. Viva Defence Q&A Cheat Sheet", level=1)
qa = [
    ("Why Random Forest / XGBoost instead of Linear Regression?",
     "Linear Regression predicts a continuous number, but churn is a discrete class. Logistic Regression handles "
     "classification but assumes a linear boundary. Random Forest and XGBoost capture non-linear thresholds and "
     "feature interactions, such as tenure with contract type and billing, without manual transformations."),
    ("What happens if the model misses a churner vs. falsely flags a loyal customer?",
     "A false negative means a lost customer and lost lifetime value. A false positive means only the cost of an "
     "unnecessary retention offer. The loss of a customer costs much more, so we tune the threshold to raise "
     "recall. We chose the threshold on validation data as the highest recall with precision at 0.50 or more; "
     "the result is 0.41, which raises test recall from 74.9% to 81.8%."),
    ("Why is the app on localhost / Streamlit instead of React/Node?",
     "Streamlit makes it fast to turn a Python model into an interactive app. It removes frontend work and gives "
     "input widgets, data pass-through and direct use of model.pkl. It is good for internal analytics and demos."),
    ("Why save the model as model.pkl?",
     "Serialization separates training from prediction. The app loads the fitted pipeline and threshold in "
     "milliseconds. It does not retrain for every input."),
    ("What is overfitting and how did you prevent it?",
     "Overfitting is memorizing noise in the training data, which gives poor results on new data. We reduce it by "
     "testing on a separate 20% test set, using bagging in Random Forest, limiting leaf size "
     "(min_samples_leaf=3), limiting XGBoost depth (max_depth=4), and tuning the threshold on a validation split "
     "that is separate from the test set."),
    ("Why not use accuracy as the main metric?",
     "The data is imbalanced (73.5% stay, 26.5% churn). A model that always says Stay gets 73.5% accuracy but finds "
     "no churners. Recall, precision and F1 show how well the model finds the churn class."),
    ("Which imbalance method does the code use?",
     "By default, class weights: balanced class weights for Logistic Regression and Random Forest, and "
     "scale_pos_weight for XGBoost. SMOTE is supported through --imbalance smote. The reported results use the "
     "default class-weight setting."),
    ("How would you improve this project for production?",
     "Add service-interaction data such as support-call counts; tune hyperparameters with Optuna and tune the "
     "threshold with cross-validation; add SHAP to explain individual predictions; deploy with Docker behind a "
     "REST API (FastAPI) on cloud; monitor data drift and model performance; run a controlled retention pilot to "
     "measure real uplift and profit."),
]
for i, (q, a) in enumerate(qa, 1):
    p(f"{i}. {q}", bold=True)
    p(a)

doc.core_properties.title = "Customer Churn Prediction - Team Speaking Guide (Updated)"
doc.save(OUT)
print(f"Saved {OUT}")
