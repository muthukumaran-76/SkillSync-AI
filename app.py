
import streamlit as st
import tempfile
import os
import re
import plotly.express as px
import pandas as pd
import io
from datetime import datetime

from resume_parser import extract_resume_text
from ats_checker import analyze_ats_resume
from skill_extractor import extract_skills
from job_analyzer import analyze_job_description
from combined_matcher import analyze_resume
from recommendation_engine import (
    generate_recommendations,
    generate_job_role_recommendations
)
from resume_improver import generate_resume_suggestions
from history_manager import (
    initialize_database,
    save_analysis,
    get_all_analyses
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="SkillSync AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Prepare the local SQLite database for analysis history.
initialize_database()


# ==========================================
# NAVIGATION AND PERSISTENT INPUT CALLBACKS
# ==========================================

def open_resume_analysis():
    st.session_state["page_navigation"] = "Resume Analysis"


def save_uploaded_resume():
    """Keep uploaded file bytes outside the file-uploader widget state."""
    uploaded_file = st.session_state.get("resume_uploader")

    if uploaded_file is not None:
        st.session_state["saved_resume_bytes"] = uploaded_file.getvalue()
        st.session_state["saved_resume_name"] = uploaded_file.name
        # A different resume means the previous analysis is no longer current.
        st.session_state.pop("last_analysis", None)


def save_job_description():
    """Preserve the job description when its page is not being displayed."""
    st.session_state["saved_job_description"] = st.session_state.get(
        "job_description_input", ""
    )
    # A changed job description means the previous analysis is no longer current.
    st.session_state.pop("last_analysis", None)




def normalize_history_score(value):
    """Convert SQLite REAL values, including legacy NumPy BLOBs, into floats."""
    import struct

    if value is None or value == "":
        return 0.0

    if isinstance(value, (bytes, bytearray, memoryview)):
        raw_value = bytes(value)

        # NumPy float32/float64 values can be stored by sqlite3 as binary BLOBs.
        if len(raw_value) == 4:
            return float(struct.unpack("<f", raw_value)[0])

        if len(raw_value) == 8:
            return float(struct.unpack("<d", raw_value)[0])

        # Also support BLOBs that contain numeric text.
        try:
            value = raw_value.decode("utf-8").strip()
        except UnicodeDecodeError as error:
            raise ValueError(
                "A saved score contains an unsupported binary value."
            ) from error

    return float(value)


# ==========================================
# PDF REPORT GENERATION
# ==========================================

def create_analysis_pdf(analysis, job_description):
    """Build a downloadable PDF report with scores, chart and learning advice."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
    )
    from reportlab.graphics.shapes import Drawing, String, Rect
    from xml.sax.saxutils import escape

    buffer = io.BytesIO()
    document = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"],
        textColor=colors.HexColor("#5B21B6"),
        alignment=TA_CENTER, fontSize=22, leading=27, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", parent=styles["Heading2"],
        textColor=colors.HexColor("#5B21B6"),
        spaceBefore=12, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="SmallBody", parent=styles["BodyText"],
        fontSize=9, leading=13, spaceAfter=3
    ))

    story = [
        Paragraph("SkillSync AI", styles["ReportTitle"]),
        Paragraph("Resume Analysis Report", styles["Heading2"]),
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            styles["SmallBody"]
        ),
        Spacer(1, 10)
    ]

    # Supports plain text and common Markdown job-title headings.
    title_match = re.search(
        r"(?im)^\s*#?\s*(?:\*\*)?(?:job title|position)(?:\*\*)?\s*:\s*(.*?)(?=\s+\*\*|$)",
        job_description
    )
    job_title = title_match.group(1).strip(" *#") if title_match else "Not specified"

    story.extend([
        Paragraph("Candidate &amp; Job Details", styles["SectionHeading"]),
        Paragraph(
            f"<b>Resume:</b> {escape(str(analysis.get('resume_name', 'Unknown')))}<br/>"
            f"<b>Target role:</b> {escape(job_title)}",
            styles["SmallBody"]
        ),
        Paragraph("Matching Scores", styles["SectionHeading"])
    ])

    score_items = [
        ("Combined matching score", float(analysis["combined_score"])),
        ("TF-IDF similarity", float(analysis["tfidf_score"])),
        ("Semantic similarity", float(analysis["semantic_score"])),
        ("Skill coverage", float(analysis["skill_coverage"]))
    ]
    score_rows = [["Metric", "Score"]] + [
        [label, f"{score:.2f}%"] for label, score in score_items
    ]
    score_table = Table(score_rows, colWidths=[105 * mm, 45 * mm])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4C1D95")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D8B4FE")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F5F3FF")]),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))
    story.append(score_table)

    # Lightweight vector chart: remains sharp when printed or zoomed.
    story.append(Paragraph("Matching Score Chart", styles["SectionHeading"]))
    chart = Drawing(155 * mm, 55 * mm)
    chart_labels = [
        ("Combined", score_items[0][1], colors.HexColor("#7C3AED")),
        ("TF-IDF", score_items[1][1], colors.HexColor("#6366F1")),
        ("Semantic", score_items[2][1], colors.HexColor("#0891B2")),
        ("Skill coverage", score_items[3][1], colors.HexColor("#059669"))
    ]
    chart_width = 100 * mm
    for idx, (label, value, fill_color) in enumerate(chart_labels):
        y = 42 * mm - idx * 12 * mm
        chart.add(String(0, y + 2 * mm, label, fontSize=8, fillColor=colors.HexColor("#29213A")))
        chart.add(Rect(34 * mm, y, chart_width, 5 * mm,
                       fillColor=colors.HexColor("#EEEAF5"), strokeColor=None))
        chart.add(Rect(34 * mm, y, chart_width * max(0, min(100, value)) / 100,
                       5 * mm, fillColor=fill_color, strokeColor=None))
        chart.add(String(138 * mm, y + 1 * mm, f"{value:.1f}%", fontSize=8,
                         fillColor=colors.HexColor("#29213A")))
    story.append(chart)

    matching = analysis.get("matching_skills", [])
    missing = analysis.get("missing_skills", [])
    resume_skills = analysis.get("resume_skills", [])

    story.append(Paragraph("Matching Skills", styles["SectionHeading"]))
    story.append(Paragraph(
        escape(", ".join(matching) if matching else "No matching skills detected."),
        styles["SmallBody"]
    ))

    story.append(Paragraph("Missing Skills", styles["SectionHeading"]))
    story.append(Paragraph(
        escape(", ".join(missing) if missing else "No missing skills detected."),
        styles["SmallBody"]
    ))

    story.append(Paragraph("Personalized Learning Recommendations", styles["SectionHeading"]))
    learning_recommendations = generate_recommendations(missing) if missing else {}
    if learning_recommendations:
        for skill, details in learning_recommendations.items():
            section = [
                Paragraph(f"<b>{escape(str(skill))}</b>", styles["SmallBody"]),
                Paragraph(escape(str(details.get("description", "")),), styles["SmallBody"])
            ]
            topics = details.get("topics", [])
            if topics:
                section.append(Paragraph(
                    "<b>Suggested topics:</b> " + escape(", ".join(map(str, topics))),
                    styles["SmallBody"]
                ))
            project = details.get("project")
            if project:
                section.append(Paragraph(
                    "<b>Practice project:</b> " + escape(str(project)),
                    styles["SmallBody"]
                ))
            story.append(KeepTogether(section))
            story.append(Spacer(1, 4))
    elif missing:
        story.append(Paragraph(
            "No learning paths are currently available for the detected missing skills.",
            styles["SmallBody"]
        ))
    else:
        story.append(Paragraph(
            "No missing skills were detected by the current skill-matching rules.",
            styles["SmallBody"]
        ))

    story.append(Paragraph("Resume Skills Detected", styles["SectionHeading"]))
    story.append(Paragraph(
        escape(", ".join(resume_skills) if resume_skills else "No technical skills detected."),
        styles["SmallBody"]
    ))

    story.append(Paragraph("Job Description", styles["SectionHeading"]))
    safe_job_text = escape(job_description).replace("\n", "<br/>")
    story.append(Paragraph(safe_job_text, styles["SmallBody"]))

    story.extend([
        Spacer(1, 14),
        Paragraph(
            "<b>Interpretation note:</b> Scores are experimental similarity and "
            "skill-coverage measures. They are not hiring probabilities or "
            "guarantees of job suitability. Learning suggestions come from the "
            "project's current recommendation database. Review the resume and "
            "job requirements manually.",
            styles["SmallBody"]
        )
    ])

    document.build(story)
    buffer.seek(0)
    return buffer.getvalue()


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(ellipse at top right, #21103B 0%, transparent 45%),
        #0B0717;
    color: #F5F0FF;
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #21103D 0%,
        #170B2B 60%,
        #10081F 100%
    );
    border-right: 1px solid #39205B;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #E5D9FF !important;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 9px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,0.035);
    border: 1px solid transparent;
    border-radius: 12px;
    padding: 12px 14px;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(139,92,246,0.20);
    border-color: #7544BD;
}

[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
    display: none;
}

[data-testid="stSidebar"] hr {
    border-color: #493064;
}

.main-title {
    font-size: 40px;
    font-weight: 800;
    letter-spacing: -1px;
    color: #FFFFFF;
}

.gradient-text {
    background: linear-gradient(
        90deg,
        #C084FC,
        #818CF8,
        #22D3EE
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    color: #B8A9D2;
    font-size: 15px;
    line-height: 1.7;
}

h1, h2, h3 {
    color: #F5F0FF !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #24143D, #171027);
    border: 1px solid #493064;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 5px 20px rgba(0,0,0,0.18);
}

div[data-testid="stMetricLabel"] {
    color: #C5B5E0 !important;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 750;
}

.stTextArea textarea,
.stTextInput input {
    background-color: #171027 !important;
    color: #FFFFFF !important;
    border: 1px solid #493064 !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploader"] {
    background: #171027;
    border: 1px dashed #8154B5;
    border-radius: 14px;
    padding: 12px;
}

.stButton > button {
    background: linear-gradient(
        100deg,
        #7C3AED,
        #A855F7,
        #06B6D4
    );
    color: white !important;
    border: none;
    border-radius: 12px;
    padding: 12px 20px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    box-shadow: 0 0 22px rgba(168,85,247,0.45);
    transform: translateY(-1px);
}

[data-testid="stExpander"] {
    background: #171027;
    border: 1px solid #493064;
    border-radius: 12px;
}

hr {
    border-color: #39264E !important;
}

[data-testid="stCaptionContainer"] {
    color: #AA9ABF !important;
}

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #9333EA, #06B6D4);
}

/* Dashboard cards */

.home-card {
    background: linear-gradient(145deg, #281541, #171027);
    border: 1px solid #493064;
    border-radius: 17px;
    padding: 23px;
    min-height: 165px;
    margin-bottom: 12px;
}

.home-card-icon {
    font-size: 28px;
    margin-bottom: 12px;
}

.home-card-title {
    color: #FFFFFF;
    font-size: 18px;
    font-weight: 750;
    margin-bottom: 8px;
}

.home-card-description {
    color: #B8A9D2;
    font-size: 13px;
    line-height: 1.6;
}

.hero-card {
    background: linear-gradient(
        115deg,
        #35175D,
        #20204B,
        #12334B
    );
    border: 1px solid #65458B;
    border-radius: 20px;
    padding: 30px;
    margin-top: 15px;
    margin-bottom: 25px;
}

.hero-label {
    color: #C4B5FD;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero-heading {
    color: white;
    font-size: 29px;
    font-weight: 800;
    margin-top: 10px;
}

.hero-description {
    color: #D5C9E8;
    font-size: 14px;
    margin-top: 10px;
    line-height: 1.7;
}

.footer-text {
    text-align: center;
    color: #8979A5;
    font-size: 12px;
    padding-top: 30px;
}


/* Premium UI refinements */
html, body, [class*="css"] {
    font-family: Inter, ui-sans-serif, system-ui, -apple-system,
                 BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.stApp { background-attachment: fixed; }
.block-container {
    padding-left: clamp(1.2rem, 3vw, 3rem);
    padding-right: clamp(1.2rem, 3vw, 3rem);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1rem; }
[data-testid="stSidebar"] [role="radiogroup"] label {
    transition: background 180ms ease, border-color 180ms ease,
                transform 180ms ease, box-shadow 180ms ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(105deg, rgba(124,58,237,0.34),
                                rgba(34,211,238,0.12)) !important;
    border: 1px solid rgba(192,132,252,0.62) !important;
    box-shadow: inset 3px 0 0 #A78BFA, 0 5px 18px rgba(0,0,0,0.16);
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    transform: translateX(2px);
}
.main-title { line-height: 1.18; margin-bottom: 0.45rem; }
.subtitle { max-width: 850px; }
.home-card, .hero-card {
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 32px rgba(0,0,0,0.20);
    transition: transform 200ms ease, border-color 200ms ease,
                box-shadow 200ms ease;
}
.home-card:hover {
    transform: translateY(-4px);
    border-color: rgba(192,132,252,0.78);
    box-shadow: 0 16px 36px rgba(0,0,0,0.30),
                0 0 22px rgba(139,92,246,0.10);
}
.home-card-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 48px;
    height: 48px;
    border-radius: 14px;
    background: rgba(167,139,250,0.13);
    border: 1px solid rgba(167,139,250,0.20);
}
.hero-card { box-shadow: 0 16px 42px rgba(0,0,0,0.24); }
.hero-heading { line-height: 1.25; max-width: 850px; }
div[data-testid="stMetric"] {
    min-height: 118px;
    transition: transform 180ms ease, border-color 180ms ease;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    border-color: rgba(192,132,252,0.72);
}
div[data-testid="stMetricLabel"] p {
    color: #C5B5E0 !important;
    font-weight: 600;
}
.stTextArea textarea, .stTextInput input,
[data-testid="stNumberInput"] input {
    transition: border-color 160ms ease, box-shadow 160ms ease;
}
.stTextArea textarea:focus, .stTextInput input:focus,
[data-testid="stNumberInput"] input:focus {
    border-color: #A78BFA !important;
    box-shadow: 0 0 0 2px rgba(167,139,250,0.18) !important;
}
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: #171027;
    border-color: #493064;
    border-radius: 11px;
}
.stButton > button, .stDownloadButton > button {
    min-height: 2.8rem;
    box-shadow: 0 6px 18px rgba(124,58,237,0.16);
}
.stButton > button:focus, .stDownloadButton > button:focus {
    outline: 2px solid #C084FC;
    outline-offset: 2px;
}
.stDownloadButton > button {
    background: linear-gradient(100deg, #433078, #24516A);
    color: #FFFFFF !important;
    border: 1px solid rgba(192,132,252,0.35);
    border-radius: 12px;
    font-weight: 700;
    transition: all 180ms ease;
}
.stDownloadButton > button:hover {
    border-color: #C084FC;
    box-shadow: 0 0 20px rgba(34,211,238,0.18);
    transform: translateY(-1px);
}
[data-testid="stFileUploader"] section { border-radius: 11px; }
[data-testid="stFileUploader"] button { border-radius: 9px; }
[data-testid="stExpander"] {
    box-shadow: 0 5px 18px rgba(0,0,0,0.12);
    overflow: hidden;
}
[data-testid="stExpander"] summary { font-weight: 650; }
[data-testid="stAlert"] {
    border-radius: 12px;
    border: 1px solid rgba(167,139,250,0.22);
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid #493064;
    border-radius: 12px;
    overflow: hidden;
}
[data-testid="stPlotlyChart"] {
    background: rgba(23,16,39,0.48);
    border: 1px solid rgba(73,48,100,0.72);
    border-radius: 15px;
    padding: 8px;
}
[data-testid="stProgressBar"] {
    background: rgba(73,48,100,0.55);
    border-radius: 999px;
    overflow: hidden;
}
a { color: #C4B5FD !important; }
a:hover { color: #67E8F9 !important; }
@media (max-width: 768px) {
    .block-container { padding-top: 1.25rem; padding-bottom: 2rem; }
    .main-title {
        font-size: clamp(1.8rem, 7vw, 2.5rem);
        letter-spacing: -0.6px;
    }
    .hero-card { padding: 22px; border-radius: 16px; }
    .hero-heading { font-size: 23px; }
    div[data-testid="stMetric"] { padding: 14px; min-height: 100px; }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        transition-duration: 0.01ms !important;
        animation-duration: 0.01ms !important;
        scroll-behavior: auto !important;
    }
}


/* Final consistency fixes: sidebar, expanders and metric contrast */
[data-testid="stSidebar"] [role="radiogroup"] {
    width: 100% !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 9px !important;
}
[data-testid="stSidebar"] [role="radiogroup"] > label {
    width: 100% !important;
    min-width: 100% !important;
    min-height: 52px !important;
    box-sizing: border-box !important;
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    margin: 0 !important;
    padding: 10px 13px !important;
    white-space: normal !important;
}
[data-testid="stSidebar"] [role="radiogroup"] > label > div:last-child {
    flex: 1 1 auto !important;
    min-width: 0 !important;
    display: flex !important;
    align-items: center !important;
}
[data-testid="stSidebar"] [role="radiogroup"] > label p,
[data-testid="stSidebar"] [role="radiogroup"] > label span {
    color: #EDE5FF !important;
    line-height: 1.3 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {
    min-height: 52px !important;
}

/* Keep expander headers dark and readable in every page */
[data-testid="stExpander"] details > summary,
[data-testid="stExpander"] details > summary:hover {
    background: linear-gradient(100deg, #24143D, #1B1230) !important;
    color: #F5F0FF !important;
    border-radius: 11px !important;
}
[data-testid="stExpander"] details > summary *,
[data-testid="stExpander"] details > summary p,
[data-testid="stExpander"] details > summary span,
[data-testid="stExpander"] details > summary svg {
    color: #F5F0FF !important;
    fill: #F5F0FF !important;
}
[data-testid="stExpander"] details[open] > summary {
    border-bottom: 1px solid #493064 !important;
    border-radius: 11px 11px 0 0 !important;
}

/* Increase metric label contrast on all dashboards and result pages */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] *,
[data-testid="stMetricLabel"] p,
[data-testid="stMetricLabel"] label {
    color: #D8C9F2 !important;
    opacity: 1 !important;
}
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    color: #FFFFFF !important;
    opacity: 1 !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 4px 20px 4px;">
        <div style="font-size:27px;font-weight:800;color:white;">
            🎯 SkillSync AI
        </div>
        <div style="font-size:12px;color:#B8A9D2;">
            INTELLIGENT CAREER ASSISTANT
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        "<p style='font-size:11px;letter-spacing:2px;"
        "color:#A78BFA;font-weight:700;'>WORKSPACE</p>",
        unsafe_allow_html=True
    )

    selected_page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Resume Analysis",
            "ATS Resume Checker",
            "Skill Recommendations",
            "Resume Improvement",
            "Analysis History",
            "About SkillSync AI"
        ],
        key="page_navigation",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("""
    <div style="
        background:linear-gradient(145deg,#39205B,#201039);
        border:1px solid #62418B;
        border-radius:14px;
        padding:16px;
    ">
        <div style="font-size:20px;">✨</div>
        <div style="font-weight:700;color:white;">
            AI-Powered Analysis
        </div>
        <div style="font-size:12px;color:#C4B5FD;margin-top:5px;">
            Smarter career preparation with NLP and machine learning.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# DASHBOARD PAGE
# ==========================================

if selected_page == "Dashboard":

    st.markdown(
        '<div class="main-title">Welcome to '
        '<span class="gradient-text">SkillSync AI</span> 👋</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your intelligent career and resume '
        'analysis platform.</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="hero-card">
        <div class="hero-label">AI-POWERED CAREER INTELLIGENCE</div>
        <div class="hero-heading">
            Discover your next career opportunity.
        </div>
        <div class="hero-description">
            Analyse your resume, compare your skills with job requirements
            and discover the knowledge you need to grow professionally.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Platform Overview")

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    kpi1.metric("🧠 AI Models", "2", "TF-IDF + Transformer")
    kpi2.metric("📄 Resume Formats", "2", "PDF and DOCX")
    kpi3.metric("🎯 Core Features", "4", "Analysis tools")
    kpi4.metric("⚡ Matching Methods", "3", "Combined scoring")

    st.divider()

    st.subheader("✨ Explore SkillSync AI")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="home-card">
            <div class="home-card-icon">📄</div>
            <div class="home-card-title">Resume Analysis</div>
            <div class="home-card-description">
                Extract resume content, identify technical skills
                and understand your professional profile.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="home-card">
            <div class="home-card-icon">🤖</div>
            <div class="home-card-title">AI Job Matching</div>
            <div class="home-card-description">
                Compare resumes and job descriptions using TF-IDF
                and semantic similarity.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="home-card">
            <div class="home-card-icon">🎯</div>
            <div class="home-card-title">Skill Gap Detection</div>
            <div class="home-card-description">
                Discover which required skills are present
                and which skills need improvement.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="home-card">
            <div class="home-card-icon">📚</div>
            <div class="home-card-title">Career Recommendations</div>
            <div class="home-card-description">
                Build a learning roadmap based on the skills
                needed for your target job.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("🚀 Start Your Resume Analysis")

    st.write(
        "Upload your resume and a target job description to receive "
        "your personalised matching report."
    )

    st.button(
        "Open Resume Analysis →",
        use_container_width=True,
        on_click=open_resume_analysis
    )

    st.markdown(
        '<div class="footer-text">SkillSync AI • Intelligent Career Assistant</div>',
        unsafe_allow_html=True
    )


# ==========================================
# RESUME ANALYSIS PAGE
# ==========================================

elif selected_page == "Resume Analysis":

    st.markdown(
        '<div class="main-title">📄 Resume '
        '<span class="gradient-text">Analysis</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Understand how your resume aligns '
        'with your target job.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # The file-uploader widget itself may reset when another page is opened.
    # Store its bytes and filename separately in session state so the user
    # can return to this page without uploading the same resume again.
    uploaded_resume = st.file_uploader(
        "Upload your resume (PDF or DOCX)",
        type=["pdf", "docx"],
        key="resume_uploader",
        on_change=save_uploaded_resume
    )

    if st.session_state.get("saved_resume_name"):
        st.success(
            f"Saved resume: {st.session_state['saved_resume_name']} — "
            "available for analysis. Upload another file to replace it."
        )

    # Restore the saved text into the widget whenever this page is revisited.
    if "job_description_input" not in st.session_state:
        st.session_state["job_description_input"] = st.session_state.get(
            "saved_job_description", ""
        )

    job_description = st.text_area(
        "Paste the job description",
        height=200,
        placeholder="Paste the complete job description here...",
        key="job_description_input",
        on_change=save_job_description
    )

    # Keep the latest text available even if the user navigates away
    # without triggering another widget callback.
    st.session_state["saved_job_description"] = job_description

    analyze_button = st.button(
        "🚀 Analyze Resume",
        use_container_width=True
    )

    # Re-run the analysis display whenever this page is revisited if a previous
    # analysis exists. Inputs are preserved, so the same report is restored.
    if analyze_button or st.session_state.get("last_analysis"):

        saved_resume_bytes = st.session_state.get("saved_resume_bytes")
        saved_resume_name = st.session_state.get("saved_resume_name")

        if saved_resume_bytes is None or saved_resume_name is None:

            st.warning("Please upload your resume.")

        elif not job_description.strip():

            st.warning("Please enter a job description.")

        else:

            temp_path = None

            try:

                with st.spinner(
                    "Analysing your resume using AI models..."
                ):

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=os.path.splitext(saved_resume_name)[1]
                    ) as temp_file:

                        temp_file.write(saved_resume_bytes)
                        temp_path = temp_file.name

                    resume_text = extract_resume_text(temp_path)

                    if not resume_text:

                        st.error("Unable to extract resume text.")

                    else:

                        resume_skills = extract_skills(resume_text)

                        required_skills = analyze_job_description(
                            job_description
                        )

                        results = analyze_resume(
                            temp_path,
                            job_description
                        )

                        if results is None:

                            st.error(
                                "Unable to calculate matching scores."
                            )

                        else:

                            matching_skills = results["matching_skills"]
                            missing_skills = results["missing_skills"]

                            tfidf_score = results["tfidf_score"]
                            semantic_score = results["semantic_score"]
                            skill_coverage = results["skill_score"]
                            combined_score = results["combined_score"]

                            # Save the latest analysis so other pages can use it
                            st.session_state["last_analysis"] = {
                                "resume_name": saved_resume_name,
                                "resume_text": resume_text,
                                "job_description": job_description,
                                "resume_skills": resume_skills,
                                "required_skills": required_skills,
                                "matching_skills": matching_skills,
                                "missing_skills": missing_skills,
                                "tfidf_score": tfidf_score,
                                "semantic_score": semantic_score,
                                "skill_coverage": skill_coverage,
                                "combined_score": combined_score
                            }

                            # Store a database record only when the user clicks
                            # Analyze Resume. Page navigation reruns must not
                            # create duplicate history entries.
                            if analyze_button:
                                save_analysis(
                                    resume_filename=saved_resume_name,
                                    job_description=job_description,
                                    tfidf_score=tfidf_score,
                                    semantic_score=semantic_score,
                                    skill_score=skill_coverage,
                                    combined_score=combined_score,
                                    matching_skills=matching_skills,
                                    missing_skills=missing_skills
                                )

                            st.success(
                                "Resume analysis completed successfully!"
                            )

                            try:
                                pdf_report = create_analysis_pdf(
                                    st.session_state["last_analysis"],
                                    job_description
                                )
                                st.download_button(
                                    label="📥 Download Analysis Report (PDF)",
                                    data=pdf_report,
                                    file_name="SkillSync_AI_Analysis_Report.pdf",
                                    mime="application/pdf",
                                    use_container_width=True,
                                    key="download_analysis_pdf"
                                )
                            except ImportError:
                                st.warning(
                                    "PDF export requires ReportLab. Install it with: "
                                    "pip install reportlab"
                                )
                            except Exception as pdf_error:
                                st.error(f"Could not generate PDF report: {pdf_error}")

                            st.divider()

                            st.header("📊 Analysis Dashboard")

                            st.subheader(
                                "🎯 Overall Resume–Job Match Score"
                            )

                            score_col1, score_col2 = st.columns([1, 2])

                            with score_col1:

                                st.metric(
                                    "Combined Matching Score",
                                    f"{combined_score:.2f}%"
                                )

                            with score_col2:

                                st.markdown(
                                    f"""
                                    <div style="
                                        background:linear-gradient(
                                            110deg,#39205B,#172D46
                                        );
                                        border:1px solid #7951A6;
                                        border-radius:15px;
                                        padding:20px;
                                    ">
                                        <div style="color:#C4B5FD;
                                            font-size:13px;">
                                            OVERALL COMPATIBILITY
                                        </div>
                                        <div style="font-size:27px;
                                            font-weight:800;color:white;">
                                            {combined_score:.2f}%
                                        </div>
                                        <div style="
                                            background:#49345F;
                                            height:9px;
                                            border-radius:10px;
                                            margin-top:12px;
                                        ">
                                            <div style="
                                                background:linear-gradient(
                                                    90deg,#A855F7,#22D3EE
                                                );
                                                height:9px;
                                                width:{max(0,min(100,combined_score))}%;
                                                border-radius:10px;
                                            "></div>
                                        </div>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )

                            st.caption(
                                "Experimental weighted score, not a hiring probability."
                            )

                            st.divider()

                            st.subheader("📌 Resume Insights")

                            metric1, metric2, metric3, metric4 = st.columns(4)

                            metric1.metric("📄 Resume Skills", len(resume_skills))
                            metric2.metric("💼 Required Skills", len(required_skills))
                            metric3.metric("✅ Matching Skills", len(matching_skills))
                            metric4.metric("❌ Missing Skills", len(missing_skills))

                            st.divider()

                            st.subheader("🤖 AI Matching Model Performance")

                            score1, score2, score3 = st.columns(3)

                            score1.metric(
                                "TF-IDF Similarity",
                                f"{tfidf_score:.2f}%"
                            )

                            score2.metric(
                                "Semantic Similarity",
                                f"{semantic_score:.2f}%"
                            )

                            score3.metric(
                                "Skill Coverage",
                                f"{skill_coverage:.2f}%"
                            )

                            score_data = pd.DataFrame({
                                "Model": [
                                    "TF-IDF",
                                    "Semantic Similarity",
                                    "Skill Coverage"
                                ],
                                "Score": [
                                    tfidf_score,
                                    semantic_score,
                                    skill_coverage
                                ]
                            })

                            score_chart = px.bar(
                                score_data,
                                x="Model",
                                y="Score",
                                color="Model",
                                text="Score",
                                title="Matching Model Comparison",
                                color_discrete_sequence=[
                                    "#A855F7",
                                    "#6366F1",
                                    "#22D3EE"
                                ]
                            )

                            score_chart.update_traces(
                                texttemplate="%{text:.2f}%",
                                textposition="outside"
                            )

                            score_chart.update_layout(
                                template="plotly_dark",
                                paper_bgcolor="#0B0717",
                                plot_bgcolor="#0B0717",
                                showlegend=False,
                                yaxis_title="Score (%)",
                                yaxis_range=[0, 110]
                            )

                            st.plotly_chart(
                                score_chart,
                                use_container_width=True
                            )

                            st.divider()

                            st.subheader("📈 Skill Coverage Overview")

                            chart1, chart2 = st.columns(2)

                            with chart1:

                                if required_skills:

                                    coverage_data = pd.DataFrame({
                                        "Category": [
                                            "Matching Skills",
                                            "Missing Skills"
                                        ],
                                        "Count": [
                                            len(matching_skills),
                                            len(missing_skills)
                                        ]
                                    })

                                    fig = px.pie(
                                        coverage_data,
                                        names="Category",
                                        values="Count",
                                        hole=0.68,
                                        color="Category",
                                        color_discrete_map={
                                            "Matching Skills": "#22D3A6",
                                            "Missing Skills": "#F05285"
                                        }
                                    )

                                    fig.update_traces(
                                        textinfo="percent"
                                    )

                                    fig.update_layout(
                                        title="Resume Skill Coverage",
                                        template="plotly_dark",
                                        paper_bgcolor="#0B0717",
                                        plot_bgcolor="#0B0717",
                                        annotations=[{
                                            "text": f"{skill_coverage:.2f}%",
                                            "x": 0.5,
                                            "y": 0.5,
                                            "font_size": 23,
                                            "showarrow": False
                                        }]
                                    )

                                    st.plotly_chart(
                                        fig,
                                        use_container_width=True
                                    )

                                else:

                                    st.info("No required skills identified.")

                            with chart2:

                                if required_skills:

                                    comparison_data = pd.DataFrame({
                                        "Skill": required_skills,
                                        "Status": [
                                            "Matching"
                                            if skill in matching_skills
                                            else "Missing"
                                            for skill in required_skills
                                        ]
                                    })

                                    fig2 = px.bar(
                                        comparison_data,
                                        x="Skill",
                                        color="Status",
                                        color_discrete_map={
                                            "Matching": "#22D3A6",
                                            "Missing": "#F05285"
                                        },
                                        title="Matching vs Missing Skills"
                                    )

                                    fig2.update_layout(
                                        template="plotly_dark",
                                        paper_bgcolor="#0B0717",
                                        plot_bgcolor="#0B0717",
                                        xaxis_tickangle=-45,
                                        margin=dict(b=120)
                                    )

                                    st.plotly_chart(
                                        fig2,
                                        use_container_width=True
                                    )

                                else:

                                    st.info(
                                        "No skills available for comparison."
                                    )

                            st.divider()

                            st.header("🧠 Detailed Skill Analysis")

                            skill_col1, skill_col2 = st.columns(2)

                            with skill_col1:

                                st.subheader("✅ Matching Skills")

                                if matching_skills:

                                    for skill in matching_skills:
                                        st.success(skill)

                                else:

                                    st.info("No matching skills found.")

                            with skill_col2:

                                st.subheader("❌ Missing Skills")

                                if missing_skills:

                                    for skill in missing_skills:
                                        st.error(skill)

                                else:

                                    st.success("No missing skills!")

                            with st.expander("📄 View Extracted Resume Text"):
                                st.write(resume_text)

                            with st.expander("📋 View All Resume Skills"):
                                st.write(resume_skills)

                            with st.expander("💼 View All Required Job Skills"):
                                st.write(required_skills)

                            st.divider()

                            st.caption(
                                "Combined score weights: 20% TF-IDF, "
                                "40% semantic similarity and 40% skill coverage. "
                                "These weights are experimental."
                            )

            except Exception as error:

                st.error(f"Error processing resume: {error}")

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)


# ==========================================
# ATS RESUME CHECKER PAGE
# ==========================================

elif selected_page == "ATS Resume Checker":

    st.markdown(
        '<div class="main-title">📋 ATS Resume '
        '<span class="gradient-text">Checker</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Review basic resume structure, contact details '
        'and keyword overlap with a target job description.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.info(
        "You can upload a resume here or reuse the resume already saved in "
        "Resume Analysis. This is a transparent, rule-based checklist, "
        "not a real employer ATS simulation."
    )

    ats_uploaded_file = st.file_uploader(
        "Upload a resume (PDF or DOCX)",
        type=["pdf", "docx"],
        key="ats_resume_uploader"
    )

    ats_job_description = st.text_area(
        "Paste the target job description (optional)",
        value=st.session_state.get("saved_job_description", ""),
        height=180,
        placeholder="Paste the job description to check basic keyword overlap...",
        key="ats_job_description_input"
    )

    if st.button("🔍 Check Resume", use_container_width=True):

        if ats_uploaded_file is not None:
            ats_resume_bytes = ats_uploaded_file.getvalue()
            ats_resume_name = ats_uploaded_file.name
        else:
            ats_resume_bytes = st.session_state.get("saved_resume_bytes")
            ats_resume_name = st.session_state.get("saved_resume_name")

        if not ats_resume_bytes or not ats_resume_name:
            st.warning(
                "Please upload a resume here or upload one first in Resume Analysis."
            )
        else:
            ats_temp_path = None

            try:
                with st.spinner("Checking your resume..."):
                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=os.path.splitext(ats_resume_name)[1]
                    ) as ats_temp_file:
                        ats_temp_file.write(ats_resume_bytes)
                        ats_temp_path = ats_temp_file.name

                    ats_resume_text = extract_resume_text(ats_temp_path)

                    if not ats_resume_text:
                        st.error(
                            "Unable to extract readable text from this resume. "
                            "Please check the file or try another PDF/DOCX."
                        )
                    else:
                        ats_result = analyze_ats_resume(
                            ats_resume_text,
                            ats_job_description
                        )
                        st.session_state["last_ats_result"] = ats_result
                        st.session_state["last_ats_resume_name"] = ats_resume_name

            except Exception as ats_error:
                st.error(f"Could not check this resume: {ats_error}")
            finally:
                if ats_temp_path and os.path.exists(ats_temp_path):
                    os.remove(ats_temp_path)

    if st.session_state.get("last_ats_result"):
        ats_result = st.session_state["last_ats_result"]

        st.divider()
        st.subheader(
            f"Results for {st.session_state.get('last_ats_resume_name', 'your resume')}"
        )

        score_col, passed_col = st.columns(2)
        score_col.metric(
            "ATS Checklist Score",
            f"{ats_result['checklist_score']:.2f}%"
        )
        passed_col.metric(
            "Checks Passed",
            f"{ats_result['checks_passed']} / {ats_result['checks_total']}"
        )
        st.progress(ats_result["checklist_score"] / 100)

        st.caption(
            "This percentage represents only the checks listed below. "
            "It is not an ATS acceptance score or a hiring probability."
        )

        for section_title, section_key in [
            ("Contact Details", "contact_checks"),
            ("Resume Sections", "section_checks"),
            ("Readability and Formatting Clues", "readability_checks")
        ]:
            st.markdown(f"**{section_title}**")
            for check in ats_result[section_key]:
                if check["passed"]:
                    st.success(f"✓ {check['item']} — {check['detail']}")
                else:
                    st.warning(f"Review: {check['item']} — {check['detail']}")

        keyword_result = ats_result["keyword_analysis"]
        st.subheader("🔑 Job Description Keyword Check")

        if not keyword_result["available"]:
            st.info(keyword_result["message"])
        elif not keyword_result["required_keywords"]:
            st.info(
                "No terms from the checker's current keyword dictionary "
                "were detected in the job description."
            )
        else:
            st.metric("Keyword Overlap", f"{keyword_result['coverage']:.2f}%")
            matched_terms = keyword_result["matched_keywords"]
            missing_terms = keyword_result["missing_keywords"]

            keyword_col1, keyword_col2 = st.columns(2)
            with keyword_col1:
                st.markdown("**Detected in both**")
                if matched_terms:
                    st.success(", ".join(matched_terms))
                else:
                    st.info("No matching dictionary terms detected.")
            with keyword_col2:
                st.markdown("**Not detected in resume text**")
                if missing_terms:
                    st.warning(", ".join(missing_terms))
                else:
                    st.success("All detected job-description terms also appear in the resume text.")

        st.subheader("💡 Suggestions")
        if ats_result["suggestions"]:
            for suggestion in ats_result["suggestions"]:
                st.write(f"• {suggestion}")
        else:
            st.success("No suggestions were generated by the current checklist.")

        st.warning(ats_result["disclaimer"])
        st.caption(
            "Keyword results are limited to a small built-in dictionary. "
            "Only include terms that accurately describe your real skills and experience."
        )


# ==========================================
# SKILL RECOMMENDATIONS PAGE
# ==========================================

elif selected_page == "Skill Recommendations":

    st.markdown(
        '<div class="main-title">Skill '
        '<span class="gradient-text">Recommendations</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Discover what to learn next for your target job.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("📚 Your Personalized Learning Roadmap")

    # Recommendations depend on a completed resume analysis
    if "last_analysis" not in st.session_state:

        st.info(
            "No resume analysis found yet. Open Resume Analysis, "
            "upload your resume, paste a job description and click "
            "Analyze Resume first. Your recommendations will appear here."
        )

    else:

        last_analysis = st.session_state["last_analysis"]
        missing_skills = last_analysis["missing_skills"]

        st.caption(
            f"Recommendations based on your latest analysis: "
            f"{last_analysis['resume_name']}"
        )

        if not missing_skills:

            st.success(
                "No missing skills were identified for this job description. "
                "Your extracted skills cover the skills detected by our current dictionary."
            )

        else:

            recommendations = generate_recommendations(missing_skills)
            unsupported_skills = [
                skill for skill in missing_skills
                if skill not in recommendations
            ]

            st.write(
                f"Your analysis identified **{len(missing_skills)} missing skills**. "
                f"We currently have learning paths for **{len(recommendations)}** of them."
            )

            if recommendations:

                for skill, details in recommendations.items():

                    with st.expander(f"🎯 {skill} – Learning roadmap", expanded=True):

                        st.write(details["description"])

                        st.markdown("**Recommended learning topics**")

                        for topic in details["topics"]:
                            st.write(f"• {topic}")

                        st.markdown("**Practical project**")
                        st.write(details["project"])

            if unsupported_skills:

                st.warning(
                    "We identified these additional missing skills, but our "
                    "learning database does not have recommendations for them yet: "
                    + ", ".join(unsupported_skills)
                )

            st.caption(
                "These are rule-based learning suggestions from our current "
                "recommendation database, not recommendations generated by a trained model."
            )


    st.divider()

    st.subheader("💼 Recommended Job Roles")
    st.write(
        "Explore job roles that align with the technical skills found in your resume."
    )

    resume_skills_for_roles = (
        last_analysis.get("resume_skills", [])
        if "last_analysis" in st.session_state else []
    )

    if not resume_skills_for_roles:

        st.info("No technical skills were extracted from this resume, so job roles cannot be ranked yet.")

    else:

        role_recommendations = generate_job_role_recommendations(
            resume_skills_for_roles
        )

        st.caption(
            "Roles are ranked by the percentage of skills in our predefined role profiles "
            "that were found in your resume."
        )

        for index, role_result in enumerate(role_recommendations, start=1):

            role_name = role_result["role"]
            role_score = role_result["match_percentage"]
            role_matching_skills = role_result["matching_skills"]
            role_missing_skills = role_result["missing_skills"]

            with st.expander(
                f"{index}. {role_name} — {role_score:.2f}% skill coverage",
                expanded=(index == 1)
            ):

                st.progress(max(0.0, min(1.0, role_score / 100)))

                st.markdown("**Skills found in your resume**")

                if role_matching_skills:
                    st.success(" • ".join(role_matching_skills))
                else:
                    st.write("No matching skills found in the current role profile.")

                st.markdown("**Skills to consider developing**")

                if role_missing_skills:
                    st.warning(" • ".join(role_missing_skills))
                else:
                    st.success("All skills in this role profile were found in your resume.")

        st.caption(
            "These are rule-based skill-coverage suggestions based on our predefined role profiles. "
            "They are not hiring probabilities or guarantees of job suitability. "
            "Actual job requirements vary by employer and vacancy."
        )


# ==========================================
# RESUME IMPROVEMENT PAGE
# ==========================================

elif selected_page == "Resume Improvement":

    st.markdown(
        '<div class="main-title">Resume '
        '<span class="gradient-text">Improvement</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Find possible gaps in your resume and get practical suggestions.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    if "last_analysis" not in st.session_state:

        st.info(
            "Complete a Resume Analysis first. Your resume improvement report "
            "will then be generated from the extracted resume text."
        )

    else:

        last_analysis = st.session_state["last_analysis"]
        improvement_job_description = last_analysis.get(
            "job_description",
            st.session_state.get("saved_job_description", "")
        )
        suggestions = generate_resume_suggestions(
            last_analysis["resume_text"],
            improvement_job_description
        )

        st.caption(
            f"Resume being reviewed: {last_analysis['resume_name']}"
        )

        if improvement_job_description.strip():
            st.caption(
                "Job-specific suggestions are based on the job description "
                "used in your latest Resume Analysis."
            )
        else:
            st.info(
                "For job-specific suggestions, add a target job description "
                "in Resume Analysis and run the analysis again."
            )

        if suggestions and isinstance(suggestions[0], dict):

            st.write(
                f"We found **{len(suggestions)} possible improvement areas** "
                "to review in your resume."
            )

            for item in suggestions:

                with st.expander(f"📝 {item['section']}", expanded=True):
                    st.markdown("**What we detected**")
                    st.write(item["issue"])
                    st.markdown("**Suggestion**")
                    st.info(item["suggestion"])

        elif suggestions:

            for suggestion in suggestions:
                st.warning(suggestion)

        else:

            st.success(
                "No improvement suggestions were generated by the current checks. "
                "This does not guarantee that the resume is complete or error-free."
            )

        st.caption(
            "Important: 'Not detected' means the rule-based checker did not find "
            "one of its recognised section headings or patterns. The section may "
            "still exist under a different heading or format. Review the resume "
            "yourself before treating this as a confirmed omission. Suggestions "
            "are guidance, not an automated resume-quality score."
        )



# ==========================================
# ANALYSIS HISTORY PAGE
# ==========================================

elif selected_page == "Analysis History":

    st.markdown(
        '<div class="main-title">Analysis '
        '<span class="gradient-text">History</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Review your previous resume analyses.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    history_records = get_all_analyses()

    if not history_records:
        st.info(
            "No saved analyses yet. Complete a resume analysis to see "
            "your history here."
        )

    else:
        st.success(f"{len(history_records)} saved analysis record(s) found.")

        latest_record = history_records[0]
        latest_combined_score = normalize_history_score(latest_record[6])

        history_metric1, history_metric2, history_metric3 = st.columns(3)
        history_metric1.metric("Total Analyses", len(history_records))
        history_metric2.metric(
            "Latest Match Score",
            f"{latest_combined_score:.2f}%"
        )
        history_metric3.metric(
            "Latest Resume",
            latest_record[1]
        )

        st.divider()
        st.subheader("🗂️ Previous Analyses")

        for record in history_records:
            (
                record_id,
                resume_filename,
                job_description,
                tfidf_score,
                semantic_score,
                skill_score,
                combined_score,
                matching_skills,
                missing_skills,
                created_at
            ) = record

            # SQLite may return a BLOB for a numeric field in older records.
            # Normalize each score before formatting it for display.
            tfidf_score = normalize_history_score(tfidf_score)
            semantic_score = normalize_history_score(semantic_score)
            skill_score = normalize_history_score(skill_score)
            combined_score = normalize_history_score(combined_score)

            with st.expander(
                f"#{record_id} • {resume_filename} • "
                f"Match: {combined_score:.2f}% • {created_at}",
                expanded=(record_id == latest_record[0])
            ):
                score_col1, score_col2, score_col3, score_col4 = st.columns(4)

                score_col1.metric("Combined Score", f"{combined_score:.2f}%")
                score_col2.metric("TF-IDF", f"{tfidf_score:.2f}%")
                score_col3.metric("Semantic", f"{semantic_score:.2f}%")
                score_col4.metric("Skill Coverage", f"{skill_score:.2f}%")

                st.markdown("**Job Description**")
                st.write(job_description)

                st.markdown("**Matching Skills**")
                if matching_skills:
                    st.success(matching_skills)
                else:
                    st.info("No matching skills were recorded.")

                st.markdown("**Missing Skills**")
                if missing_skills:
                    st.warning(missing_skills)
                else:
                    st.success("No missing skills were recorded.")

        st.caption(
            "History is stored locally in the skillsync_history.db SQLite file. "
            "The scores are experimental similarity and skill-coverage measures, "
            "not hiring probabilities."
        )


# ==========================================
# ABOUT PAGE
# ==========================================

elif selected_page == "About SkillSync AI":

    st.markdown(
        '<div class="main-title">About '
        '<span class="gradient-text">SkillSync AI</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">An AI-powered career assistance project.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.write(
        "SkillSync AI analyses resumes against job descriptions "
        "using natural language processing and machine learning."
    )

    st.subheader("Technology Stack")

    tech1, tech2 = st.columns(2)

    with tech1:
        st.write("🐍 Python")
        st.write("🧠 Scikit-learn")
        st.write("🤖 Sentence Transformers")
        st.write("📊 Plotly")

    with tech2:
        st.write("🌐 Streamlit")
        st.write("📝 Natural Language Processing")
        st.write("🔢 TF-IDF")
        st.write("🐼 Pandas")

    st.divider()

    st.caption(
        "SkillSync AI • Intelligent Resume Analysis and Career Recommendations"
    )
