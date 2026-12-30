
"""Professional AI Job Description Analyzer."""

import streamlit as st
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
)

from src.analyzer import analyze_resume
from src.pdf_parser import extract_text_from_pdf
from src.suggestions import generate_suggestions


# ---------------- PDF REPORT GENERATOR ----------------

def create_pdf(report):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#2563EB"),
        alignment=TA_CENTER,
        spaceAfter=10,
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=20,
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#4F46E5"),
        spaceBefore=14,
        spaceAfter=8,
    )

    normal_style = ParagraphStyle(
        "CustomNormal",
        parent=styles["Normal"],
        fontSize=10,
        leading=16,
        spaceAfter=7,
    )

    content = []

    content.append(
        Paragraph(
            "AI JOB DESCRIPTION ANALYZER",
            title_style,
        )
    )

    content.append(
        Paragraph(
            "RESUME ANALYSIS REPORT",
            subtitle_style,
        )
    )

    content.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#2563EB"),
            spaceAfter=18,
        )
    )

    for line in report.splitlines():

        line = line.strip()

        if not line:
            content.append(Spacer(1, 5))
            continue

        safe_line = escape(line)

        if line.startswith("Suggestions:"):
            content.append(
                Paragraph(safe_line, heading_style)
            )

        elif line.startswith("Skill match:"):
            content.append(
                Paragraph(
                    f'<font color="#16A34A"><b>{safe_line}</b></font>',
                    normal_style,
                )
            )

        elif line.startswith("Text similarity:"):
            content.append(
                Paragraph(safe_line, normal_style)
            )

        else:
            content.append(
                Paragraph(safe_line, normal_style)
            )

    doc.build(content)

    return buffer.getvalue()


# ---------------- STREAMLIT CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Job Description Analyzer",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #f5f7ff, #eef2ff);
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #2563eb, #7c3aed);
    padding: 35px;
    border-radius: 20px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 800;
}

.hero p {
    color: #e0e7ff;
    font-size: 16px;
}

.section-title {
    color: #312e81;
    font-size: 23px;
    font-weight: 750;
    margin-top: 25px;
    margin-bottom: 12px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #dbeafe;
    padding: 22px;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.08);
}

div[data-testid="stMetricValue"] {
    color: #4f46e5;
    font-weight: 800;
}

div[data-testid="stFileUploader"] {
    background: white;
    padding: 15px;
    border-radius: 14px;
    border: 1px dashed #818cf8;
}

textarea {
    border-radius: 12px !important;
}

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #2563eb, #7c3aed);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 25px;
    font-weight: 700;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    color: white;
    border: 1px solid #7c3aed;
}

.info-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #e0e7ff;
    margin-bottom: 15px;
}

.footer {
    text-align: center;
    color: #64748b;
    padding: 25px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🧭 AI Job Description Analyzer</h1>
    <p>
        Smart Resume Analysis | Skill Matching |
        Career Improvement Suggestions
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    "Upload your resume and compare it with a job description "
    "to discover your strengths and improve your career opportunities."
)

with st.expander("ℹ️ About this application"):

    st.write(
        "This application analyzes your resume against a job description. "
        "It identifies matching skills, missing skills and useful suggestions."
    )

    st.caption(
        "Without an API key, built-in guidance is used. "
        "If OPENAI_API_KEY is configured, resume and job-description text "
        "are sent to OpenAI for tailored suggestions."
    )


# ---------------- INPUT SECTION ----------------

st.markdown(
    '<div class="section-title">📄 Upload & Analyze</div>',
    unsafe_allow_html=True,
)

with st.container(border=True):

    st.markdown("### Upload your resume")

    with st.form("analyzer_form"):

        uploaded_resume = st.file_uploader(
            "Choose your resume (PDF)",
            type=["pdf"],
            help="Choose a text-based PDF. Scanned image-only PDFs need OCR.",
        )

        st.markdown("### Job Description")

        job_description = st.text_area(
            "Paste the job description below",
            height=200,
            placeholder="Example: Python, SQL, Machine Learning, Streamlit...",
        )

        submitted = st.form_submit_button(
            "🚀 Analyze My Resume",
            type="primary",
        )


