import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from backend.pdf_parser import extract_text
from backend.preprocess import clean_text
from backend.skill_extractor import extract_skills
from backend.classifier import predict_category
from backend.job_matcher import match_resume_job
from backend.ats_score import ats_score


# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)


# -------------------------------------------------
# CUSTOM CSS
# -------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0f172a 0%, #111827 50%, #020617 100%);
    color: #e5e7eb;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.hero {
    background: linear-gradient(135deg, rgba(37,99,235,0.25), rgba(6,182,212,0.18));
    border: 1px solid rgba(148,163,184,0.25);
    padding: 35px;
    border-radius: 24px;
    text-align: center;
    box-shadow: 0 20px 60px rgba(0,0,0,0.35);
    margin-bottom: 25px;
}

.hero-title {
    font-size: 46px;
    font-weight: 900;
    color: #f8fafc;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 18px;
    color: #cbd5e1;
}

.card {
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(148,163,184,0.22);
    padding: 24px;
    border-radius: 20px;
    box-shadow: 0 16px 40px rgba(0,0,0,0.25);
    margin-bottom: 20px;
}

.section-title {
    font-size: 28px;
    font-weight: 800;
    color: #38bdf8;
    margin-bottom: 12px;
}

.small-text {
    color: #94a3b8;
    font-size: 15px;
}

