"""
app.py - Streamlit UI for Customer Churn Prediction.

Run:
    python train.py                 (creates model.pkl and plots/)
    streamlit run app.py            (opens http://127.0.0.1:8501)
"""
import joblib
import pandas as pd
import streamlit as st

MODEL_PATH = "model.pkl"

st.set_page_config(page_title="Customer Churn Prediction", page_icon="📉", layout="wide")

st.markdown(
    """
    <style>
    .churn-badge {
        display: inline-block;
        padding: 0.55rem 1.2rem;
        border-radius: 0.6rem;
        font-size: 1.35rem;
        font-weight: 700;
        letter-spacing: 0.02em;
        margin-bottom: 0.25rem;
    }
    .churn-badge.risk { background: #fde8e8; color: #b42318; border: 2px solid #f04438; }
    .churn-badge.safe { background: #e7f6ec; color: #087443; border: 2px solid #12b76a; }
    .small-note { color: #667085; font-size: 0.85rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def load_artifact(path: str):
    return joblib.load(path)


try:
    art = load_artifact(MODEL_PATH)
except FileNotFoundError:
    st.error("model.pkl was not found. Run `python train.py` first, then reload this page.")
    st.stop()

pipe = art["pipeline"]
cols = art["columns"]
num_def = art["num_defaults"]
num_rng = art["num_ranges"]
cat_opts = art["cat_options"]
cat_def = art["cat_defaults"]
default_thr = float(art.get("threshold", 0.50))

# Binary columns that are stored as 0/1 in the training schema
BINARY_FIELDS = {
    "gender": ("Female", "Male"),
    "SeniorCitizen": ("No", "Yes"),
    "Partner": ("No", "Yes"),
    "Dependents": ("No", "Yes"),
    "PhoneService": ("No", "Yes"),
    "PaperlessBilling": ("No", "Yes"),
}

PRETTY = {
    "gender": "Gender",
    "SeniorCitizen": "Senior citizen",
    "Partner": "Partner",
    "Dependents": "Dependents",
    "tenure": "Tenure (months)",
    "PhoneService": "Phone service",
    "MultipleLines": "Multiple lines",
    "InternetService": "Internet service",
    "OnlineSecurity": "Online security",
    "OnlineBackup": "Online backup",
    "DeviceProtection": "Device protection",
    "TechSupport": "Tech support",
    "StreamingTV": "Streaming TV",
    "StreamingMovies": "Streaming movies",
    "Contract": "Contract type",
    "PaperlessBilling": "Paperless billing",
    "PaymentMethod": "Payment method",
    "MonthlyCharges": "Monthly charges ($)",
    "TotalCharges": "Total charges ($)",
}

# Two ready-to-test demo profiles. Unlisted fields use the training defaults.
PRESETS = {
    "Custom profile": {},
    "Demo 1 - High-risk (new, month-to-month, no support)": {
        "tenure": 2, "Contract": "Month-to-month", "MonthlyCharges": 95.0,
        "TotalCharges": 190.0, "InternetService": "Fiber optic",
        "PhoneService": "Yes", "MultipleLines": "Yes",
        "OnlineSecurity": "No", "OnlineBackup": "No", "DeviceProtection": "No",
        "TechSupport": "No", "StreamingTV": "Yes", "StreamingMovies": "Yes",
        "PaymentMethod": "Electronic check", "PaperlessBilling": "Yes",
    },
    "Demo 2 - Low-risk (loyal, two-year, tech support)": {
        "tenure": 48, "Contract": "Two year", "MonthlyCharges": 45.0,
        "TotalCharges": 2160.0, "InternetService": "DSL",
        "PhoneService": "Yes", "MultipleLines": "No",
        "OnlineSecurity": "Yes", "OnlineBackup": "Yes", "DeviceProtection": "Yes",
        "TechSupport": "Yes", "StreamingTV": "No", "StreamingMovies": "No",
        "PaymentMethod": "Bank transfer (automatic)", "PaperlessBilling": "No",
    },
}

# ------------------------------------------------------------------ SIDEBAR
st.sidebar.header("Demo & settings")
preset_name = st.sidebar.selectbox("Demo profile", list(PRESETS))
preset = PRESETS[preset_name]
threshold = st.sidebar.slider(
    "Decision threshold", 0.05, 0.95, default_thr, 0.01,
    help="Probability at or above this value gives the Churn Risk badge. "
         "Lower it to catch more churners (higher recall, more false alarms).",
)
st.sidebar.caption(f"Model in use: {art['model_name']}  |  Default threshold: {default_thr:.2f}")
st.sidebar.divider()
st.sidebar.markdown(
    "**How to test the demo**\n"
    "1. Pick a demo profile above.\n"
    "2. Press **Predict churn risk**.\n"
    "3. Compare the badge and the recommended action.\n\n"
    "Demo 1 should show **Churn Risk**. Demo 2 should show **Customer Retained**."
)

# ------------------------------------------------------------------ HEADER
st.title("📉 Customer Churn Prediction")
st.caption(
    f"Model: {art['model_name']}  •  Decision threshold: {threshold:.2f}  •  "
    "Trained on the IBM Telco Customer Churn dataset"
)


def widget(col: str, container):
    """Build one clean input widget and return the value in training format."""
    label = PRETTY.get(col, col)
    key = f"{col}__{preset_name}"
    pre = preset.get(col)

    if col in cat_opts:
        options = cat_opts[col]
        default = pre if pre in options else cat_def[col]
        return container.selectbox(label, options, index=options.index(default), key=key)

    if col in BINARY_FIELDS:
        options = list(BINARY_FIELDS[col])
        if pre in options:
            index = options.index(pre)
        else:
            index = int(round(float(num_def[col])))
        code = container.selectbox(label, [0, 1], index=index,
                                   format_func=lambda v: options[int(v)], key=key)
        return int(code)

    lo, hi = num_rng[col]
    if col == "tenure":
        default = int(pre if pre is not None else round(float(num_def[col])))
        return container.slider(label, int(lo), int(hi), default, key=key)

    default = float(pre if pre is not None else float(num_def[col]))
    default = min(max(default, float(lo)), float(hi))
    step = 0.5 if col == "MonthlyCharges" else 10.0
    return container.number_input(label, min_value=float(lo), max_value=float(hi),
                                  value=default, step=step, format="%.2f", key=key)


def render_row(names, container):
    out = {}
    grid = container.columns(len(names))
    for col, sub in zip(names, grid):
        out[col] = widget(col, sub)
    return out


# ------------------------------------------------------------------ INPUTS
row = {}
with st.container(border=True):
    st.subheader("Account & contract")
    row.update(render_row(["tenure", "Contract", "MonthlyCharges", "TotalCharges"], st))
    row.update(render_row(["PaymentMethod", "PaperlessBilling", "PhoneService", "MultipleLines"], st))

with st.container(border=True):
    st.subheader("Internet, support & add-on services")
    row.update(render_row(["InternetService", "OnlineSecurity", "OnlineBackup", "DeviceProtection"], st))
    row.update(render_row(["TechSupport", "StreamingTV", "StreamingMovies"], st))

with st.expander("Customer details (optional fields)"):
    row.update(render_row(["gender", "SeniorCitizen", "Partner", "Dependents"], st))

# ------------------------------------------------------------------ PREDICT
if st.button("Predict churn risk", type="primary"):
    X = pd.DataFrame([row])[cols]          # same schema and column order as training
    p_leave = float(pipe.predict_proba(X)[0, 1])
    churn_risk = p_leave >= threshold

    if churn_risk:
        st.markdown('<div class="churn-badge risk">⚠ Churn Risk</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="churn-badge safe">✔ Customer Retained</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="small-note">Profile: {preset_name}  •  '
        f'Churn risk if probability ≥ {threshold:.2f}  •  '
        f'P(leave) = {p_leave:.1%}</div>',
        unsafe_allow_html=True,
    )

    st.write("")
    m1, m2, m3 = st.columns(3)
    m1.metric("Churn probability", f"{p_leave:.1%}")
    m2.metric("Stay probability", f"{1 - p_leave:.1%}")
    m3.metric("Predicted class", "Churn Risk" if churn_risk else "Customer Retained")
    st.progress(min(max(p_leave, 0.0), 1.0))

    if churn_risk and p_leave >= 0.70:
        st.error(
            "**Recommended action: high risk.** Call the customer within 24–48 hours. "
            "Offer a targeted discount or a contract upgrade, and check open service "
            "problems with the support team."
        )
    elif churn_risk:
        st.warning(
            "**Recommended action: proactive outreach.** Send a targeted retention offer "
            "(for example a discount on the next bill or a free support check) and ask "
            "about price and service quality."
        )
    else:
        st.success(
            "**Recommended action: no urgent action.** The customer looks stable. "
            "Keep normal engagement and offer loyalty benefits at renewal."
        )

    with st.expander("Why this prediction?"):
        st.write(f"The saved pipeline (**{art['model_name']}**) converts the inputs with the "
                 "same preprocessing used in training, then returns a churn probability. "
                 "The threshold turns that probability into the **Churn Risk** or "
                 "**Customer Retained** badge.")
        st.write("To see which fields drive the model overall, open `plots/feature_importance.png`. "
                 "The patterns are learned from historical data and are associations, not proof of cause.")

st.caption("Note: the model gives decision support only. Always combine the score with human judgement.")
