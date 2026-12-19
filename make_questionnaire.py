"""
make_questionnaire.py - Build the anonymous Customer Churn Questionnaire (DOCX).

The form asks only for age group (no name, no contact details). Every question
is multiple choice. The appendix maps each answer to a dataset column so the
answers can be turned into a dataset with questionnaire_to_dataset.py.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

from questionnaire_schema import QUESTIONS, SECTIONS

OUT = "Customer_Churn_Questionnaire.docx"
BOX = "\u2610"

doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Inches(0.8)
    s.top_margin = s.bottom_margin = Inches(0.7)
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(4)
for lvl, size in [(1, 15), (2, 12)]:
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)


def p(text="", bold=False, italic=False, size=None, align=None, indent=None, space_after=None):
    par = doc.add_paragraph()
    if text:
        r = par.add_run(text)
        r.bold = bold
        r.italic = italic
        if size:
            r.font.size = Pt(size)
    if align is not None:
        par.alignment = align
    if indent is not None:
        par.paragraph_format.left_indent = Inches(indent)
    if space_after is not None:
        par.paragraph_format.space_after = Pt(space_after)
    return par


def question_block(q):
    """Question text in bold, then options as tick boxes."""
    par = p(space_after=2)
    r = par.add_run(f"{q['id']}. {q['text']}")
    r.bold = True
    long_options = sum(len(label) for _, label, _ in q["options"]) > 75
    opt = doc.add_paragraph()
    opt.paragraph_format.left_indent = Inches(0.25)
    opt.paragraph_format.space_after = Pt(8)
    if long_options:
        for i, (k, label, _) in enumerate(q["options"]):
            if i:
                opt.add_run().add_break()
            opt.add_run(f"{BOX} {k}. {label}")
    else:
        opt.add_run("     ".join(f"{BOX} {k}. {label}" for k, label, _ in q["options"]))


def grid_table(questions):
    t = doc.add_table(rows=1, cols=4)
    t.style = "Table Grid"
    for i, h in enumerate(["Service", f"{BOX} Yes (A)", f"{BOX} No (B)", f"{BOX} No internet service (C)"]):
        t.rows[0].cells[i].text = ""
        run = t.rows[0].cells[i].paragraphs[0].add_run(h)
        run.bold = True
    for q in questions:
        cells = t.add_row().cells
        cells[0].text = ""
        cells[0].paragraphs[0].add_run(f"{q['id']}. {q['text']}")
        for i in range(1, 4):
            cells[i].text = ""
    doc.add_paragraph()


# ------------------------------------------------------------------ TITLE
title = p(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
r = title.add_run("Customer Churn Survey")
r.bold = True
r.font.size = Pt(20)
sub = p("Anonymous questionnaire \u2013 student project on customer churn",
        italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)

p("Thank you for filling in this survey. It is fully anonymous. Do not write your name or any "
  "contact detail. We only ask your age group.", space_after=4)
p("Please answer about the main company that gives you phone or internet service. If you use more "
  "than one, pick the one you pay the most.", space_after=4)
p("Tick one box for each question. There are no right or wrong answers. The survey takes about "
  "5 minutes.", space_after=10)

# ------------------------------------------------------------------ SECTIONS
for key in ("A", "B", "C"):
    doc.add_heading(SECTIONS[key], level=1)
    qs = [q for q in QUESTIONS if q["section"] == key]
    grid = [q for q in qs if q.get("grid")]
    shown_grid = False
    for q in qs:
        if q.get("grid"):
            if not shown_grid:
                p("Q8\u2013Q13. Which of these services do you have from this provider? "
                  "Tick one box on each row.", bold=True, space_after=4)
                grid_table(grid)
                shown_grid = True
            continue
        question_block(q)

p("Thank you for your time.", italic=True, space_after=0)

# ------------------------------------------------------------------ APPENDIX (team only)
doc.add_page_break()
doc.add_heading("Appendix. For the team only \u2013 do not print this part on the form", level=1)
p("How the answers become a dataset", bold=True)
for line in [
    "Each question fills one column. Each answer letter maps to one coded value (table below).",
    "Response file: questionnaire_responses_template.csv. One row per respondent. Put one answer "
    "letter per cell in columns Q1 to Q30 (for example: A, C, B ...). Keep respondent_id as a "
    "simple number (R001, R002 ...). Do not add names or any other personal detail.",
    "Convert the answers:  python questionnaire_to_dataset.py --responses questionnaire_responses.csv",
    "The script writes questionnaire_dataset_model.csv (same columns as the IBM Telco file, so "
    "train.py and app.py can use it) and questionnaire_dataset_full.csv (all answers, for mindset "
    "analysis), and prints a short summary.",
    "gender is not asked, to keep the survey anonymous. The script sets gender = Male, the most "
    "common value in the training data. State this as a limit when you report results.",
    "SeniorCitizen = 1 when age group is 65 or older, else 0.",
    "tenure and MonthlyCharges use the midpoint of the chosen band. TotalCharges = tenure x MonthlyCharges.",
    "Churn (target) = Yes when Q25 = A, No when Q25 = B. Q25 = C (I am not sure) has no label; "
    "the script drops that row from the model file and keeps it in the full file.",
    "Q18\u2013Q24 and Q26\u2013Q30 measure mindset (satisfaction, price pressure, switching effort, "
    "reasons to stay or leave). Use them for analysis. They are not the label.",
    "Online form: copy the questions into Google Forms or Microsoft Forms. Export the answers, "
    "then enter the matching option letter for each respondent in the template.",
    "Limit: answers show what people say they will do, not what they did. A small sample gives "
    "indicative insight only.",
]:
    doc.add_paragraph(line, style="List Bullet")

p("Answer codes", bold=True)
t = doc.add_table(rows=1, cols=3)
t.style = "Table Grid"
for i, h in enumerate(["Question", "Dataset column", "Answer codes"]):
    t.rows[0].cells[i].text = ""
    t.rows[0].cells[i].paragraphs[0].add_run(h).bold = True
for q in QUESTIONS:
    cells = t.add_row().cells
    cells[0].text = f"{q['id']}. {q['text']}"
    cells[1].text = q["column"]
    cells[2].text = "; ".join(f"{k}={code}" for k, _, code in q["options"])

doc.save(OUT)
print(f"Saved {OUT} ({len(QUESTIONS)} questions)")