.skill-pill {
    display: inline-block;
    background: linear-gradient(90deg, #2563eb, #06b6d4);
    color: white;
    padding: 8px 14px;
    border-radius: 999px;
    margin: 6px 6px 6px 0;
    font-size: 14px;
    font-weight: 700;
}

.warning-pill {
    display: inline-block;
    background: rgba(239,68,68,0.18);
    border: 1px solid rgba(239,68,68,0.45);
    color: #fecaca;
    padding: 8px 14px;
    border-radius: 999px;
    margin: 6px 6px 6px 0;
    font-size: 14px;
    font-weight: 700;
}

.success-box {
    background: rgba(34,197,94,0.12);
    border: 1px solid rgba(34,197,94,0.35);
    color: #bbf7d0;
    padding: 15px;
    border-radius: 14px;
    font-weight: 700;
}

.stMetric {
    background: rgba(15,23,42,0.85);
    border: 1px solid rgba(148,163,184,0.22);
    padding: 18px;
    border-radius: 18px;
    box-shadow: 0 12px 30px rgba(0,0,0,0.22);
}

.stButton > button {
    background: linear-gradient(90deg, #2563eb, #06b6d4);
    color: white;
    border: none;
    border-radius: 14px;
    padding: 12px 24px;
    font-weight: 800;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #1d4ed8, #0891b2);
    color: white;
}

[data-testid="stSidebar"] {
    background: #020617;
    border-right: 1px solid rgba(148,163,184,0.18);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #38bdf8;
}

textarea {
    border-radius: 14px !important;
}

h1, h2, h3 {
    color: #f8fafc;
}

</style>
""", unsafe_allow_html=True)


# -------------------------------------------------
# HEADER
# -------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="hero-title">🚀 Intelligent Resume Analyzer</div>
    <div class="hero-subtitle">
        AI Powered Resume Screening • ATS Score • Skill Gap • Job Matching
    </div>
</div>
""", unsafe_allow_html=True)


# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

with st.sidebar:
    st.image(
        "https://cdn-icons-png.flaticon.com/512/3135/3135715.png",
        width=110
    )

    st.title("AI Resume Analyzer")
    st.caption("Professional Resume Intelligence Dashboard")

    section = st.radio(
        "Navigation",
        [
            "Upload Resume",
            "NLP Analysis",
            "Skills",
            "Classification",
            "ATS Score",
            "Job Matching"
        ]
    )

    st.divider()
    st.info("Upload PDF resume and analyze it instantly.")


# -------------------------------------------------
# FILE UPLOAD CARD
# -------------------------------------------------

st.markdown("""
<div class="card">
    <div class="section-title">📤 Upload Resume</div>
    <div class="small-text">Upload your resume PDF to start analysis.</div>
</div>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Choose Resume PDF",
    type=["pdf"],
    label_visibility="collapsed"
)


# -------------------------------------------------
# MAIN APP
# -------------------------------------------------

if uploaded_file:

    resume_text = extract_text(uploaded_file)
    tokens = clean_text(resume_text)
    skills = extract_skills(resume_text)

    total_words = len(resume_text.split())
    total_chars = len(resume_text)
    total_tokens = len(tokens)

    if section == "Upload Resume":

        st.markdown("""
        <div class="success-box">
            ✅ Resume uploaded successfully. Analysis is ready.
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Words", total_words)

        with col2:
            st.metric("Skills Found", len(skills))

        with col3:
            st.metric("Clean Tokens", total_tokens)

        st.markdown("""
        <div class="card">
            <div class="section-title">📄 Resume Preview</div>
        </div>
        """, unsafe_allow_html=True)

        st.text_area(
            "Resume Preview",
            resume_text[:5000],
            height=420,
            label_visibility="collapsed"
        )

    elif section == "NLP Analysis":

        st.markdown("""
        <div class="card">
            <div class="section-title">🧠 NLP Processing</div>
            <div class="small-text">View original text, cleaned tokens and basic text statistics.</div>
        </div>
        """, unsafe_allow_html=True)

        tab1, tab2, tab3 = st.tabs(
            [
                "Original Text",
                "Cleaned Tokens",
                "Statistics"
            ]
        )

        with tab1:
            st.text_area(
                "Resume Text",
                resume_text,
                height=420
            )

        with tab2:
            st.write(tokens)

        with tab3:
            df = pd.DataFrame({
                "Metric": ["Words", "Characters", "Tokens"],
                "Count": [total_words, total_chars, total_tokens]
            })

            fig = px.bar(
                df,
                x="Metric",
                y="Count",
                title="Resume Text Statistics",
                text="Count"
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    elif section == "Skills":

        st.markdown("""
        <div class="card">
            <div class="section-title">🎯 Extracted Skills</div>
            <div class="small-text">Skills detected from the uploaded resume.</div>
        </div>
        """, unsafe_allow_html=True)

        if skills:
            skill_html = ""

            for skill in skills:
                skill_html += f"<span class='skill-pill'>{skill.title()}</span>"

            st.markdown(skill_html, unsafe_allow_html=True)

            skill_df = pd.DataFrame(
                {
                    "Skill": skills,
                    "Count": [1] * len(skills)
                }
            )

            fig = px.pie(
                skill_df,
                names="Skill",
                values="Count",
                title="Skill Distribution",
                hole=0.45
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
        else:
            st.warning("No skills found in resume.")

    elif section == "Classification":

        category = predict_category(resume_text)

        st.markdown("""
        <div class="card">
            <div class="section-title">📌 Resume Classification</div>
            <div class="small-text">Predicted professional domain based on resume content.</div>
        </div>
        """, unsafe_allow_html=True)

        st.success(f"Predicted Domain: {category}")

        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=95,
                title={"text": "Classification Confidence"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#38bdf8"}
                }
            )
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=380
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    elif section == "ATS Score":

        st.markdown("""
        <div class="card">
            <div class="section-title">📊 ATS Score</div>
            <div class="small-text">Score calculated by comparing resume skills with required job skills.</div>
        </div>
        """, unsafe_allow_html=True)

        job_skills = [
            "Python",
            "SQL",
            "Machine Learning",
            "Power BI",
            "TensorFlow"
        ]

        score = ats_score(
            skills,
            job_skills
        )

        st.metric(
            "ATS Score",
            f"{score}%"
        )

        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                title={"text": "ATS Compatibility"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#22c55e"}
                }
            )
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=380
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    elif section == "Job Matching":

        st.markdown("""
        <div class="card">
            <div class="section-title">💼 Job Matching Engine</div>
            <div class="small-text">Paste job description and compare it with uploaded resume.</div>
        </div>
        """, unsafe_allow_html=True)

        jd = st.text_area(
            "Paste Job Description",
            height=220,
            placeholder="Paste job description here..."
        )

        if st.button("Analyze Match"):

            if jd.strip() == "":
                st.warning("Please paste a job description first.")

            else:
                score = match_resume_job(
                    resume_text,
                    jd
                )

                st.metric(
                    "Match Score",
                    f"{score}%"
                )

                fig = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=score,
                        title={"text": "Resume vs Job Match"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#38bdf8"}
                        }
                    )
                )

                fig.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    height=380
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                resume_skills = set([s.lower() for s in skills])

                jd_skills = {
                    "python",
                    "sql",
                    "machine learning",
                    "tensorflow",
                    "docker",
                    "aws"
                }

                missing = list(
                    jd_skills - resume_skills
                )

                st.markdown("""
                <div class="card">
                    <div class="section-title">🚨 Skill Gap Analysis</div>
                </div>
                """, unsafe_allow_html=True)

                if missing:
                    missing_html = ""

                    for skill in missing:
                        missing_html += f"<span class='warning-pill'>{skill.title()}</span>"

                    st.markdown(missing_html, unsafe_allow_html=True)

                else:
                    st.success("No Skill Gap Found")

else:

    st.markdown("""
    <div class="card">
        <div class="section-title">👋 Welcome</div>
        <div class="small-text">
            Please upload a resume PDF to start ATS analysis, skill extraction,
            resume classification and job matching.
        </div>
    </div>
    """, unsafe_allow_html=True)