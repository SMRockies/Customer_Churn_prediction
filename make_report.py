"""
make_report.py - Build Project_Report.docx from the saved results and figures.

Run after:  python train.py --data <csv>
            python evaluate.py --data <csv>
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

OUT = "Project_Report.docx"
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
    h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)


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
    doc.add_picture(path, width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph()
    r = c.add_run(caption)
    r.italic = True
    r.font.size = Pt(9.5)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def table(headers, rows, widths=None, bold_rows=()):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(val))
            if ri in bold_rows:
                run.bold = True
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


# ------------------------------------------------------------------ TITLE
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("Customer Churn Prediction")
r.bold = True
r.font.size = Pt(24)
r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Turning customer signals into proactive retention decisions")
r.italic = True
r.font.size = Pt(12)

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.add_run("Machine Learning Project Report  |  Random Forest, XGBoost and Streamlit  |  December 2026").font.size = Pt(10)

# ------------------------------------------------------------------ 1. PROBLEM
doc.add_heading("1. Problem Statement", level=1)
para(
    "Telecom and subscription companies lose recurring revenue when customers cancel their service. "
    "This loss is called churn. Acquiring a new customer costs about 5 to 7 times more than keeping an "
    "existing one (Gallo, 2014), so every avoided cancellation protects revenue and lowers acquisition "
    "pressure. Most companies study churn after the customer has already left, for example through exit "
    "surveys. That is reactive. A useful retention system must identify risk before the customer leaves, "
    "so that the retention team can act in time."
)
para(
    "This project predicts whether a customer is likely to leave. It is a supervised binary classification "
    "problem. The target variable Churn has two values: 0 means the customer stays, and 1 means the customer "
    "leaves. For each customer record, the model outputs a churn probability between 0 and 1. A probability "
    "above a decision threshold (0.5 by default) gives the class prediction Leave; otherwise the prediction "
    "is Stay."
)
para(
    "The business cost of the two errors is not equal. A false negative (a real churner predicted to stay) "
    "means a lost customer and lost revenue. A false positive (a loyal customer flagged as a risk) means "
    "only the operational cost of an unnecessary retention offer. The project therefore aims for strong "
    "recall (finding real churners), while keeping precision and the overall score (F1) reasonable."
)

# ------------------------------------------------------------------ 2. RESEARCH
doc.add_heading("2. Research Review and Practical Applications", level=1)

doc.add_heading("2.1 What the research literature says", level=2)
bullet(
    "Barsotti et al. (2024) reviewed a decade of telecom churn prediction studies. They report that classic "
    "machine learning models, especially tree ensembles such as Random Forest and gradient boosting, remain "
    "strong on tabular customer data. They also stress that evaluation should reflect business value, not "
    "only statistical fit."
)
bullet(
    "Geiler, Affeldt and Nadif (2022) surveyed machine learning methods for churn prediction across public "
    "datasets. They found no single best algorithm. Data preprocessing, sampling of the minority class and "
    "the choice of evaluation metric have a large effect on the result."
)
bullet(
    "Verbeke et al. (2012) studied churn in eleven real telecom datasets with a profit-driven measure. They "
    "found that a small number of variables is enough to predict churn well, and that oversampling generally "
    "does not improve performance much. This supports a compact feature set and cost-sensitive learning."
)
bullet(
    "Sikri et al. (2024, Scientific Reports) showed on telecom data that ensemble models (Gradient Boosting "
    "and XGBoost) perform better than single models, and that balancing the classes improves churn detection."
)
bullet(
    "Suguna et al. (2025, Scientific Reports) combined SMOTE with ensemble classifiers on imbalanced churn "
    "data. Balanced data improved performance, and ensemble models gave the best F1 scores."
)
bullet(
    "Sana et al. (2022, PLOS ONE) showed that data transformation and feature selection improve AUC and "
    "F-measure of telecom churn models."
)
bullet(
    "Ascarza et al. (2018) argue that retention management needs more than a prediction score. Companies "
    "must also measure whether the retention action changes customer behaviour and creates profit."
)
bullet(
    "Method papers used in the solution: Random Forest (Breiman, 2001), XGBoost (Chen and Guestrin, 2016), "
    "SMOTE (Chawla et al., 2002), SHAP (Lundberg and Lee, 2017) and Optuna (Akiba et al., 2019)."
)

doc.add_heading("2.2 Practical applications and how the approach is implemented", level=2)
para(
    "Churn prediction is used in telecom (proactive retention offers and contract upgrades), in SaaS "
    "(flagging accounts at risk before renewal), in banking (customer retention and service recovery) and in "
    "subscription services such as streaming and insurance. In practice, a model score is combined with a "
    "retention workflow: high-risk customers go to a retention team, get a targeted offer or a service "
    "check, and the outcome is recorded. A field experiment in a B2B wholesale setting showed that "
    "contacting customers with the highest predicted churn probability reduced churn significantly "
    "compared with random targeting (Ascarza et al., 2018; Verbeke et al., 2012)."
)
para("We translated these findings and the project brief into these implementation choices:")
numbered(
    "Use tabular customer account data: tenure, contract type, monthly and total charges, internet and "
    "add-on services, payment method and billing."
)
numbered(
    "Compare a transparent linear baseline (Logistic Regression) with two tree ensembles: Random Forest "
    "(bagging) and XGBoost (boosting). This follows the survey findings that ensembles are strong on "
    "tabular churn data."
)
numbered(
    "Build all preprocessing inside one scikit-learn pipeline (median imputation, standard scaling, one-hot "
    "encoding) so that training and prediction apply exactly the same transformations."
)
numbered(
    "Use a stratified 80/20 train-test split. Handle class imbalance with class weights by default and "
    "offer SMOTE as an option (--imbalance smote), since the literature reports value in both approaches."
)
numbered(
    "Evaluate with accuracy, precision, recall, F1-score and ROC-AUC, plus the confusion matrix. Report the "
    "real outputs of the trained model instead of expected values."
)
numbered(
    "Separate training (train.py, model.pkl) from the user interface (app.py, Streamlit) so that "
    "non-technical users can test customer profiles."
)

# ------------------------------------------------------------------ 3. APPROACH
doc.add_heading("3. Solution Approach", level=1)

doc.add_heading("3.1 Dataset and target variable", level=2)
para(
    "The project uses the public IBM Telco Customer Churn dataset (WA_Fn-UseC_-Telco-Customer-Churn.csv). "
    "It has 7,043 customer rows and 21 columns. The target Churn is Yes/No and is mapped to 1/0. The data is "
    "imbalanced: 5,174 customers stay (73.5%) and 1,869 leave (26.5%) (Figure 1). This imbalance is why "
    "accuracy alone is not enough."
)
figure("figures/churn_distribution.png", "Figure 1. Class distribution of the Telco churn dataset.", 4.8)
para(
    "Data quality: customerID is an identifier and is removed. TotalCharges has 11 blank values in the raw "
    "file; these are converted to numeric and imputed with the median. After cleaning, 19 features remain. "
    "Note: the presentation shows a support-calls field. The Telco dataset has no support-calls column, so "
    "the demo uses only the fields that exist in the data."
)

doc.add_heading("3.2 Data preprocessing pipeline", level=2)
bullet("Clean: remove customerID, parse TotalCharges to numbers, drop rows without a valid target.")
bullet("Encode: map Yes/No and Female/Male fields to 0/1; one-hot encode multi-class fields "
       "(Contract, InternetService, PaymentMethod, add-on services).")
bullet("Scale: median imputation and standardization (StandardScaler) for numeric fields. Tree models do "
       "not need scaling, but the pipeline includes it for the Logistic Regression baseline.")
bullet("Split: stratified 80% training set (5,634 rows) and 20% test set (1,409 rows), random state 42, so "
       "both sets keep the 26.5% churn rate.")
bullet("All steps are wrapped in a scikit-learn Pipeline inside model.pkl, so the Streamlit app re-applies "
       "the same transformations at prediction time.")

doc.add_heading("3.3 Handling class imbalance", level=2)
para(
    "The default strategy is class weighting: class_weight='balanced' for Logistic Regression and Random "
    "Forest, and scale_pos_weight (ratio of non-churners to churners) for XGBoost. The training script also "
    "supports SMOTE through --imbalance smote, which uses imbalanced-learn to create synthetic churn "
    "examples inside the pipeline, and --imbalance none for comparison. The default class-weight setting was "
    "used for the results in this report."
)

doc.add_heading("3.4 Model selection, threshold tuning and training", level=2)
bullet("Logistic Regression: a fast, interpretable linear baseline (max_iter=1000, balanced class weights).")
bullet("Random Forest: 300 bagged decision trees, min_samples_leaf=3, balanced class weights. Bagging "
       "reduces variance and overfitting (Breiman, 2001).")
bullet("XGBoost: 300 boosted trees, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, "
       "scale_pos_weight. Each tree corrects the errors of earlier trees (Chen and Guestrin, 2016).")
para(
    "The training data is split again into a fit set (4,507 rows) and a validation set (1,127 rows), both "
    "stratified. Each model is first trained on the fit set. The decision threshold is then tuned on the "
    "validation set with this rule: choose the threshold that gives the highest recall while precision "
    "stays at 0.50 or more. This raises recall (the share of real churners caught) without allowing too "
    "many false alarms. The tuned thresholds are 0.47 for Logistic Regression, 0.41 for Random Forest and "
    "0.40 for XGBoost. Each model is then refitted on the full training set with its threshold fixed. On "
    "the test set, the model with the best F1-score at its tuned threshold is saved with its schema "
    "metadata and the tuned threshold into model.pkl. The Streamlit app uses this threshold as its default."
)

doc.add_heading("3.5 System architecture", level=2)
bullet("train.py: loads and cleans the CSV, trains the three models, prints test metrics and the confusion "
       "matrix plot, and saves the best pipeline with column defaults and ranges to model.pkl.")
bullet("model.pkl: the serialized fitted pipeline plus metadata (feature columns, category options, "
       "numeric ranges, metrics). Inference loads this file, so no retraining is needed.")
bullet("app.py: Streamlit web interface. It shows key input fields, fills other fields with training "
       "defaults inside an expander, offers two demo presets and a decision-threshold slider, and displays "
       "the churn probability, stay probability, predicted class and a risk message.")
bullet("evaluate.py: loads model.pkl, rebuilds the same test split, and generates the plots, metrics and "
       "demo-profile probabilities used in this report.")

doc.add_heading("3.6 Evaluation metrics", level=2)
bullet("Accuracy: share of all predictions that are correct. It can look high on imbalanced data even when "
       "the model misses most churners.")
bullet("Precision: of the customers flagged as churn, the share that actually churn = TP / (TP + FP).")
bullet("Recall: of all customers that actually churn, the share that the model catches = TP / (TP + FN). "
       "This is the main business priority.")
bullet("F1-score (the combined precision-recall score, also written CF1): the harmonic mean of precision "
       "and recall = 2 x (Precision x Recall) / (Precision + Recall). It is high only when both are good.")
bullet("ROC-AUC: how well the model ranks churners above non-churners across all thresholds (0.5 = random, "
       "1.0 = perfect).")
bullet("Confusion matrix: True Positive (predicted churn, actually churned), True Negative (predicted stay, "
       "actually stayed), False Positive (predicted churn, actually stayed), False Negative (predicted stay, "
       "actually churned).")

# ------------------------------------------------------------------ 4. RESULTS
doc.add_heading("4. Results", level=1)

doc.add_heading("4.1 Model comparison on the test set", level=2)
para(
    "Table 1 and Figure 2 show the measured results on the 1,409 test customers at each model's threshold, "
    "tuned on the validation set."
)
table(
    ["Model", "Threshold", "Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC"],
    [
        ["Logistic Regression", "0.47", "0.727", "0.492", "0.816", "0.614", "0.841"],
        ["Random Forest (selected)", "0.41", "0.735", "0.500", "0.818", "0.621", "0.837"],
        ["XGBoost", "0.40", "0.721", "0.485", "0.829", "0.612", "0.841"],
    ],
    widths=[1.55, 0.72, 0.75, 0.78, 0.72, 0.75, 0.75],
    bold_rows=(1,),
)
para("Table 1. Test-set metrics of the three models at their tuned thresholds.", italic=True, size=9.5).alignment = WD_ALIGN_PARAGRAPH.CENTER
figure("figures/model_comparison.png", "Figure 2. Model comparison at the tuned thresholds: accuracy, precision, recall, F1 and ROC-AUC.", 5.9)
para(
    "Random Forest has the best F1-score (0.621) at its tuned threshold of 0.41, so it was selected and saved "
    "with threshold 0.41 as model.pkl. XGBoost has the highest recall (0.829) but lower precision (0.485) and "
    "F1 (0.612). Logistic Regression reaches F1 0.614 with recall 0.816. For comparison, at the default "
    "threshold of 0.5 the Random Forest had accuracy 0.767, precision 0.545, recall 0.749 and F1 0.631. "
    "Threshold tuning therefore raises recall from 74.9% to 81.8% and lowers accuracy from 76.7% to 73.5%, "
    "which matches the project priority: catch more real churners."
)

doc.add_heading("4.2 Selected model: Random Forest", level=2)
para(
    "On the test set, at the tuned threshold of 0.41, the Random Forest reaches Accuracy = 0.735, "
    "Precision = 0.500, Recall = 0.818, F1-score (CF1) = 0.621 and ROC-AUC = 0.837. The confusion matrix is "
    "shown in Figure 3."
)
figure("confusion_matrix.png", "Figure 3. Confusion matrix of the selected Random Forest on the test set (threshold 0.41).", 4.4)
para(
    "Out of 374 actual churners, the model catches 306 (recall 81.8%) and misses 68 (false negatives). It "
    "flags 306 loyal customers incorrectly (false positives), and it correctly keeps 729 stayers. In "
    "business terms, more than four out of five customers who will leave receive a retention signal in "
    "time. The cost is that 306 of the 612 flagged customers (50%) would receive an unnecessary retention "
    "offer. At the earlier threshold of 0.5 the model caught 280 churners and missed 94, so tuning the "
    "threshold found 26 more churners at the cost of 72 more false alarms. Given the much higher cost of a "
    "lost customer, this trade-off matches the business priority, and the threshold can be changed with "
    "the slider in the app."
)
figure("figures/roc_curve.png", "Figure 4. ROC curve of the selected Random Forest (AUC = 0.837).", 4.3)

doc.add_heading("4.3 Which features drive the predictions", level=2)
para(
    "Figure 5 shows the 15 most important features of the Random Forest, measured by how much each feature "
    "reduces impurity across all trees."
)
figure("figures/feature_importance.png", "Figure 5. Top 15 feature importances of the Random Forest.", 5.4)
para(
    "The strongest signals are Contract_Month-to-month (0.129) and tenure (0.129), followed by TotalCharges "
    "(0.119) and MonthlyCharges (0.094). Customers on two-year contracts, customers with tech support or "
    "online security, and customers who pay by electronic check or use fiber optic without support add "
    "further signal. This matches the project brief and the literature: short tenure, month-to-month "
    "contracts and high charges without support are the main churn indicators. These are associations "
    "learned from historical data, not proof of causation."
)

doc.add_heading("4.4 Live demo profile probabilities", level=2)
para(
    "The Streamlit app was started locally (python -m streamlit run app.py) and served at "
    "http://127.0.0.1:8501. The two profiles from the script were evaluated with model.pkl. Fields not "
    "shown in the preset use the training-data median or mode (for example TotalCharges uses the median "
    "$1,397.48). The app's default threshold is 0.41, tuned on the validation set."
)
table(
    ["Profile", "Key inputs", "Churn probability", "Prediction"],
    [
        ["High-risk", "Tenure 2 months; Month-to-month; $95/month; TechSupport No; Fiber optic; Electronic check",
         "70.9%", "LEAVES (churn risk)"],
        ["Low-risk", "Tenure 48 months; Two-year; $45/month; TechSupport Yes",
         "20.2%", "STAYS (stable)"],
    ],
    widths=[0.8, 2.65, 0.95, 1.2],
)
para("Table 2. Measured churn probabilities for the two demo profiles.", italic=True, size=9.5).alignment = WD_ALIGN_PARAGRAPH.CENTER
para(
    "The model separates the two profiles clearly: 70.9% versus 20.2%. The presentation script expected "
    "more than 75% for the high-risk profile and less than 15% for the low-risk profile. The measured "
    "values differ because (a) the dataset has no support-calls field, so the four support calls in the "
    "script cannot be entered, and (b) all other fields use dataset defaults. As a check, when TotalCharges "
    "is set to a value consistent with the profile (2 x $95 = $190), the high-risk probability rises to "
    "79.3%; for the low-risk profile with 48 x $45 = $2,160 it stays at 20.3%."
)

doc.add_heading("4.5 Limitations", level=2)
bullet("The model is trained and tested on one historical dataset with a random split. A time-based split "
       "would better reflect real deployment on future customers.")
bullet("The dataset has no support-call or ticket history, a signal named in the project brief.")
bullet("The threshold is tuned on one validation split with a fixed precision floor of 0.50. "
       "Cross-validation and a cost-based choice of the threshold could make it more robust.")
bullet("There is no cross-validation and no systematic hyperparameter search yet.")
bullet("Feature importance shows association, not causation, and does not explain individual predictions.")
bullet("The business impact (saved revenue minus retention-offer cost) is not yet calculated as a profit "
       "metric (Verbeke et al., 2012).")

# ------------------------------------------------------------------ 5. CONCLUSION
doc.add_heading("5. Conclusion and Future Work", level=1)
para(
    "This project built an end-to-end churn prediction system with preprocessing, three compared models, "
    "validation-tuned threshold, a saved model artifact and a Streamlit interface. On the 1,409-customer "
    "test set, the selected Random Forest at the tuned threshold of 0.41 achieved accuracy 0.735, precision "
    "0.500, recall 0.818, F1-score (CF1) 0.621 and ROC-AUC 0.837, and it separated the two demo profiles "
    "(70.9% churn risk versus 20.2%). Future work will add "
    "service-interaction data such as support-call counts, tune hyperparameters with Optuna and tune the "
    "threshold with cross-validation for profit, and use SHAP to explain individual predictions. "
    "The next steps also include time-based validation, deployment behind a REST API with Docker, "
    "monitoring for data drift and model performance, and a controlled retention pilot to measure real "
    "uplift and profit."
)

# ------------------------------------------------------------------ REFERENCES
doc.add_heading("6. References", level=1)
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
doc.add_heading("7. Appendix: How to Run the Project", level=1)
for cmd in [
    "Install packages: pip install -r requirements.txt python-docx",
    "Train and save the model: python train.py --data WA_Fn-UseC_-Telco-Customer-Churn.csv",
    "Optional SMOTE run: python train.py --data WA_Fn-UseC_-Telco-Customer-Churn.csv --imbalance smote",
    "Generate plots and demo probabilities: python evaluate.py --data WA_Fn-UseC_-Telco-Customer-Churn.csv",
    "Rebuild this report: python make_report.py",
    "Start the app: streamlit run app.py  (then open http://127.0.0.1:8501)",
]:
    bullet(cmd)

doc.core_properties.title = "Customer Churn Prediction - Project Report"
doc.core_properties.subject = "Machine Learning Project"
try:
    doc.save(OUT)
    print(f"Saved {OUT}")
except PermissionError:
    OUT = OUT.replace(".docx", "_Updated.docx")
    doc.save(OUT)
    print(f"{OUT.replace('_Updated', '')} is open in another program; saved {OUT} instead")
