"""CareerAI Overview and AI Career Guidance page."""

import streamlit as st

from agents.job_agent import get_career_guidance
from utils.auth import init_session_state, require_auth
from utils.parser import parse_resume
from utils.ui import apply_custom_css, page_header

st.set_page_config(page_title="Overview | CareerAI", page_icon="📖", layout="wide")
init_session_state()
apply_custom_css()


def render_guidance(guidance: dict) -> None:
    st.markdown("### 🎯 Suitable Job Roles")
    for role in guidance.get("suitable_roles", []):
        st.markdown(f"- {role}")

    st.markdown("### 📜 Recommended Certifications")
    for cert in guidance.get("certifications", []):
        st.markdown(f"- {cert}")

    st.markdown("### 🗺️ Learning Roadmap")
    for i, step in enumerate(guidance.get("learning_roadmap", []), 1):
        st.markdown(f"{i}. {step}")

    st.markdown("### 💰 Salary Expectations")
    st.info(guidance.get("salary_expectations", "Not available"))


page_header(
    "Overview & Career Guidance",
    "Explore CareerAI features and get personalized career recommendations",
    "📖",
)

if not require_auth():
    st.warning("Please log in from the Dashboard to use Career Guidance.")
    st.page_link("app.py", label="Go to Login")
    st.stop()

st.markdown("## 🌟 About CareerAI")
st.markdown(
    """
    **CareerAI** is an AI-powered job search assistant designed for students and professionals.
    It combines job search APIs, resume analysis, company research, and interview preparation
    into one intelligent platform built with **Python**, **Streamlit**, **LangChain**, and **LLMs**.
    """
)

features = [
    ("🔍", "Job Search", "Search jobs by role, location, and skills using public APIs."),
    ("🎯", "AI Job Matching", "Upload your resume and get ranked job matches with compatibility scores."),
    ("📄", "ATS Analyzer", "Score your resume out of 100 and get actionable improvement tips."),
    ("🏢", "Company Research", "Get industry insights, culture overview, and recent news."),
    ("💼", "Career Guidance", "Receive role recommendations, certifications, and learning roadmaps."),
    ("🎤", "Interview Prep", "Practice technical, HR, and behavioral questions with AI feedback."),
]
cols = st.columns(3)
for i, (icon, title, desc) in enumerate(features):
    with cols[i % 3]:
        st.markdown(f"### {icon} {title}")
        st.caption(desc)

st.markdown("---")
st.markdown("## 💼 AI Career Guidance")

tab_upload, tab_manual = st.tabs(["📤 From Resume", "✏️ Enter Skills"])

with tab_upload:
    uploaded = st.file_uploader("Upload resume (PDF)", type=["pdf", "txt"])
    if uploaded:
        with st.spinner("Analyzing resume..."):
            parsed = parse_resume(uploaded)
            skills = parsed["skills"]
            exp = parsed.get("experience_years")
            st.success(f"Extracted **{len(skills)}** skills from your resume.")
            st.write(", ".join(skills[:30]) or "No skills detected.")
            if st.button("Get Career Guidance", type="primary", key="guide_resume"):
                with st.spinner("Generating recommendations..."):
                    guidance = get_career_guidance(skills, exp)
                    render_guidance(guidance)

with tab_manual:
    skills_input = st.text_area(
        "Enter your skills (comma-separated)",
        placeholder="Python, Machine Learning, SQL, React, AWS...",
    )
    exp_years = st.slider("Years of Experience", 0, 20, 2)
    if st.button("Get Career Guidance", type="primary", key="guide_manual"):
        skills = [s.strip() for s in skills_input.split(",") if s.strip()]
        if not skills:
            st.error("Please enter at least one skill.")
        else:
            with st.spinner("Generating recommendations..."):
                guidance = get_career_guidance(skills, float(exp_years))
                render_guidance(guidance)