# ---------------- ANALYSIS ----------------

if submitted:

    if uploaded_resume is None:

        st.error("Please upload a PDF resume.")

    elif not job_description.strip():

        st.error("Please paste a job description.")

    else:

        try:

            with st.spinner("Analyzing your resume... Please wait."):

                resume_text = extract_text_from_pdf(
                    uploaded_resume.getvalue()
                )

                analysis = analyze_resume(
                    resume_text,
                    job_description,
                )

                suggestions = generate_suggestions(
                    resume_text=resume_text,
                    job_description=job_description,
                    analysis=analysis,
                )

            # ---------------- DASHBOARD ----------------

            st.markdown(
                '<div class="section-title">📊 Your Analysis Dashboard</div>',
                unsafe_allow_html=True,
            )

            metric1, metric2 = st.columns(2)

            with metric1:

                st.metric(
                    "🎯 Skill Match",
                    f"{analysis['match_percentage']}%",
                    help=f"Score based on {analysis['match_basis']}.",
                )

            with metric2:

                st.metric(
                    "📈 Text Similarity",
                    f"{analysis['text_similarity']}%",
                )

            st.progress(
                max(
                    0,
                    min(100, analysis["match_percentage"])
                ) / 100
            )

            # ---------------- SKILLS COMPARISON ----------------

            st.markdown(
                '<div class="section-title">💡 Skills Comparison</div>',
                unsafe_allow_html=True,
            )

            matching_col, missing_col = st.columns(2)

            with matching_col:

                with st.container(border=True):

                    st.markdown("### ✅ Matching Skills")

                    if analysis["matching_skills"]:

                        for skill in analysis["matching_skills"]:
                            st.success(skill)

                    else:

                        st.info("No recognized matching skills found.")

            with missing_col:

                with st.container(border=True):

                    st.markdown("### 📌 Skills to Consider Adding")

                    if analysis["missing_skills"]:

                        for skill in analysis["missing_skills"]:
                            st.warning(skill)

                    else:

                        st.success(
                            "Every recognized job-description skill "
                            "also appears in your resume."
                        )

            # ---------------- DETECTED SKILLS ----------------

            with st.expander("🔍 See all detected skills"):

                resume_col, job_col = st.columns(2)

                with resume_col:

                    st.markdown("**Skills found in resume**")

                    st.write(
                        ", ".join(analysis["resume_skills"])
                        or "None recognized"
                    )

                with job_col:

                    st.markdown("**Skills found in job description**")

                    st.write(
                        ", ".join(analysis["job_skills"])
                        or "None recognized"
                    )

            # ---------------- SUGGESTIONS ----------------

            st.markdown(
                '<div class="section-title">✨ Resume Improvement Suggestions</div>',
                unsafe_allow_html=True,
            )

            with st.container(border=True):

                st.markdown(suggestions)

            # ---------------- PDF REPORT ----------------

            report = (
                f"Skill match: {analysis['match_percentage']}%\n"
                f"Text similarity: {analysis['text_similarity']}%\n"
                f"Matching skills: "
                f"{', '.join(analysis['matching_skills']) or 'None'}\n"
                f"Skills to consider adding: "
                f"{', '.join(analysis['missing_skills']) or 'None'}\n\n"
                f"Suggestions:\n{suggestions}\n"
            )

            st.markdown(
                '<div class="section-title">📥 Download Your Report</div>',
                unsafe_allow_html=True,
            )

            pdf_file = create_pdf(report)

            st.download_button(
                label="⬇️ Download Analysis Report",
                data=pdf_file,
                file_name="AI_Resume_Analysis_Report.pdf",
                mime="application/pdf",
            )

            st.success("Your analysis report is ready to download!")

        except ValueError as error:

            st.error(str(error))

        except Exception as error:

            st.error(
                f"The analysis could not be completed: {error}"
            )


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    Built with Streamlit | AI Job Description Analyzer
</div>
""", unsafe_allow_html=True)
