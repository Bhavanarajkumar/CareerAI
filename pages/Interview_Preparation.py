"""Interview Preparation Agent page."""

import streamlit as st

from agents.interview_agent import (
    evaluate_answer,
    generate_interview_questions,
    generate_mock_interview_summary,
)
from utils.auth import init_session_state, require_auth
from utils.database import save_interview_history
from utils.ui import apply_custom_css, page_header

st.set_page_config(page_title="Interview Prep | CareerAI", page_icon="🎯", layout="wide")
init_session_state()
apply_custom_css()

page_header(
    "Interview Preparation",
    "Practice technical, HR, and behavioral questions with AI feedback",
    "🎯",
)

if not require_auth():
    st.warning("Please log in to use Interview Preparation.")
    st.page_link("app.py", label="Go to Login")
    st.stop()

user_id = st.session_state.user_id

with st.sidebar:
    role = st.text_input("Target Role", placeholder="e.g. Data Scientist")
    skills_input = st.text_input("Your Skills (optional)", placeholder="Python, SQL, ML")
    num_tech = st.slider("Technical Questions", 3, 8, 5)
    num_hr = st.slider("HR Questions", 2, 6, 3)
    num_beh = st.slider("Behavioral Questions", 2, 6, 4)
    generate_btn = st.button("🎲 Generate Questions", type="primary", use_container_width=True)

if "interview_questions" not in st.session_state:
    st.session_state.interview_questions = None
if "interview_answers" not in st.session_state:
    st.session_state.interview_answers = {}

if generate_btn and role.strip():
    skills = [s.strip() for s in skills_input.split(",") if s.strip()]
    with st.spinner("Generating interview questions..."):
        questions = generate_interview_questions(
            role.strip(), num_tech, num_hr, num_beh, skills
        )
        st.session_state.interview_questions = questions
        st.session_state.interview_answers = {}
        st.session_state.interview_role = role.strip()

questions = st.session_state.interview_questions

if not questions:
    st.info("Enter a target role in the sidebar and click **Generate Questions**.")
    st.markdown(
        """
        ### Question Types
        - **Technical** — Role-specific knowledge and problem-solving
        - **HR** — Screening and motivation questions
        - **Behavioral** — STAR-format situational questions
        """
    )
else:
    role = st.session_state.get("interview_role", "General")
    st.success(f"Mock interview for **{role}** — answer questions and get AI feedback.")

    tabs = st.tabs(["💻 Technical", "👔 HR", "🧠 Behavioral", "📊 Summary"])

    type_map = [
        ("technical", "Technical", tabs[0]),
        ("hr", "HR", tabs[1]),
        ("behavioral", "Behavioral", tabs[2]),
    ]

    for qtype, label, tab in type_map:
        with tab:
            for i, question in enumerate(questions.get(qtype, [])):
                key = f"{qtype}_{i}"
                st.markdown(f"**Q{i + 1}.** {question}")
                answer = st.text_area(
                    "Your Answer",
                    key=f"answer_{key}",
                    height=100,
                    placeholder="Type your answer here...",
                )
                if answer:
                    st.session_state.interview_answers[key] = answer

                if st.button(f"Get Feedback", key=f"feedback_{key}"):
                    with st.spinner("Evaluating..."):
                        feedback = evaluate_answer(question, answer, label, role)
                        st.markdown(feedback)
                st.markdown("---")

    with tabs[3]:
        st.subheader("Mock Interview Summary")
        if st.button("Generate Overall Summary", type="primary"):
            with st.spinner("Analyzing your performance..."):
                summary = generate_mock_interview_summary(
                    role, questions, st.session_state.interview_answers
                )
                st.markdown(summary)
                save_interview_history(user_id, role, questions, summary)
                st.success("Saved to your interview history!")

        answered = len(st.session_state.interview_answers)
        total = sum(len(questions.get(t, [])) for t in ("technical", "hr", "behavioral"))
        st.metric("Questions Answered", f"{answered} / {total}")
