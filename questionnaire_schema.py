"""
questionnaire_schema.py - Single source for the anonymous churn questionnaire.

Each question has an id, text, answer options (letter, label shown on the form,
coded value stored in the dataset) and the dataset column it fills.

Used by make_questionnaire.py (builds the DOCX form) and
questionnaire_to_dataset.py (turns answer letters into a dataset CSV).
"""

SECTIONS = {
    "A": "Section A. About you",
    "B": "Section B. Your current service",
    "C": "Section C. Your experience and views",
}

# Answer options reused by many questions
YN = [("A", "Yes", "Yes"), ("B", "No", "No")]
ADDON = [("A", "Yes", "Yes"), ("B", "No", "No"),
         ("C", "No internet service", "No internet service")]

QUESTIONS = [
    # ---------------- Section A: About you (only age is personal) ----------------
    {"id": "Q1", "section": "A", "column": "age_group",
     "text": "Age group",
     "options": [("A", "18\u201324", "18-24"), ("B", "25\u201334", "25-34"),
                 ("C", "35\u201344", "35-44"), ("D", "45\u201354", "45-54"),
                 ("E", "55\u201364", "55-64"), ("F", "65 or older", "65+")]},
    {"id": "Q2", "section": "A", "column": "Partner",
     "text": "Do you live with a partner or spouse?", "options": YN},
    {"id": "Q3", "section": "A", "column": "Dependents",
     "text": "Do you have children or other dependents at home?", "options": YN},

    # ---------------- Section B: Current service ----------------
    {"id": "Q4", "section": "B", "column": "tenure",
     "text": "How long have you used this provider?",
     "options": [("A", "Less than 6 months", 3), ("B", "6\u201312 months", 9),
                 ("C", "1\u20132 years", 18), ("D", "3\u20135 years", 48),
                 ("E", "More than 5 years", 72)]},
    {"id": "Q5", "section": "B", "column": "PhoneService",
     "text": "Does this provider give you phone service?", "options": YN},
    {"id": "Q6", "section": "B", "column": "MultipleLines",
     "text": "Do you have more than one phone line from this provider?",
     "options": [("A", "Yes", "Yes"), ("B", "No", "No"),
                 ("C", "I do not have phone service", "No phone service")]},
    {"id": "Q7", "section": "B", "column": "InternetService",
     "text": "What type of internet service do you have from this provider?",
     "options": [("A", "Fiber optic", "Fiber optic"),
                 ("B", "DSL (over the phone line)", "DSL"),
                 ("C", "No internet service", "No")]},

    # Grid: Q8-Q13 use the same three options (added in the form as a table)
    {"id": "Q8", "section": "B", "column": "OnlineSecurity", "grid": True,
     "text": "Online security (protects your device from online threats)", "options": ADDON},
    {"id": "Q9", "section": "B", "column": "OnlineBackup", "grid": True,
     "text": "Online backup (saves your files to the cloud)", "options": ADDON},
    {"id": "Q10", "section": "B", "column": "DeviceProtection", "grid": True,
     "text": "Device protection (repair or replacement plan for your device)", "options": ADDON},
    {"id": "Q11", "section": "B", "column": "TechSupport", "grid": True,
     "text": "Tech support (help when the service does not work)", "options": ADDON},
    {"id": "Q12", "section": "B", "column": "StreamingTV", "grid": True,
     "text": "Streaming TV (TV channels over the internet)", "options": ADDON},
    {"id": "Q13", "section": "B", "column": "StreamingMovies", "grid": True,
     "text": "Streaming movies (films over the internet)", "options": ADDON},

    {"id": "Q14", "section": "B", "column": "Contract",
     "text": "What is your contract type?",
     "options": [("A", "Month-to-month (I can cancel in any month)", "Month-to-month"),
                 ("B", "One-year contract", "One year"),
                 ("C", "Two-year contract", "Two year")]},
    {"id": "Q15", "section": "B", "column": "PaperlessBilling",
     "text": "Do you get paperless billing (bill by email or app)?", "options": YN},
    {"id": "Q16", "section": "B", "column": "PaymentMethod",
     "text": "How do you pay your bill most months?",
     "options": [("A", "Electronic check", "Electronic check"),
                 ("B", "Mailed check", "Mailed check"),
                 ("C", "Bank transfer (automatic)", "Bank transfer (automatic)"),
                 ("D", "Credit card (automatic)", "Credit card (automatic)")]},
    {"id": "Q17", "section": "B", "column": "MonthlyCharges",
     "text": "About how much do you pay each month for all these services?",
     "options": [("A", "Less than $30", 25), ("B", "$30\u2013$49", 40),
                 ("C", "$50\u2013$69", 60), ("D", "$70\u2013$89", 80),
                 ("E", "$90\u2013$109", 100), ("F", "$110 or more", 120)]},

    # ---------------- Section C: Experience and views ----------------
    {"id": "Q18", "section": "C", "column": "satisfaction",
     "text": "How satisfied are you with this provider overall?",
     "options": [("A", "Very satisfied", 5), ("B", "Satisfied", 4),
                 ("C", "Neither satisfied nor dissatisfied", 3),
                 ("D", "Dissatisfied", 2), ("E", "Very dissatisfied", 1)]},
    {"id": "Q19", "section": "C", "column": "value_for_money",
     "text": "How good is the value for money?",
     "options": [("A", "Excellent value", 4), ("B", "Good value", 3),
                 ("C", "Fair value", 2), ("D", "Poor value", 1)]},
    {"id": "Q20", "section": "C", "column": "price_pressure",
     "text": "How often do you feel the bill is too high for what you get?",
     "options": [("A", "Never", 1), ("B", "Rarely", 2), ("C", "Sometimes", 3),
                 ("D", "Often", 4), ("E", "Always", 5)]},
    {"id": "Q21", "section": "C", "column": "help_ease",
     "text": "When you need help, how easy is it to reach a person who can solve your problem?",
     "options": [("A", "Very easy", 5), ("B", "Easy", 4),
                 ("C", "Neither easy nor hard", 3), ("D", "Hard", 2),
                 ("E", "Very hard", 1), ("F", "I have not needed help", "")]},
    {"id": "Q22", "section": "C", "column": "switch_effort",
     "text": "How much effort would it take for you to change to another provider?",
     "options": [("A", "Very little effort", 1), ("B", "Some effort", 2),
                 ("C", "A lot of effort", 3), ("D", "Too much effort", 4)]},
    {"id": "Q23", "section": "C", "column": "compared_offers",
     "text": "In the last 6 months, have you compared this provider with other providers?",
     "options": [("A", "Yes, more than once", 2), ("B", "Yes, once", 1), ("C", "No", 0)]},
    {"id": "Q24", "section": "C", "column": "stay_likelihood",
     "text": "How likely are you to still use this provider 6 months from now?",
     "options": [("A", "Very likely", 5), ("B", "Likely", 4),
                 ("C", "Not sure", 3), ("D", "Unlikely", 2), ("E", "Very unlikely", 1)]},
    {"id": "Q25", "section": "C", "column": "churn_intent",
     "text": "Are you thinking of cancelling or leaving this provider in the next 6 months?",
     "options": [("A", "Yes", "Yes"), ("B", "No", "No"), ("C", "I am not sure", "Not sure")]},
    {"id": "Q26", "section": "C", "column": "main_reason_stay",
     "text": "What is the main reason you stay with this provider? (choose one)",
     "options": [("A", "Price is fair", "Fair price"),
                 ("B", "Contract or cancellation fee", "Contract or fee"),
                 ("C", "Good customer support", "Good support"),
                 ("D", "Good service quality", "Service quality"),
                 ("E", "I get several services in one package", "Bundle"),
                 ("F", "Changing takes too much effort", "Switch effort"),
                 ("G", "Other", "Other")]},
    {"id": "Q27", "section": "C", "column": "main_reason_leave",
     "text": "What is the main reason that could make you leave? (choose one)",
     "options": [("A", "Price is too high", "High price"),
                 ("B", "Poor service or connection problems", "Poor service"),
                 ("C", "Bad customer support", "Bad support"),
                 ("D", "A better offer from another provider", "Better offer"),
                 ("E", "Moving to a place where this provider does not work", "Moving home"),
                 ("F", "Nothing would make me leave", "Nothing")]},
    {"id": "Q28", "section": "C", "column": "bill_reaction",
     "text": "What do you do when your bill goes up?",
     "options": [("A", "I call and ask for a better plan", "Ask for better plan"),
                 ("B", "I compare other providers", "Compare providers"),
                 ("C", "I cancel or change provider", "Cancel or change"),
                 ("D", "I accept it and pay more", "Accept and pay"),
                 ("E", "I do nothing", "Do nothing")]},
    {"id": "Q29", "section": "C", "column": "feels_heard",
     "text": "Do you feel this provider listens to your feedback?",
     "options": [("A", "Yes", "Yes"), ("B", "Sometimes", "Sometimes"),
                 ("C", "No", "No"), ("D", "I have never given feedback", "Never gave feedback")]},
    {"id": "Q30", "section": "C", "column": "recommend",
     "text": "How likely are you to recommend this provider to a friend?",
     "options": [("A", "Very likely", 5), ("B", "Likely", 4),
                 ("C", "Not sure", 3), ("D", "Unlikely", 2), ("E", "Very unlikely", 1)]},
]

# Columns of the dataset that train.py can use directly (same names as the IBM Telco file)
MODEL_COLUMNS = ["gender", "SeniorCitizen", "Partner", "Dependents", "tenure", "PhoneService",
                 "MultipleLines", "InternetService", "OnlineSecurity", "OnlineBackup",
                 "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies",
                 "Contract", "PaperlessBilling", "PaymentMethod", "MonthlyCharges",
                 "TotalCharges", "Churn"]

# Order of the full analysis dataset (survey answers + derived fields)
FULL_COLUMNS = ["respondent_id"] + [q["column"] for q in QUESTIONS] + ["SeniorCitizen", "TotalCharges", "Churn"]

AGE_GROUPS = [code for _, _, code in QUESTIONS[0]["options"]]
