"""Company Research Agent page."""

import streamlit as st

from agents.company_agent import research_company
from utils.auth import init_session_state, require_auth
from utils.ui import apply_custom_css, page_header

st.set_page_config(page_title="Company Research | CareerAI", page_icon="🏢", layout="wide")
init_session_state()
apply_custom_css()

page_header(
    "Company Research",
    "AI-powered company insights — industry, culture, news, and interview tips",
    "🏢",
)

if not require_auth():
    st.warning("Please log in to use Company Research.")
    st.page_link("app.py", label="Go to Login")
    st.stop()

company_name = st.text_input(
    "Enter Company Name",
    placeholder="e.g. Google, TCS, Infosys, Microsoft",
)

popular = ["Google", "Microsoft", "Amazon", "TCS", "Infosys", "Wipro", "Accenture"]
st.caption("Popular: " + " · ".join(f"`{c}`" for c in popular))

if st.button("🔍 Research Company", type="primary") and company_name.strip():
    with st.spinner(f"Researching {company_name}..."):
        info = research_company(company_name.strip())

    if info.get("logo"):
        col_logo, col_info = st.columns([1, 4])
        with col_logo:
            st.image(info["logo"], width=80)

    st.markdown(f"## {info.get('company_name', company_name)}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Industry", info.get("industry", "N/A"))
    c2.metric("Company Size", info.get("company_size", "N/A"))
    c3.metric("Founded", info.get("founded", "N/A"))

    st.markdown(f"📍 **Headquarters:** {info.get('headquarters', 'N/A')}")
    website = info.get("website", "")
    if website:
        st.markdown(f"🌐 **Website:** [{website}]({website})")

    st.markdown("---")
    st.subheader("📋 Company Overview")
    st.markdown(info.get("description", "No description available."))

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("📰 Recent News Summary")
        st.markdown(info.get("recent_news_summary", "No news available."))
    with col_b:
        st.subheader("🌱 Culture Overview")
        st.markdown(info.get("culture_overview", "No culture info available."))

    tech_stack = info.get("tech_stack", [])
    if tech_stack:
        st.subheader("🛠️ Tech Stack")
        st.write(", ".join(tech_stack))

    tips = info.get("interview_tips", [])
    if tips:
        st.subheader("💡 Interview Tips")
        for tip in tips:
            st.markdown(f"- {tip}")

elif company_name:
    st.error("Please enter a company name.")

else:
    st.info("Enter a company name above to get AI-powered research insights.")
