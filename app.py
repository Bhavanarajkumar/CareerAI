"""CareerAI – Main application entry point with authentication and dashboard."""

import streamlit as st

from utils.auth import (
    init_session_state,
    login_session,
    login_user,
    logout_session,
    register_user,
    require_auth,
)
from utils.database import (
    get_dashboard_stats,
    get_recent_searches,
    get_resume_analyses,
    get_saved_jobs,
    init_db,
)
from utils.llm import llm_available
from utils.ui import apply_custom_css, metric_card, page_header

st.set_page_config(
    page_title="CareerAI – Job Search Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
init_session_state()
apply_custom_css()


def render_auth_page() -> None:
    page_header(
        "CareerAI",
        "Intelligent Job Search Assistant powered by AI",
        "🚀",
    )

    tab_login, tab_register = st.tabs(["🔐 Login", "📝 Register"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
            if submitted:
                success, message, user = login_user(username, password)
                if success and user:
                    login_session(user)
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    with tab_register:
        with st.form("register_form"):
            new_username = st.text_input("Choose Username")
            new_email = st.text_input("Email Address")
            new_password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            reg_submitted = st.form_submit_button(
                "Create Account", type="primary", use_container_width=True
            )
            if reg_submitted:
                if new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success, message = register_user(new_username, new_email, new_password)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

    st.markdown("---")
    st.markdown(
        """
        <div class="info-box">
        <strong>Demo Features:</strong> Job Search · Resume ATS Analyzer · Company Research ·
        Interview Prep · AI Career Guidance
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard() -> None:
    user_id = st.session_state.user_id
    username = st.session_state.username
    stats = get_dashboard_stats(user_id)

    page_header(
        f"Welcome, {username}!",
        "Your AI-powered career command center",
        "👋",
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    metric_card("Saved Jobs", stats["saved_jobs"], c1)
    metric_card("Resume Scans", stats["resume_analyses"], c2)
    metric_card("Avg ATS Score", f"{stats['avg_ats_score']}/100", c3)
    metric_card("Job Searches", stats["searches"], c4)
    metric_card("Mock Interviews", stats["interviews"], c5)

    ai_status = "🟢 Connected" if llm_available() else "🟡 Offline (rule-based mode)"
    st.info(f"**AI Status:** {ai_status} — Add `GOOGLE_API_KEY` or `OPENAI_API_KEY` in `.env` for full AI features.")

    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("📋 Recent Searches")
        searches = get_recent_searches(user_id)
        if searches:
            for s in searches:
                st.markdown(
                    f"**{s['query']}** · {s.get('location') or 'Any'} · "
                    f"{s['results_count']} results · {s['searched_at'][:10]}"
                )
        else:
            st.caption("No searches yet. Try the Job Search module!")

    with col_right:
        st.subheader("⭐ Saved Jobs")
        saved = get_saved_jobs(user_id)[:5]
        if saved:
            for job in saved:
                score = job.get("match_score", 0)
                st.markdown(f"**{job['title']}** at {job['company']} — {score:.0f}% match")
        else:
            st.caption("No saved jobs yet.")

    st.subheader("📊 Recent ATS Scores")
    analyses = get_resume_analyses(user_id, limit=5)
    if analyses:
        import pandas as pd

        df = pd.DataFrame(
            [{"File": a["filename"], "ATS Score": a["ats_score"], "Date": a["created_at"][:10]} for a in analyses]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.caption("Upload a resume in Resume Analyzer to get your ATS score.")

    st.markdown("---")
    st.subheader("🧭 Quick Navigation")
    nav1, nav2, nav3, nav4 = st.columns(4)
    with nav1:
        st.page_link("pages/Job_Search.py", label="🔍 Job Search", use_container_width=True)
    with nav2:
        st.page_link("pages/Resume_Analyzer.py", label="📄 Resume Analyzer", use_container_width=True)
    with nav3:
        st.page_link("pages/Company_Research.py", label="🏢 Company Research", use_container_width=True)
    with nav4:
        st.page_link("pages/Interview_Preparation.py", label="🎯 Interview Prep", use_container_width=True)


def render_sidebar() -> None:
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/briefcase.png", width=64)
        st.title("CareerAI")
        st.caption("Intelligent Job Search Assistant")

        if require_auth():
            st.success(f"Logged in as **{st.session_state.username}**")
            if st.button("🚪 Logout", use_container_width=True):
                logout_session()
                st.rerun()
        else:
            st.warning("Please log in to access all features.")

        st.markdown("---")
        st.markdown("**Modules**")
        st.page_link("app.py", label="🏠 Dashboard")
        st.page_link("pages/Home.py", label="📖 Overview & Career Guide")
        st.page_link("pages/Job_Search.py", label="🔍 Job Search")
        st.page_link("pages/Resume_Analyzer.py", label="📄 Resume Analyzer")
        st.page_link("pages/Company_Research.py", label="🏢 Company Research")
        st.page_link("pages/Interview_Preparation.py", label="🎯 Interview Prep")


def main() -> None:
    render_sidebar()
    if require_auth():
        render_dashboard()
    else:
        render_auth_page()


if __name__ == "__main__":
    main()
