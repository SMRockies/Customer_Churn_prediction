# Customer Churn Prediction

Predict which telecom customers will leave. The project has a training script, a Streamlit app and a project report.

## Files

- `train.py` - trains Logistic Regression, Random Forest and XGBoost, tunes the threshold, saves `model.pkl` and writes plots to `plots/`.
- `app.py` - Streamlit app that shows the churn badge, the churn probability and a retention action.
- `make_report.py` - builds `Project_Report.docx` from `plots/` and the measured results.
- `Project_Report.docx` - the project report.
- `WA_Fn-UseC_-Telco-Customer-Churn.csv` - the IBM Telco churn dataset.

## Commands

Run all commands in the project folder.

### 1. Install packages

```
pip install -r requirements.txt
```

### 2. Train the models

```
python train.py
```

This saves `model.pkl` and the plots in `plots/`.

### 3. Run the app

```
streamlit run app.py
```

Open `http://127.0.0.1:8501` in the browser.

### 4. Rebuild the report

```
python make_report.py
```

This writes `Project_Report.docx`.
