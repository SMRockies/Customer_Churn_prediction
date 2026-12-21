"""
make_report.py - Build Project_Report.docx for the Customer Churn Prediction project.

Run after:  python train.py
Then:       python make_report.py

The report embeds the plots from plots/ and leaves [INSERT ...] placeholders in
the results tables so the exact numbers from your final train.py run can be
pasted before submission.
"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

OUT = "Project_Report.docx"
PLOT_DIR = "plots"
DARK = RGBColor(0x1F, 0x3A, 0x5F)
PLACEHOLDER_COLOR = RGBColor(0xB4, 0x23, 0x18)

doc = Document()

# Page and base style
for s in doc.sections:
    s.left_margin = Inches(0.9)
    s.right_margin = Inches(0.9)
    s.top_margin = Inches(0.8)
    s.bottom_margin = Inches(0.8)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)

for lvl, size in [(1, 16), (2, 13)]:
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.color.rgb = DARK


def para(text, bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align:
        p.alignment = align
    return p


def bullet(text):
    return doc.add_paragraph(text, style="List Bullet")


def numbered(text):
    return doc.add_paragraph(text, style="List Number")


def figure(path, caption, width=5.8):
    if not os.path.exists(path):
        print(f"WARNING: missing figure {path} - run: python train.py")
        return
    doc.add_picture(path, width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph()
    r = c.add_run(caption)
    r.italic = True
    r.font.size = Pt(9.5)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(val))
            if str(val).startswith("[INSERT"):
                run.bold = True
                run.font.color.rgb = PLACEHOLDER_COLOR
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


def caption(text):
    p = para(text, italic=True, size=9.5)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def placeholder_note(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = PLACEHOLDER_COLOR
    return p


# ------------------------------------------------------------------ TITLE
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("Customer Churn Prediction")
r.bold = True
r.font.size = Pt(24)
r.font.color.rgb = DARK

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Turning customer signals into proactive retention decisions")
r.italic = True
r.font.size = Pt(12)

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.add_run(
    "Machine Learning Project Report  |  Logistic Regression, Random Forest, "
    "XGBoost and Streamlit  |  December 2026"
).font.size = Pt(10)

# ------------------------------------------------------------------ 1. PROBLEM
doc.add_heading("1. Problem Statement", level=1)
para(
    "Customer churn is the loss of paying customers who cancel or do not renew their service. "
    "For telecom and subscription companies, churn removes recurring revenue, raises the cost of "
    "replacing lost customers and reduces the return on marketing spend. Keeping an existing "
    "customer costs about 5 to 7 times less than acquiring a new one (Gallo, 2014). Every "
    "cancellation prevented therefore protects revenue directly."
)
para(
    "Most firms study churn after the customer has already left, for example through exit "
    "surveys. This is a reactive approach: the company learns why customers left, but only after "
    "the revenue is gone. A proactive approach uses the data already stored in billing and service "
    "systems to estimate the risk that a customer will leave before the cancellation happens. The "
    "retention team can then contact the customer in time with a targeted offer, a service check "
    "or a contract upgrade."
)
para(
    "This project builds a complete proactive retention system: an end-to-end training pipeline "
    "(train.py), a saved model artifact (model.pkl), four presentation plots and an interactive "
    "Streamlit app (app.py) that scores a customer profile and gives a recommended retention "
    "action. Churn prediction is a supervised binary classification problem: the target Churn is "
    "0 when the customer stays and 1 when the customer leaves, and the model outputs a probability "
    "between 0 and 1. A decision threshold converts this probability into a prediction. The two "
    "errors do not have the same business cost: a false negative (a real churner predicted to "
    "stay) means a lost customer and lost revenue, while a false positive (a loyal customer "
    "flagged as a risk) costs only an unnecessary retention offer. The system therefore aims for "
    "high recall (it finds most real churners) while keeping precision and F1 reasonable."
)

# ------------------------------------------------------------------ 2. LITERATURE
doc.add_heading("2. Literature Review & Practical Applications", level=1)

doc.add_heading("2.1 Tree ensembles vs linear baselines on tabular data", level=2)
para(
    "Customer churn data is tabular: a mix of numeric fields (tenure, monthly charges) and "
    "categorical fields (contract type, payment method, add-on services). On this type of data, "
    "the literature compares linear baselines with tree ensembles. Logistic Regression is the "
    "standard transparent baseline. It is fast and easy to interpret, but needs encoded and "
    "scaled inputs, and it can model only a linear decision boundary unless features are added "
    "by hand."
)
para(
    "Tree-based models handle non-linear effects and interactions directly. A Random Forest "
    "(Breiman, 2001) trains many decision trees on bootstrap samples and averages them, which "
    "reduces variance and overfitting, and it provides impurity-based feature importances. "
    "XGBoost (Chen and Guestrin, 2016) is a gradient-boosted ensemble: each new tree corrects the "
    "errors of earlier trees, which usually gives high accuracy on structured data. Recent "
    "surveys show that this family of ensemble models is consistently strong for churn "
    "prediction: Barsotti et al. (2024) reviewed ten years of telecom churn studies and found "
    "tree ensembles to be the leading classic approach, while stressing that evaluation should "
    "reflect business value; Geiler, Affeldt and Nadif (2022) surveyed machine learning methods "
    "across public churn datasets and found no single best algorithm, because preprocessing, "
    "imbalance handling and metric choice strongly affect the outcome."
)
para(
    "Class imbalance is central in churn work, because churners are a minority class. Accuracy "
    "alone is misleading on imbalanced data: a model that predicts that every customer stays can "
    "show high accuracy while catching no churners at all. The literature therefore reports "
    "precision, recall, the F1-score and the ROC curve. Class weighting and resampling such as "
    "SMOTE (Chawla et al., 2002) are the common remedies, with reported gains in F1-score for "
    "balanced ensembles (Sikri et al., 2024; Suguna et al., 2025). Verbeke et al. (2012) added a "
    "profit-driven evaluation on eleven telecom datasets and found that a small set of variables "
    "can predict churn well, and that oversampling often adds little over cost-sensitive "
    "learning. Sana et al. (2022) showed that data transformation and feature selection improve "
    "AUC and F-measure. Ascarza et al. (2018) note that a churn score alone is not enough: "
    "retention management must also measure whether the retention action changes behaviour and "
    "creates profit."
)

doc.add_heading("2.2 Practical applications", level=2)
para(
    "In telecom, churn models feed proactive retention campaigns: high-risk customers receive a "
    "targeted discount, a free support check or a contract upgrade before they cancel. In "
    "SaaS (software as a service), the same logic flags accounts at risk before renewal and "
    "triggers a customer-success contact. In banking and financial services, churn scores "
    "support service recovery, product offers and retention pricing for customers who show "
    "reduced engagement. The common workflow is: score every customer, assign a risk band, "
    "route each band to an action, and record the outcome. Field evidence in a business-to-business "
    "setting showed that contacting the customers with the highest predicted churn risk reduced "
    "churn more than random targeting (Ascarza et al., 2018)."
)
para(
    "This project translates those findings into these implementation choices:"
)
numbered(
    "Use tabular account data from the IBM Telco dataset: contract, tenure, charges, internet and "
    "add-on services, payment method and billing."
)
numbered(
    "Compare a transparent linear baseline (Logistic Regression) with two tree ensembles: Random "
    "Forest and XGBoost."
)
numbered(
    "Put all preprocessing (median imputation, scaling, one-hot encoding) inside one "
    "scikit-learn pipeline, so that training and the web app apply exactly the same steps."
)
numbered(
    "Handle class imbalance with class weights (class_weight='balanced' for Logistic Regression "
    "and Random Forest, scale_pos_weight for XGBoost), with SMOTE available as an option."
)
numbered(
    "Evaluate on a stratified 80/20 train-test split with Accuracy, Precision, Recall, F1-Score, "
    "ROC-AUC and the confusion matrix, and select the model by F1-Score with Recall as the "
    "tie-breaker."
)
numbered(
    "Separate model training (train.py, model.pkl) from the user interface (app.py) so a "
    "non-technical user can test customer profiles instantly."
)

# ------------------------------------------------------------------ 3. APPROACH
doc.add_heading("3. Solution Approach", level=1)

doc.add_heading("3.1 Dataset & Features", level=2)
para(
    "The main dataset is the public IBM Telco Customer Churn dataset "
    "(WA_Fn-UseC_-Telco-Customer-Churn.csv). It has 7,043 customer rows and 21 columns. The "
    "target Churn is Yes/No and is mapped to 1/0. The classes are imbalanced: 5,174 customers "
    "stay (73.5%) and 1,869 leave (26.5%) (Figure 1). This imbalance is why accuracy alone is "
    "not enough to judge a churn model."
)
figure(os.path.join(PLOT_DIR, "churn_distribution.png"),
       "Figure 1. Class distribution of the IBM Telco churn dataset (n = 7,043).", 4.8)
para(
    "After removing the identifier customerID, 19 features remain. They fall into four groups:"
)
bullet(
    "Customer profile: gender, SeniorCitizen, Partner, Dependents."
)
bullet(
    "Account: tenure (months), Contract (month-to-month, one year, two year), PaperlessBilling, "
    "PaymentMethod."
)
bullet(
    "Services and support: PhoneService, MultipleLines, InternetService, OnlineSecurity, "
    "OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies."
)
bullet(
    "Charges: MonthlyCharges and TotalCharges."
)
para(
    "Data quality checks found 11 blank TotalCharges values (new customers with zero tenure) and "
    "no missing values in other columns. The Telco dataset has no support-call count column, so "
    "support-related details are represented by the available service fields (TechSupport, "
    "OnlineSecurity and DeviceProtection)."
)
para(
    "Primary pilot survey: a short Google Form survey with only 13 responses (n = 13) was also "
    "collected to add customer-mindset context. Nine responders (69.2%) said they were not "
    "thinking of leaving their provider in the next 6 months, four (30.8%) were not sure, and "
    "none (0) said yes. The open answers pointed to three qualitative drivers: poor service, "
    "better offers and high price. The survey is exploratory only and is kept strictly separate "
    "from model training: train.py does not read it, and its rows are not in model.pkl. It is "
    "discussed in Section 4.6."
)

doc.add_heading("3.2 Data Preprocessing & Feature Engineering", level=2)
para("All preparation steps are automatic and reproducible:")
bullet(
    "Clean: remove customerID; convert TotalCharges to numeric (blank strings become missing "
    "values); map Churn Yes/No to 1/0; drop rows with no valid target."
)
bullet(
    "Encode: map binary Yes/No fields and Female/Male to 0/1; one-hot encode the multi-class "
    "fields (Contract, InternetService, PaymentMethod and the add-on services) with "
    "OneHotEncoder(handle_unknown='ignore')."
)
bullet(
    "Impute and scale: numeric fields pass through median imputation (SimpleImputer with "
    "strategy='median') and StandardScaler. Scaling is needed for Logistic Regression; the tree "
    "models are scale-invariant, but they use the same pipeline for consistency."
)
bullet(
    "Wrap: all preprocessing and the classifier live in one scikit-learn Pipeline, so model.pkl "
    "contains the complete preprocessing plus model and the app applies the same transformations "
    "at prediction time."
)
bullet(
    "Split: stratified 80/20 train-test split (5,634 training rows, 1,409 test rows, random "
    "state 42), so both sets keep the 26.5% churn rate. From the training set, a further "
    "stratified 20% slice (1,127 rows) is used as validation data only for tuning the decision "
    "threshold; models are refitted on all 5,634 training rows afterwards."
)
para(
    "Class imbalance is handled with class weights: class_weight='balanced' for Logistic "
    "Regression and Random Forest, and scale_pos_weight (the ratio of stayers to churners) for "
    "XGBoost. SMOTE oversampling is available with --imbalance smote, and --imbalance none turns "
    "weighting off for comparison. The default class-weight setting is used for the reported "
    "results."
)
para(
    "Threshold tuning: for each model, the threshold is chosen on the validation slice with this "
    "rule: highest recall while precision stays at 0.50 or more (if no threshold meets the "
    "precision floor, the best F2 score is used, which weights recall more than precision). Each "
    "model is then refitted on the full training set with its tuned threshold fixed. This raises "
    "recall (more real churners caught) at the cost of more false alarms, which matches the "
    "business priority. The tuned thresholds and the test metrics at both the tuned threshold "
    "and the default 0.50 are printed by train.py."
)

doc.add_heading("3.3 Model Selection & System Architecture", level=2)
para("Three models are trained and compared (Table 1).")
table(
    ["Model", "Type", "Key settings"],
    [
        ["Logistic Regression", "Linear baseline",
         "max_iter=1000, class_weight='balanced'"],
        ["Random Forest", "Bagging ensemble (300 trees)",
         "min_samples_leaf=3, class_weight='balanced', random_state=42"],
        ["XGBoost", "Gradient-boosted ensemble (300 trees)",
         "max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, "
         "scale_pos_weight, eval_metric='logloss', random_state=42"],
    ],
    widths=[1.25, 1.75, 3.65],
)
caption("Table 1. Models compared in train.py.")
para(
    "Model selection rule: every model is scored on the 1,409-customer test set with Accuracy, "
    "Precision, Recall, F1-Score, ROC-AUC and the confusion-matrix values. train.py selects the "
    "model with the highest test F1-Score, using Recall as the tie-breaker, and saves that full "
    "pipeline with joblib as model.pkl. The file also stores metadata used by the app: feature "
    "columns, category options, numeric ranges, training defaults, the tuned threshold and the "
    "metrics table."
)
para("System architecture and data flow:")
bullet(
    "train.py: loads and cleans the CSV (it stops with a download command if the file is "
    "missing), builds the preprocessing pipeline, splits the data, trains the three models, "
    "tunes and applies the thresholds, prints the summary table, and automatically writes "
    "plots/confusion_matrix.png, plots/feature_importance.png, plots/model_comparison.png, "
    "plots/roc_curve.png (plus plots/churn_distribution.png)."
)
bullet(
    "model.pkl: the serialized best pipeline plus metadata. Inference only loads this file, so "
    "no retraining is needed and the app starts instantly."
)
bullet(
    "app.py: Streamlit web app. It loads model.pkl, shows clean input widgets (contract type, "
    "tenure, monthly and total charges, internet/phone services, support-related fields, payment "
    "method, paperless billing, customer details), two ready-to-test demo profiles in the "
    "sidebar, a decision-threshold slider, and the prediction: a 'Churn Risk' or 'Customer "
    "Retained' badge, the exact probability percentage and a brief recommended retention action."
)
bullet(
    "evaluate.py: optional helper that refreshes results.txt from model.pkl for copying numbers "
    "into this report."
)
bullet(
    "pilot_survey_summary.py: optional helper that summarises the 13-response primary Google "
    "Form survey and prints transparent wording. It is separate from training and is never read "
    "by train.py."
)

# ------------------------------------------------------------------ 4. RESULTS
doc.add_heading("4. Results & Evaluation", level=1)

doc.add_heading("4.1 Model Comparison on the Test Set", level=2)
para(
    "All results below are measured on the 1,409 test customers at each model's tuned validation "
    "threshold. Paste the exact values from the final summary table printed by train.py into the "
    "highlighted placeholders before submission."
)
table(
    ["Model", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"],
    [
        ["Logistic Regression", "[INSERT ACCURACY]", "[INSERT PRECISION]", "[INSERT RECALL]",
         "[INSERT F1]", "[INSERT ROC-AUC]"],
        ["Random Forest", "[INSERT ACCURACY]", "[INSERT PRECISION]", "[INSERT RECALL]",
         "[INSERT F1]", "[INSERT ROC-AUC]"],
        ["XGBoost", "[INSERT ACCURACY]", "[INSERT PRECISION]", "[INSERT RECALL]",
         "[INSERT F1]", "[INSERT ROC-AUC]"],
    ],
    widths=[1.35, 1.05, 1.05, 0.95, 0.9, 0.95],
)
caption("Table 2. Test-set metrics of the three models at their tuned validation thresholds "
        "(values from the train.py summary table).")
placeholder_note(
    "Note: placeholders are shown in colour. Paste the values printed by train.py on the final "
    "run, and mark the selected model (highest F1-Score, Recall as tie-breaker) in the table."
)
para(
    "Table 2 compares the linear baseline with the two tree ensembles. The pipeline selects the "
    "model with the best F1-Score on the test set (Recall breaks ties) and saves it as model.pkl; "
    "train.py prints the selected model name and its threshold. Accuracy is reported for "
    "completeness, but F1-Score and Recall carry more weight here, because the churn class is "
    "the minority class and missing a churner is the costlier error. The script also prints a "
    "second table at the default threshold of 0.50 for comparison with the tuned threshold."
)
figure(os.path.join(PLOT_DIR, "model_comparison.png"),
       "Figure 2. Model comparison on the test set: Accuracy, Precision, Recall and F1-Score "
       "for all three models (plots/model_comparison.png).", 5.9)
table(
    ["Model", "TP (caught churners)", "FN (missed churners)", "FP (wasted outreach)",
     "TN (correctly kept)"],
    [
        ["Logistic Regression", "[INSERT TP]", "[INSERT FN]", "[INSERT FP]", "[INSERT TN]"],
        ["Random Forest", "[INSERT TP]", "[INSERT FN]", "[INSERT FP]", "[INSERT TN]"],
        ["XGBoost", "[INSERT TP]", "[INSERT FN]", "[INSERT FP]", "[INSERT TN]"],
    ],
    widths=[1.35, 1.15, 1.2, 1.2, 1.25],
)
caption("Table 3. Confusion-matrix values on the test set for each model at its tuned threshold "
        "(from the train.py summary table).")

doc.add_heading("4.2 Confusion Matrix and Error Analysis", level=2)
para(
    "Figure 3 shows the confusion matrix of the selected model on the test set. The business "
    "meaning of each cell is:"
)
bullet("True Positive (TP): customer actually left and the model flagged Churn Risk.")
bullet("False Negative (FN): customer actually left but the model predicted to stay - a lost "
       "customer and lost revenue.")
bullet("False Positive (FP): loyal customer flagged as Churn Risk - the cost of an unnecessary "
       "retention offer.")
bullet("True Negative (TN): loyal customer correctly predicted to stay.")
figure(os.path.join(PLOT_DIR, "confusion_matrix.png"),
       "Figure 3. Confusion matrix of the selected model on the test set at its tuned threshold "
       "(plots/confusion_matrix.png).", 4.3)
para(
    "The tuned threshold deliberately favours recall: the model catches more real churners and "
    "accepts more false alarms in return. For a retention team, the practical question is "
    "whether the extra retained customers are worth the extra outreach cost. Because the "
    "offered retention action is cheap compared with lost lifetime revenue, this trade-off "
    "matches the proactive-retention goal of the project. The threshold slider in the app lets "
    "the user test a stricter or looser setting without retraining."
)

doc.add_heading("4.3 Feature Importance", level=2)
para(
    "Figure 4 shows the 15 most important features of the selected tree-based model, measured by "
    "how much each encoded feature reduces impurity across all trees. In this build the "
    "strongest signals are contract type (month-to-month versus one-year and two-year), tenure, "
    "TotalCharges and MonthlyCharges, followed by service and support fields such as TechSupport, "
    "OnlineSecurity, InternetService (fiber optic) and PaymentMethod (electronic check). This "
    "matches the literature and the project brief: short-tenure, month-to-month customers on "
    "high charges without support are the main churn indicators. These are associations learned "
    "from historical data, not proof of cause and effect."
)
figure(os.path.join(PLOT_DIR, "feature_importance.png"),
       "Figure 4. Top 15 feature importances of the selected model "
       "(plots/feature_importance.png).", 5.4)

doc.add_heading("4.4 ROC Curve and Ranking Quality", level=2)
para(
    "The ROC curve (receiver operating characteristic) plots the true positive rate (recall) "
    "against the false positive rate at every possible threshold. The area under the curve (AUC) "
    "measures how well the model ranks churners above non-churners: 0.5 is random guessing and "
    "1.0 is perfect. Figure 5 shows the ROC curves of all three models on the test set with "
    "their AUC values. The tuned threshold and the AUC answer different questions: AUC measures "
    "ranking quality across all thresholds, while the confusion matrix and the F1-Score measure "
    "the single operating point chosen for the business (catch churners without too many false "
    "alarms)."
)
figure(os.path.join(PLOT_DIR, "roc_curve.png"),
       "Figure 5. ROC curves and AUC of the three models on the test set "
       "(plots/roc_curve.png).", 4.6)

doc.add_heading("4.5 Streamlit UI Demo Findings", level=2)
para(
    "The app was launched locally with streamlit run app.py and served at "
    "http://127.0.0.1:8501. It loads model.pkl directly, so it starts without retraining. The "
    "input area is split into 'Account & contract', 'Internet, support & add-on services' and a "
    "collapsed 'Customer details' section. The sidebar holds the demo-profile selector and the "
    "decision-threshold slider (default = the tuned threshold saved in model.pkl)."
)
para(
    "After pressing 'Predict churn risk', the app shows a coloured badge, the exact churn "
    "probability percentage, the stay probability, a progress bar and a short recommended "
    "retention action. The two ready-to-test demo profiles gave these results:"
)
bullet(
    "Demo 1 - High-risk (new customer, 2 months, month-to-month contract, $95/month, fiber "
    "optic, no tech support, electronic check): churn probability [INSERT HIGH-RISK PROBABILITY]. "
    "The app shows the red 'Churn Risk' badge and advises high-risk action: call the customer "
    "within 24-48 hours, offer a targeted discount or contract upgrade, and check open service "
    "problems with support."
)
bullet(
    "Demo 2 - Low-risk (loyal customer, 48 months, two-year contract, $45/month, DSL, tech "
    "support and online security enabled): churn probability [INSERT LOW-RISK PROBABILITY]. The "
    "app shows the green 'Customer Retained' badge and advises no urgent action, with normal "
    "engagement and loyalty benefits at renewal."
)
placeholder_note(
    "Note: run the two demo profiles in the app on the final build and paste the two "
    "probabilities shown on screen into the placeholders above."
)

doc.add_heading("4.6 Pilot Survey Insights (n = 13)", level=2)
para(
    "The primary Google Form pilot survey collected 13 responses. It asked customers about their "
    "intent to leave in the next 6 months and about what drives that feeling. Table 4 shows the "
    "churn-intent answers."
)
table(
    ["Churn intent (next 6 months)", "Responses", "Share"],
    [
        ["No", "9", "69.2%"],
        ["I am not sure", "4", "30.8%"],
        ["Yes", "0", "0.0%"],
        ["Total", "13", "100.0%"],
    ],
    widths=[2.6, 1.2, 1.2],
)
caption("Table 4. Pilot survey churn-intent answers (primary Google Form survey).")
para(
    "Qualitative drivers: the open answers pointed to three recurring themes - poor service, "
    "better offers and high price. These themes match the churn drivers reported in the "
    "literature (price sensitivity, service quality and competitive offers) and they are "
    "consistent with the strongest features of the Telco model (contract type, charges, support "
    "and internet service)."
)
para(
    "Limitations of the pilot: the sample is small (n = 13) and it contains zero 'Yes' "
    "responses, so the survey shows no positive churn-intent cases. It therefore cannot support "
    "a churn-rate estimate, a classifier or a statistical test of the link between mindset and "
    "leaving. For transparency, the survey is kept strictly separate from model training: "
    "train.py does not read these responses and they are not stored in model.pkl. It is used "
    "only as exploratory, qualitative evidence of how customers think, and as a lesson for the "
    "next survey round (larger sample, balanced intent groups, clearer wording of the intent "
    "question)."
)

doc.add_heading("4.7 Limitations", level=2)
bullet(
    "The model is trained and tested on one historical dataset with a random split; a "
    "time-based split would better reflect deployment on future customers."
)
bullet(
    "The Telco data has no support-call or ticket history, so service-experience signals are "
    "limited to the available service fields."
)
bullet(
    "The primary pilot survey (n = 13) has no 'Yes' responses and is exploratory only; it is "
    "not used in training."
)
bullet(
    "The threshold is tuned on a single validation slice with a fixed precision floor of 0.50; "
    "cross-validation and a cost-based threshold could make it more robust."
)
bullet(
    "There is no systematic hyperparameter search yet, and feature importance shows association, "
    "not causation, and does not explain individual predictions."
)
bullet(
    "Business impact (saved revenue minus retention-offer cost) is not yet calculated as a "
    "profit metric (Verbeke et al., 2012)."
)

# ------------------------------------------------------------------ 5. CONCLUSION
doc.add_heading("5. Conclusion & Future Work", level=1)
para(
    "This project delivered an end-to-end churn prediction system: a reproducible training "
    "pipeline that cleans the IBM Telco data, compares Logistic Regression, Random Forest and "
    "XGBoost, tunes the decision threshold on validation data and saves the best pipeline as "
    "model.pkl, plus a Streamlit app that turns a customer profile into a churn probability, a "
    "Churn Risk or Customer Retained badge and a recommended retention action. The pipeline also "
    "writes the presentation plots to plots/ and prints a clean summary table, while the "
    "13-response pilot survey is kept separate as exploratory evidence of customer mindset. "
    "Future work will add SHAP explainability for individual predictions and Optuna or "
    "GridSearchCV hyperparameter tuning, then package the app with Docker and FastAPI for cloud "
    "deployment with drift monitoring, and collect a larger, balanced primary survey sample "
    "with enough 'Yes' responses to analyse the links between mindset and churn statistically."
)

# ------------------------------------------------------------------ REFERENCES
doc.add_heading("References", level=1)
refs = [
    "Akiba, T., Sano, S., Yanase, T., Ohta, T., & Koyama, M. (2019). Optuna: A Next-generation "
    "Hyperparameter Optimization Framework. Proceedings of KDD 2019.",
    "Ascarza, E., Neslin, S. A., Netzer, O., Anderson, Z., Fader, P. S., Gupta, S., Hardie, B. G. S., "
    "Lemmens, A., Libai, B., Neal, D., Provost, F., & Schrift, R. (2018). In Pursuit of Enhanced Customer "
    "Retention Management: Review, Key Issues, and Future Directions. Customer Needs and Solutions, 5, "
    "65-81. https://doi.org/10.1007/s40547-017-0080-0",
    "Barsotti, A., Gianini, G., Mio, C., Lin, J., Babbar, H., Singh, A., Taher, F., & Damiani, E. (2024). "
    "A Decade of Churn Prediction Techniques in the TelCo Domain: A Survey. SN Computer Science, 5, 404. "
    "https://doi.org/10.1007/s42979-024-02722-7",
    "Breiman, L. (2001). Random Forests. Machine Learning, 45, 5-32. https://doi.org/10.1023/A:1010933404324",
    "Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority "
    "Over-sampling Technique. Journal of Artificial Intelligence Research, 16, 321-357.",
    "Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of KDD 2016, "
    "785-794.",
    "Gallo, A. (2014, October 29). The Value of Keeping the Right Customers. Harvard Business Review. "
    "https://hbr.org/2014/10/the-value-of-keeping-the-right-customers",
    "Geiler, L., Affeldt, S., & Nadif, M. (2022). A survey on machine learning methods for churn "
    "prediction. International Journal of Data Science and Analytics, 14, 217-242. "
    "https://doi.org/10.1007/s41060-022-00312-5",
    "Lundberg, S. M., & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. "
    "Advances in Neural Information Processing Systems 30 (NeurIPS 2017).",
    "Sana, J. K., Abedin, M. Z., Rahman, M. S., & Rahman, M. S. (2022). A novel customer churn prediction "
    "model for the telecommunication industry using data transformation methods and feature selection. "
    "PLoS ONE, 17(12), e0278095. https://doi.org/10.1371/journal.pone.0278095",
    "Sikri, A., Jameel, R., Idrees, S. M., & Kaur, H. (2024). Enhancing customer retention in telecom "
    "industry with machine learning driven churn prediction. Scientific Reports, 14, 13097. "
    "https://doi.org/10.1038/s41598-024-63750-0",
    "Suguna, R., Suriya Prakash, J., Aditya Pai, H., Mahesh, T. R., Vinoth Kumar, V., & Yimer, T. E. "
    "(2025). Mitigating class imbalance in churn prediction with ensemble methods and SMOTE. Scientific "
    "Reports, 15, 16256. https://doi.org/10.1038/s41598-025-01031-0",
    "Verbeke, W., Dejaeger, K., Martens, D., Hur, J., & Baesens, B. (2012). New insights into churn "
    "prediction in the telecommunication sector: A profit driven data mining approach. European Journal "
    "of Operational Research, 218(1), 211-229.",
]
for ref in refs:
    p = doc.add_paragraph(ref)
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.35)
    p.paragraph_format.space_after = Pt(4)
    for run in p.runs:
        run.font.size = Pt(9.5)

# ------------------------------------------------------------------ APPENDIX
doc.add_heading("Appendix: How to Run the Project", level=1)
bullet("Install dependencies: pip install -r requirements.txt")
bullet(
    "Dataset: WA_Fn-UseC_-Telco-Customer-Churn.csv (IBM Telco). If it is missing, train.py "
    "prints this fallback command: curl -L -o WA_Fn-UseC_-Telco-Customer-Churn.csv "
    "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
)
bullet("Train, compare, plot and save the model: python train.py")
bullet("Optional: refresh results.txt: python evaluate.py")
bullet("Start the app: streamlit run app.py (then open http://127.0.0.1:8501)")
bullet("Summarize the primary pilot survey (not used in training): python pilot_survey_summary.py")
bullet("Rebuild this report: python make_report.py")

doc.core_properties.title = "Customer Churn Prediction - Project Report"
doc.core_properties.subject = "Machine Learning Project"
try:
    doc.save(OUT)
    print(f"Saved {OUT}")
except PermissionError:
    OUT = OUT.replace(".docx", "_Updated.docx")
    doc.save(OUT)
    print(f"{OUT.replace('_Updated', '')} is open in another program; saved {OUT} instead")
