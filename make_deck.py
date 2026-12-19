"""
make_deck.py - Build the updated presentation (Customer_Churn_Prediction_Updated.pptx).

The text is taken from the original deck with these corrections:
  - Slide 5: class weights are the default imbalance method; SMOTE is optional.
  - Slide 8: demo numbers are the measured model probabilities (70.9% and 20.2%).
  - Slide 10: threshold is tuned on validation data (0.41); measured metrics are shown.
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUT = "Customer_Churn_Prediction_Updated.pptx"

NAVY = RGBColor(0x0F, 0x22, 0x3D)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
TEAL = RGBColor(0x14, 0x8F, 0x8A)
ORANGE = RGBColor(0xE8, 0x7C, 0x2B)
RED = RGBColor(0xC0, 0x39, 0x2B)
GREEN = RGBColor(0x1E, 0x7B, 0x45)
LIGHT = RGBColor(0xF2, 0xF5, 0xF9)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x55, 0x60, 0x6E)
DARK = RGBColor(0x1B, 0x25, 0x33)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def tb(slide, x, y, w, h, text="", size=14, bold=False, color=DARK,
       align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, spacing=1.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.03)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        r.font.name = "Calibri"
    return box


def rect(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    sh.shadow.inherit = False
    return sh


def new_slide(label="", title="", subtitle="", dark=False):
    slide = prs.slides.add_slide(BLANK)
    rect(slide, 0, 0, 13.333, 7.5, NAVY if dark else LIGHT)
    if not dark:
        rect(slide, 0, 0, 13.333, 0.12, TEAL)
        tb(slide, 0.6, 0.38, 9, 0.35, label, 12, True, TEAL)
        tb(slide, 0.6, 0.72, 12.1, 0.7, title, 30, True, NAVY)
        if subtitle:
            tb(slide, 0.6, 1.42, 12.1, 0.4, subtitle, 14, False, GREY)
    return slide


def card(slide, x, y, w, h, head, body, head_color=BLUE, body_size=12.5):
    rect(slide, x, y, w, h, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
    rect(slide, x, y, 0.08, h, head_color)
    tb(slide, x + 0.22, y + 0.14, w - 0.35, 0.4, head, 11, True, head_color)
    tb(slide, x + 0.22, y + 0.52, w - 0.35, h - 0.62, body, body_size, False, DARK, spacing=1.05)


def page_num(slide, n):
    tb(slide, 12.2, 7.05, 0.8, 0.3, f"{n:02d}", 10, True, GREY, PP_ALIGN.RIGHT)


# ---------------------------------------------------------------- SLIDE 1
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0, 0, 0.35, 7.5, TEAL)
rect(s, 0.9, 1.6, 1.6, 0.06, ORANGE)
tb(s, 0.9, 1.0, 8, 0.4, "MACHINE LEARNING PROJECT / 2026", 13, True, TEAL)
tb(s, 0.9, 1.9, 11.5, 1.0, "CUSTOMER CHURN PREDICTION", 46, True, WHITE)
tb(s, 0.9, 3.05, 11.5, 0.5, "Turning customer signals into proactive retention decisions", 20, False, RGBColor(0xCF, 0xDA, 0xE6))
tb(s, 0.9, 4.2, 11, 0.45, "Random Forest  •  XGBoost  •  Streamlit", 16, True, RGBColor(0x9F, 0xD8, 0xD5))
tb(s, 0.9, 6.4, 8, 0.4, "PROJECT PRESENTATION", 12, True, RGBColor(0x8A, 0x9B, 0xAF))

# ---------------------------------------------------------------- SLIDE 2
s = new_slide("01 / BUSINESS CONTEXT", "Why predict customer churn?",
              "A retention system is most useful when it identifies risk before a customer leaves.")
card(s, 0.6, 2.1, 3.9, 2.1, "BUSINESS REALITY",
     "Acquisition pressure\nAcquiring a new customer can cost 5–7× more than retaining an existing one.", TEAL, 13)
card(s, 4.7, 2.1, 3.9, 2.1, "FINANCIAL IMPACT",
     "Recurring revenue risk\nUnexpected cancellations reduce recurring income and increase acquisition cost.", ORANGE, 13)
card(s, 8.8, 2.1, 3.9, 2.1, "OPPORTUNITY",
     "Earlier intervention\nA risk score lets retention teams prioritise outreach, service recovery or relevant offers.", BLUE, 13)
rect(s, 0.6, 4.6, 12.1, 1.9, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
tb(s, 0.9, 4.75, 11.5, 0.35, "FROM REACTIVE TO PROACTIVE", 12, True, TEAL)
tb(s, 0.9, 5.2, 5.5, 0.9, "Exit survey\nUnderstand after cancellation", 15, False, GREY)
tb(s, 6.6, 5.2, 0.6, 0.5, "→", 24, True, ORANGE)
tb(s, 7.3, 5.2, 5.3, 0.9, "Risk prediction\nAct before cancellation", 15, True, NAVY)
page_num(s, 2)

# ---------------------------------------------------------------- SLIDE 3
s = new_slide("02 / PROBLEM FRAMING", "What exactly are we predicting?",
              "Customer churn is a binary classification problem.")
card(s, 0.6, 2.1, 3.9, 3.2, "TARGET VARIABLE / CHURN",
     "Will this customer leave?\n\nThe model learns patterns from historical account behaviour, contract details and service interactions.", TEAL, 13)
card(s, 4.7, 2.1, 3.9, 3.2, "TWO POSSIBLE OUTPUTS",
     "0 = CUSTOMER STAYS\n\n1 = CUSTOMER LEAVES\n\nThe output score is a churn probability between 0 and 1.", BLUE, 13)
card(s, 8.8, 2.1, 3.9, 3.2, "MODEL OUTPUT",
     "70.9%\n\nMeasured churn probability for a high-risk profile (2 months, Month-to-month, $95, no tech support).", ORANGE, 13)
tb(s, 0.6, 5.7, 12.1, 0.9,
   "The label is set by a decision threshold. The tuned default is 0.41: a score of 0.41 or more predicts Leave.",
   14, True, NAVY)
page_num(s, 3)

# ---------------------------------------------------------------- SLIDE 4
s = new_slide("03 / DATASET & SIGNALS", "Signals that may indicate churn risk",
              "Six input signals from the project brief. The IBM Telco dataset provides most of them.")
signals = [
    ("TENURE", "Shorter customer history can indicate weaker commitment."),
    ("CONTRACT TYPE", "Month-to-month plans have less commitment than fixed-term plans."),
    ("MONTHLY CHARGES", "Higher bills can create pricing friction when value is unclear."),
    ("SUPPORT CONTACTS", "Repeated calls or unresolved tickets can signal dissatisfaction. Not a column in the Telco dataset."),
    ("PAYMENT METHOD", "Payment behaviour may correlate with account stability."),
    ("SERVICE ADD-ONS", "Internet and support add-ons can distinguish service experiences."),
]
for i, (h, b) in enumerate(signals):
    col, row = i % 3, i // 3
    card(s, 0.6 + col * 4.12, 2.05 + row * 1.85, 3.92, 1.65, h, b, TEAL if row == 0 else BLUE, 12)
tb(s, 0.6, 6.0, 12.1, 0.5,
   "Important: feature associations are not proof of causation. Validate them against the actual dataset.",
   12, True, ORANGE)
page_num(s, 4)

# ---------------------------------------------------------------- SLIDE 5
s = new_slide("04 / DATA PREPARATION", "From raw records to model-ready features",
              "One reproducible pipeline is used for training and for the Streamlit app.")
steps = [
    ("01  CLEAN", "Remove customerID; parse TotalCharges; handle missing values (median)."),
    ("02  ENCODE", "One-hot encode multi-class categories; map binary Yes/No fields to 0/1."),
    ("03  SCALE", "Standardize continuous fields for the Logistic Regression baseline."),
    ("04  SPLIT", "Stratified 80/20 train-test split; then 80/20 fit-validation split for threshold tuning."),
    ("05  BALANCE", "Class weights are the default: balanced weights for LR and Random Forest, scale_pos_weight for XGBoost. SMOTE is an option: --imbalance smote."),
]
for i, (h, b) in enumerate(steps):
    card(s, 0.6 + i * 2.46, 2.05, 2.32, 2.75, h, b, TEAL if i % 2 == 0 else BLUE, 11.5)
rect(s, 0.6, 5.05, 12.1, 1.45, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
rect(s, 0.6, 5.05, 0.08, 1.45, ORANGE)
tb(s, 0.85, 5.18, 11.6, 0.35, "06  THRESHOLD TUNING (VALIDATION SET)", 11, True, ORANGE)
tb(s, 0.85, 5.55, 11.7, 0.85,
   "Each model is trained on the fit split, then the decision threshold is tuned on the validation set: "
   "highest recall with precision ≥ 0.50. Tuned thresholds: Logistic Regression 0.47, Random Forest 0.41, XGBoost 0.40. "
   "The selected model is refitted on the full training set, and its threshold is saved in model.pkl as the app default.",
   11.5, False, DARK, spacing=1.02)
page_num(s, 5)

# ---------------------------------------------------------------- SLIDE 6
s = new_slide("05 / MODEL SELECTION", "Why compare Random Forest and XGBoost?",
              "Use a transparent baseline, then compare two ensemble approaches on the same split.")
card(s, 0.6, 2.05, 3.9, 2.5, "BASELINE",
     "Logistic Regression\nA fast, interpretable linear baseline. It may miss complex non-linear relationships unless features are transformed.", GREY, 12.5)
card(s, 4.7, 2.05, 3.9, 2.5, "BAGGING",
     "Random Forest\nCombines many decision trees through bagging and random feature subsets. Helps reduce variance and overfitting.", TEAL, 12.5)
card(s, 8.8, 2.05, 3.9, 2.5, "BOOSTING",
     "XGBoost\nBuilds trees one after another, with later trees correcting earlier errors. Often effective on structured data.", ORANGE, 12.5)
rect(s, 0.6, 4.85, 12.1, 1.65, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
tb(s, 0.85, 5.0, 11.6, 0.35, "MEASURED TEST RESULTS AT TUNED THRESHOLDS", 11, True, TEAL)
tb(s, 0.85, 5.4, 11.7, 0.95,
   "Random Forest: F1 0.621, recall 0.818, accuracy 0.735 (threshold 0.41) — best F1, selected.\n"
   "Logistic Regression: F1 0.614, recall 0.816 (threshold 0.47).    XGBoost: F1 0.612, recall 0.829 (threshold 0.40).",
   12.5, False, DARK, spacing=1.1)
page_num(s, 6)

# ---------------------------------------------------------------- SLIDE 7
s = new_slide("06 / SYSTEM ARCHITECTURE", "How the application is put together",
              "Training is separated from prediction so the fitted model can be reused by the app.")
flow = [
    ("DATASET\nCSV", "Telco churn data\n7,043 customers", BLUE),
    ("train.py", "preprocess + tune threshold\n+ train 3 models", TEAL),
    ("model.pkl", "fitted pipeline\n+ threshold 0.41", ORANGE),
    ("app.py", "Streamlit UI\ncustomer inputs", BLUE),
    ("RISK OUTPUT", "Stay / Leave\n+ churn probability", RED),
]
x = 0.6
for i, (h, b, c) in enumerate(flow):
    rect(s, x, 2.35, 2.15, 1.9, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
    rect(s, x, 2.35, 2.15, 0.1, c)
    tb(s, x + 0.12, 2.6, 1.95, 0.5, h, 15, True, c, PP_ALIGN.CENTER)
    tb(s, x + 0.12, 3.15, 1.95, 0.9, b, 11.5, False, DARK, PP_ALIGN.CENTER)
    if i < len(flow) - 1:
        tb(s, x + 2.17, 3.05, 0.35, 0.5, "→", 20, True, GREY, PP_ALIGN.CENTER)
    x += 2.48
rect(s, 0.6, 4.85, 12.1, 1.25, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
tb(s, 0.85, 5.0, 11.6, 0.95,
   "Inference path: collect inputs → match training schema → load fitted artifact → calculate class probabilities → compare with threshold 0.41.",
   13, False, DARK, spacing=1.1)
tb(s, 0.6, 6.35, 12.1, 0.4,
   "Core project files: train.py, model.pkl, app.py. evaluate.py produces the report plots and demo scores.",
   11.5, True, GREY)
page_num(s, 7)

# ---------------------------------------------------------------- SLIDE 8
s = new_slide("07 / LIVE DEMONSTRATION", "A simple workflow for the Streamlit app",
              "Run the local interface and demonstrate one high-risk and one low-risk scenario.")
steps = [("01", "INPUT PROFILE", "Set tenure, contract type, monthly bill, tech support and other fields."),
         ("02", "RUN INFERENCE", "Click Predict; the app passes the record to the loaded model."),
         ("03", "INTERPRET THE SCORE", "Compare the churn probability with threshold 0.41.")]
for i, (n, h, b) in enumerate(steps):
    x = 0.6 + i * 2.55
    rect(s, x, 2.0, 2.4, 1.8, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
    tb(s, x + 0.15, 2.1, 0.6, 0.35, n, 13, True, TEAL)
    tb(s, x + 0.15, 2.48, 2.1, 0.35, h, 12, True, NAVY)
    tb(s, x + 0.15, 2.85, 2.1, 0.85, b, 11, False, DARK)

rect(s, 8.25, 2.0, 4.45, 2.55, CARD, line=RGBColor(0xE8, 0xB4, 0x9A))
rect(s, 8.25, 2.0, 4.45, 0.09, RED)
tb(s, 8.45, 2.15, 4.1, 0.3, "HIGH-RISK PROFILE — MEASURED", 10.5, True, RED)
tb(s, 8.45, 2.5, 4.1, 0.3, "70.9%", 28, True, RED)
tb(s, 8.45, 3.15, 4.1, 1.35,
   "2 months • Month-to-month • $95/month • No tech support\nPrediction: LEAVES (churn risk), 70.9% ≥ 0.41",
   11, False, DARK, spacing=1.05)

rect(s, 0.6, 4.15, 7.4, 2.15, CARD, line=RGBColor(0xA8, 0xD5, 0xC2))
rect(s, 0.6, 4.15, 7.4, 0.09, GREEN)
tb(s, 0.8, 4.3, 7.0, 0.3, "LOW-RISK PROFILE — MEASURED", 10.5, True, GREEN)
tb(s, 0.8, 4.65, 3, 0.5, "20.2%", 28, True, GREEN)
tb(s, 3.6, 4.65, 4.3, 1.5,
   "48 months • Two-year • $45/month • Tech support\nPrediction: STAYS, 20.2% < 0.41",
   11.5, False, DARK, spacing=1.1)

rect(s, 8.25, 4.75, 4.45, 1.55, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
tb(s, 8.45, 4.87, 4.1, 1.35,
   "Note: the Telco dataset has no support-calls field. Other fields use training defaults (TotalCharges = median $1,397.48). "
   "With TotalCharges $190, the high-risk score is 79.3%.",
   10, False, GREY, spacing=1.05)
tb(s, 0.6, 6.5, 12.1, 0.4,
   "Measured values from model.pkl (Random Forest, threshold 0.41). The earlier expectations of >75% and <15% are replaced by these real results.",
   10.5, True, NAVY)
page_num(s, 8)

# ---------------------------------------------------------------- SLIDE 9
s = new_slide("08 / EVALUATION", "Read the confusion matrix like a business owner",
              "A churn model must be evaluated on how well it identifies customers who actually leave.")
quad = [("TRUE POSITIVE", "Predicted churn\nActually churned", TEAL),
        ("FALSE NEGATIVE", "Predicted stay\nActually churned", RED),
        ("FALSE POSITIVE", "Predicted churn\nActually stayed", ORANGE),
        ("TRUE NEGATIVE", "Predicted stay\nActually stayed", BLUE)]
for i, (h, b, c) in enumerate(quad):
    col, row = i % 2, i // 2
    card(s, 0.6 + col * 3.05, 2.05 + row * 1.75, 2.85, 1.55, h, b, c, 12)
rect(s, 7.1, 2.05, 5.6, 1.55, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
rect(s, 7.1, 2.05, 0.08, 1.55, RED)
tb(s, 7.35, 2.18, 5.2, 0.3, "HIGH BUSINESS COST — FALSE NEGATIVE", 11, True, RED)
tb(s, 7.35, 2.52, 5.2, 0.95, "A real churner is missed — lost revenue.\nMeasured: 68 churners missed out of 374.", 12.5, False, DARK)
rect(s, 7.1, 3.85, 5.6, 1.55, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
rect(s, 7.1, 3.85, 0.08, 1.55, ORANGE)
tb(s, 7.35, 3.98, 5.2, 0.3, "OPERATIONAL COST — FALSE POSITIVE", 11, True, ORANGE)
tb(s, 7.35, 4.32, 5.2, 0.95, "A loyal customer is flagged — retention effort may be wasted.\nMeasured: 306 loyal customers flagged.", 12.5, False, DARK)
rect(s, 7.1, 5.65, 5.6, 0.85, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
tb(s, 7.35, 5.75, 5.2, 0.7, "Random Forest at threshold 0.41: TP 306 • FN 68 • FP 306 • TN 729", 11.5, True, NAVY)
page_num(s, 9)

# ---------------------------------------------------------------- SLIDE 10
s = new_slide("09 / EVALUATION METRICS", "Why accuracy is not enough",
              "With imbalanced classes, a model can look accurate while missing churners.")
metrics = [("PRECISION", "Of customers flagged as churn, how many actually churn?", "50.0%", BLUE),
           ("RECALL", "Of all actual churners, how many did the model catch?", "81.8%", TEAL),
           ("F1-SCORE (CF1)", "The harmonic balance between precision and recall.", "62.1%", ORANGE),
           ("ACCURACY", "Overall correct predictions; can mislead with imbalance.", "73.5%", GREY)]
for i, (h, b, v, c) in enumerate(metrics):
    x = 0.6 + i * 3.08
    rect(s, x, 2.0, 2.9, 2.05, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
    rect(s, x, 2.0, 2.9, 0.09, c)
    tb(s, x + 0.18, 2.16, 2.6, 0.3, h, 11, True, c)
    tb(s, x + 0.18, 2.5, 2.6, 0.55, v, 26, True, NAVY)
    tb(s, x + 0.18, 3.1, 2.6, 0.85, b, 11, False, DARK, spacing=1.02)
rect(s, 0.6, 4.35, 12.1, 1.0, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
tb(s, 0.85, 4.45, 11.6, 0.8,
   "Selected model: Random Forest • threshold 0.41 (tuned on validation data) • ROC-AUC 0.837 • test set of 1,409 customers.",
   13.5, True, NAVY)
rect(s, 0.6, 5.6, 12.1, 0.95, CARD, line=RGBColor(0xE8, 0xB4, 0x9A))
tb(s, 0.85, 5.7, 11.6, 0.75,
   "At threshold 0.5 the same model had recall 74.9%, precision 54.5%, accuracy 76.7% and F1 63.1%. "
   "Tuning to 0.41 raises recall to 81.8% (26 more churners caught) and matches the business priority: avoid missing genuine churners.",
   12, False, DARK, spacing=1.05)
page_num(s, 10)

# ---------------------------------------------------------------- SLIDE 11
s = new_slide("10 / BEYOND THE PROTOTYPE", "What would make this production-ready?",
              "Explainability, tuning, deployment and monitoring are the next steps.")
nexts = [("EXPLAINABILITY", "Use SHAP to show which features influence an individual prediction.", TEAL),
         ("TUNING", "Use systematic hyperparameter optimization, e.g. Optuna, and tune the threshold with cross-validation.", BLUE),
         ("DEPLOYMENT", "Package the app and model; expose predictions through a REST API if needed.", ORANGE),
         ("MONITORING", "Track data drift and model performance as customer behaviour changes.", GREY)]
for i, (h, b, c) in enumerate(nexts):
    card(s, 0.6 + i * 3.08, 2.05, 2.9, 2.5, h, b, c, 12.5)
rect(s, 0.6, 4.85, 12.1, 1.15, CARD, line=RGBColor(0xD5, 0xDD, 0xE5))
tb(s, 0.85, 4.98, 11.6, 0.9,
   "A production model also needs privacy controls, secure access, regular validation and support-interaction data "
   "(such as support-call counts) that the current Telco dataset does not include.",
   12.5, False, DARK, spacing=1.08)
page_num(s, 11)

# ---------------------------------------------------------------- SLIDE 12
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0, 0, 0.35, 7.5, TEAL)
rect(s, 0.9, 1.9, 1.6, 0.06, ORANGE)
tb(s, 0.9, 1.3, 11.5, 0.5, "CUSTOMER CHURN PREDICTION", 40, True, WHITE)
tb(s, 0.9, 2.2, 11.5, 0.8, "THANK YOU", 36, True, RGBColor(0x9F, 0xD8, 0xD5))
tb(s, 0.9, 3.3, 11.5, 0.45, "Questions • Live Streamlit Demo • Code Walkthrough", 18, False, RGBColor(0xCF, 0xDA, 0xE6))
tb(s, 0.9, 4.0, 11.5, 0.45, "Let's identify risk early — and turn insight into action.", 16, True, WHITE)
tb(s, 0.9, 6.3, 8, 0.4, "MACHINE LEARNING PROJECT", 12, True, RGBColor(0x8A, 0x9B, 0xAF))

prs.save(OUT)
print(f"Saved {OUT} ({len(prs.slides)} slides)")
