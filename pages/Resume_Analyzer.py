"""ATS Resume Analyzer module."""

import plotly.graph_objects as go
import streamlit as st

from agents.resume_agent import full_resume_analysis
from utils.auth import init_session_state, require_auth
from utils.database import save_resume_analysis
from utils.parser import parse_resume
from utils.ui import apply_custom_css, page_header

st.set_page_config(page_title="Resume Analyzer | CareerAI", page_icon="📄", layout="wide")
init_session_state()
apply_custom_css()

page_header(
    "ATS Resume Analyzer",
    "Parse, score, and optimize your resume for Applicant Tracking Systems",
    "📄",
)

if not require_auth():
    st.warning("Please log in to analyze and save resume results.")
    st.page_link("app.py", label="Go to Login")
    st.stop()

user_id = st.session_state.user_id

uploaded = st.file_uploader(
    "Upload your resume (PDF or TXT)",
    type=["pdf", "txt"],
    help="Upload a PDF resume for ATS analysis",
)

if uploaded:
    with st.spinner("Parsing and analyzing resume..."):
        parsed = parse_resume(uploaded)
        analysis = full_resume_analysis(parsed)

    score = analysis["total_score"]
    st.markdown(f"## ATS Score: **{score}/100**")
    st.progress(score / 100)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Score Breakdown")
        breakdown = analysis["breakdown"]
        labels = list(breakdown.keys())
        values = list(breakdown.values())

        fig = go.Figure(
            data=[
                go.Bar(
                    x=values,
                    y=[l.title() for l in labels],
                    orientation="h",
                    marker_color="#6366F1",
                )
            ]
        )
        fig.update_layout(
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#F1F5F9"),
            xaxis=dict(range=[0, 25], gridcolor="#334155"),
            yaxis=dict(gridcolor="#334155"),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("✅ Skills Detected")
        skills = analysis.get("skills_found", [])
        if skills:
            st.write(", ".join(skills))
        else:
            st.caption("No skills detected. Add a dedicated Skills section.")

        st.subheader("🔑 Top Keywords")
        keywords = analysis.get("keywords_found", [])
        st.write(", ".join(keywords[:15]) if keywords else "None detected")

    st.subheader("⚠️ Missing Sections")
    missing = analysis.get("missing_sections", [])
    if missing:
        for section in missing:
            st.warning(f"Missing: **{section.title()}**")
    else:
        st.success("All critical sections detected!")

    st.subheader("💡 Improvement Suggestions")
    for suggestion in analysis.get("suggestions", []):
        st.markdown(f"- {suggestion}")

    if analysis.get("ai_feedback"):
        st.subheader("🤖 AI Expert Feedback")
        st.markdown(analysis["ai_feedback"])

    if st.button("💾 Save Analysis", type="primary"):
        save_resume_analysis(user_id, uploaded.name, score, analysis)
        st.success("Analysis saved to your dashboard!")

    with st.expander("📋 Raw Resume Text"):
        st.text(parsed.get("text", "")[:5000])

else:
    st.info("Upload a resume to get your ATS score and personalized suggestions.")

    st.markdown("### What we check:")
    checks = [
        "**Skills Coverage** (25 pts) — Relevant technical and soft skills",
        "**Keywords** (15 pts) — Industry-specific keyword density",
        "**Sections** (20 pts) — Experience, Education, Skills sections",
        "**Contact Info** (10 pts) — Email and phone presence",
        "**Formatting** (15 pts) — ATS-friendly plain text structure",
        "**Length** (15 pts) — Optimal 300-800 word count",
    ]
    for check in checks:
        st.markdown(f"- {check}")
