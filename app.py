"""
app.py - Streamlit UI for Customer Churn Prediction.
Run:  streamlit run app.py      (after python train.py --data <csv>)
"""
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Customer Churn Prediction", page_icon="📉", layout="wide")


@st.cache_resource
def load_artifact(path="model.pkl"):
    return joblib.load(path)


try:
    art = load_artifact()
except FileNotFoundError:
    st.error("model.pkl not found. Run `python train.py --data <your_csv>` first.")
    st.stop()

pipe, cols = art["pipeline"], art["columns"]
num_def, num_rng = art["num_defaults"], art["num_ranges"]
cat_opts, cat_def = art["cat_options"], art["cat_defaults"]

st.title("📉 Customer Churn Prediction")
st.caption(f"Model: {art['model_name']}  •  Threshold: {default_thr:.2f} (tuned on validation data)"
           "  •  Turning customer signals into proactive retention decisions")

# ------------------------------------------------ Demo profiles from the deck
PRESETS = {
    "Custom": {},
    "High-risk (2 mo, Month-to-month, $95, no tech support)": {
        "tenure": 2, "Contract": "Month-to-month", "MonthlyCharges": 95.0, "TechSupport": "No"},
    "Low-risk (48 mo, Two year, $45, tech support)": {
        "tenure": 48, "Contract": "Two year", "MonthlyCharges": 45.0, "TechSupport": "Yes"},
}
preset = PRESETS[st.sidebar.selectbox("Demo scenario", list(PRESETS))]
default_thr = float(art.get("threshold", 0.50))
threshold = st.sidebar.slider("Decision threshold", 0.05, 0.95, default_thr, 0.01,
                              help="Default is the threshold tuned on validation data in train.py. "
                                   "Lower it to catch more churners (higher recall, more false alarms).")

# Key signals shown first; every other column falls back to a training default
KEY = ["tenure", "Contract", "MonthlyCharges", "TechSupport", "PaymentMethod",
       "InternetService", "OnlineSecurity", "SupportCalls"]
key_cols = [c for c in KEY if c in cols]
other_cols = [c for c in cols if c not in key_cols]


def widget(col, container):
    pre = preset.get(col)
    if col in cat_opts:
        opts = cat_opts[col]
        idx = opts.index(pre) if pre in opts else opts.index(cat_def[col])
        return container.selectbox(col, opts, index=idx, key=col + str(pre))
    lo, hi = num_rng[col]
    default = pre if pre is not None else num_def[col]
    if float(lo).is_integer() and float(hi).is_integer():
        return container.number_input(col, int(lo), int(hi), int(round(default)), key=col + str(pre))
    return container.number_input(col, float(lo), float(hi), float(default), key=col + str(pre))


row = {}
c1, c2 = st.columns(2)
for i, col in enumerate(key_cols):
    row[col] = widget(col, c1 if i % 2 == 0 else c2)

with st.expander("Other account fields (defaults from training data)"):
    e1, e2 = st.columns(2)
    for i, col in enumerate(other_cols):
        row[col] = widget(col, e1 if i % 2 == 0 else e2)

if st.button("Predict", type="primary"):
    X = pd.DataFrame([row])[cols]          # match training schema
    p_leave = float(pipe.predict_proba(X)[0, 1])
    leaves = p_leave >= threshold

    m1, m2, m3 = st.columns(3)
    m1.metric("Churn probability", f"{p_leave:.1%}")
    m2.metric("Stay probability", f"{1 - p_leave:.1%}")
    m3.metric("Predicted class", "LEAVES" if leaves else "STAYS")
    st.progress(min(max(p_leave, 0.0), 1.0))

    if p_leave > 0.75:
        st.error("High risk - prioritise outreach, service recovery or a retention offer.")
    elif p_leave > 0.40:
        st.warning("Medium risk - consider proactive engagement.")
    else:
        st.success("Low risk - customer looks stable.")

st.caption("Feature associations are not proof of causation. Validate against the actual dataset.")
