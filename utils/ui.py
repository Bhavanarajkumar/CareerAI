"""Shared Streamlit UI components and styling."""

import streamlit as st


def apply_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .main-header {
            background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #A855F7 100%);
            padding: 2rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            color: white;
        }

        .main-header h1 {
            margin: 0;
            font-size: 2.2rem;
            font-weight: 700;
        }

        .main-header p {
            margin: 0.5rem 0 0 0;
            opacity: 0.9;
            font-size: 1.1rem;
        }

        .metric-card {
            background: linear-gradient(145deg, #1E293B, #334155);
            padding: 1.25rem;
            border-radius: 12px;
            border: 1px solid #475569;
            text-align: center;
        }

        .metric-card h3 {
            color: #94A3B8;
            font-size: 0.85rem;
            margin: 0;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .metric-card p {
            color: #F1F5F9;
            font-size: 2rem;
            font-weight: 700;
            margin: 0.25rem 0 0 0;
        }

        .job-card {
            background: #1E293B;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 1.25rem;
            margin-bottom: 1rem;
            transition: border-color 0.2s;
        }

        .job-card:hover {
            border-color: #6366F1;
        }

        .match-badge {
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-weight: 600;
            font-size: 0.85rem;
        }

        .match-high { background: #065F46; color: #6EE7B7; }
        .match-medium { background: #92400E; color: #FCD34D; }
        .match-low { background: #991B1B; color: #FCA5A5; }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #6366F1, #8B5CF6);
            border: none;
            border-radius: 8px;
            font-weight: 600;
        }

        div[data-testid="stSidebar"] {
            background: #0F172A;
        }

        .feature-icon {
            font-size: 2rem;
            margin-bottom: 0.5rem;
        }

        .info-box {
            background: #1E293B;
            border-left: 4px solid #6366F1;
            padding: 1rem 1.25rem;
            border-radius: 0 8px 8px 0;
            margin: 1rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str = "", icon: str = "") -> None:
    st.markdown(
        f"""
        <div class="main-header">
            <h1>{icon} {title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str | int | float, col) -> None:
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
                <h3>{label}</h3>
                <p>{value}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def match_badge(score: float) -> str:
    if score >= 70:
        css_class = "match-high"
    elif score >= 40:
        css_class = "match-medium"
    else:
        css_class = "match-low"
    return f'<span class="match-badge {css_class}">{score:.0f}% Match</span>'
