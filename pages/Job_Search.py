"""Job Search module with AI matching."""

import json

import streamlit as st

from agents.job_agent import ai_job_insights, rank_jobs_by_resume, search_jobs
from utils.auth import init_session_state, require_auth
from utils.database import log_search, save_job_for_user
from utils.parser import parse_resume
from utils.ui import apply_custom_css, match_badge, page_header

st.set_page_config(page_title="Job Search | CareerAI", page_icon="🔍", layout="wide")
init_session_state()
apply_custom_css()

page_header(
    "Job Search",
    "Find jobs by role, location, skills — with AI-powered resume matching",
    "🔍",
)

if not require_auth():
    st.warning("Please log in to search and save jobs.")
    st.page_link("app.py", label="Go to Login")
    st.stop()

user_id = st.session_state.user_id

with st.sidebar:
    st.subheader("Search Filters")
    role = st.text_input("Job Role", placeholder="e.g. Data Scientist")
    location = st.text_input("Location", placeholder="e.g. Remote, Bangalore")
    skills = st.text_input("Skills", placeholder="e.g. Python, ML")
    experience = st.selectbox(
        "Experience",
        ["Any", "Fresher", "1-2 years", "3-5 years", "5+ years"],
    )
    search_btn = st.button("🔍 Search Jobs", type="primary", use_container_width=True)

    st.markdown("---")
    st.subheader("Resume Matching")
    resume_file = st.file_uploader("Upload Resume (PDF)", type=["pdf", "txt"])
    resume_skills = []
    if resume_file:
        parsed = parse_resume(resume_file)
        resume_skills = parsed["skills"]
        st.success(f"{len(resume_skills)} skills extracted")
        with st.expander("View Skills"):
            st.write(", ".join(resume_skills))

if "jobs_results" not in st.session_state:
    st.session_state.jobs_results = []

if search_btn:
    with st.spinner("Searching jobs from APIs..."):
        jobs = search_jobs(role, location, skills, experience)
        if resume_skills:
            jobs = rank_jobs_by_resume(resume_skills, jobs)
        else:
            for j in jobs:
                j["match_score"] = 0
        st.session_state.jobs_results = jobs
        log_search(user_id, role or skills or "general", location, len(jobs))

jobs = st.session_state.jobs_results

if not jobs:
    st.info("Use the sidebar filters and click **Search Jobs** to get started.")
    st.markdown("**Tip:** Upload your resume to see match percentages and ranked results.")
else:
    st.success(f"Found **{len(jobs)}** jobs" + (" (ranked by match score)" if resume_skills else ""))

    for job in jobs:
        score = job.get("match_score", 0)
        with st.container():
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"### {job['title']}")
                st.markdown(f"**{job['company']}** · 📍 {job.get('location', 'N/A')}")
            with col2:
                if resume_skills:
                    st.markdown(match_badge(score), unsafe_allow_html=True)

            meta1, meta2, meta3 = st.columns(3)
            meta1.markdown(f"💰 **Salary:** {job.get('salary', 'N/A')}")
            meta2.markdown(f"📡 **Source:** {job.get('source', 'N/A')}")
            meta3.markdown(f"[🔗 Apply Now]({job.get('apply_link', '#')})")

            with st.expander("View Description & Skills"):
                st.markdown(job.get("description", "No description available.")[:2000])
                job_skills = job.get("skills", [])
                if isinstance(job_skills, str):
                    try:
                        job_skills = json.loads(job_skills)
                    except json.JSONDecodeError:
                        job_skills = []
                if job_skills:
                    st.markdown("**Required Skills:** " + ", ".join(job_skills[:15]))

                if resume_skills and st.button("🤖 AI Insights", key=f"insights_{job.get('db_id', job.get('external_id'))}"):
                    with st.spinner("Analyzing fit..."):
                        insights = ai_job_insights(job, resume_skills)
                        if insights:
                            st.markdown(insights)
                        else:
                            st.caption("Enable AI API key for detailed insights.")

            db_id = job.get("db_id")
            if db_id and st.button("⭐ Save Job", key=f"save_{db_id}"):
                if save_job_for_user(user_id, db_id, score):
                    st.toast("Job saved!")
                else:
                    st.toast("Already saved.")

            st.markdown("---")
