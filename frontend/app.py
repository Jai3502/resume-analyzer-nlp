import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT_DIR)

import streamlit as st
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)
# ---------------- LOGIN SYSTEM ----------------

USER_CREDENTIALS = {
    "admin": {
        "password": "admin123",
        "role": "Admin"
    },
    "recruiter": {
        "password": "recruiter123",
        "role": "Recruiter"
    },
    "candidate": {
        "password": "candidate123",
        "role": "Candidate"
    }
}


def login_page():
    st.title("Resume Analyzer Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username in USER_CREDENTIALS and password == USER_CREDENTIALS[username]["password"]:
            st.session_state["logged_in"] = True
            st.session_state["username"] = username
            st.session_state["role"] = USER_CREDENTIALS[username]["role"]
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid username or password")


def logout_button():
    st.sidebar.write(f"Logged in as: {st.session_state['role']}")

    if st.sidebar.button("Logout"):
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""
        st.rerun()
        # ---------------- SESSION CHECK ----------------

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if "username" not in st.session_state:
    st.session_state["username"] = ""

if "role" not in st.session_state:
    st.session_state["role"] = ""

if not st.session_state["logged_in"]:
    login_page()
    st.stop()

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from backend.pdf_parser import extract_text
from backend.preprocess import clean_text
from backend.skill_extractor import extract_skills
#from backend.classifier import predict_category
from backend.job_matcher import match_resume_job
from backend.ats_score import ats_score
from backend.report_generator import generate_pdf_report
from backend.resume_chatbot import resume_chatbot_response
from backend.database import save_resume_analysis, get_all_analysis

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------



# -------------------------------------------------
# CUSTOM CSS
# -------------------------------------------------

st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.block-container {
    padding-top: 1rem;
}

.metric-card {
    background: #1E1E1E;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #333;
}

.skill-card {
    background-color:#262730;
    padding:10px;
    border-radius:8px;
    margin:5px;
}

.big-font {
    font-size:40px !important;
    font-weight:bold;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# HEADER
# -------------------------------------------------

st.markdown(
    """
    <h1 style='text-align:center'>
    Intelligent Resume Analyzer
    </h1>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <h5 style='text-align:center;color:gray'>
    NLP • ATS • Resume Classification • Job Matching
    </h5>
    """,
    unsafe_allow_html=True
)

st.divider()

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

st.sidebar.image(
    "https://cdn-icons-png.flaticon.com/512/3135/3135715.png",
    width=120
)

st.sidebar.title("Navigation")
logout_button()

role = st.session_state["role"]

if role == "Admin":
    menu_options = [
        "Admin Dashboard",
        "Upload Resume",
        "NLP Analysis",
        "Skills",
        "ATS Score",
        "Job Matching"
    ]

elif role == "Recruiter":
    menu_options = [
        "Recruiter Dashboard",
        "Upload Resume",
        "Candidate Ranking",
        "Resume Comparison",
        "ATS Score",
        "Job Matching",
        "Database History",
        "Analytics Dashboard",
    ]

elif role == "Candidate":
    menu_options = [
        "Candidate Dashboard",
        "Upload Resume",
        "Skills",
        "ATS Score",
        "Resume Chatbot",
    ]

else:
    menu_options = ["Upload Resume"]

section = st.sidebar.radio(
    "Go To",
    menu_options
)
if section == "Admin Dashboard":
    st.header("Admin Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Roles", "3")

    with col2:
        st.metric("Users", "Admin / Recruiter / Candidate")

    with col3:
        st.metric("App Status", "Active")

    st.info("Admin can manage users, resumes, reports and system analytics.")
    st.stop()


elif section == "Recruiter Dashboard":
    st.header("Recruiter Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Resume Upload", "Available")

    with col2:
        st.metric("Job Matching", "Available")

    with col3:
        st.metric("ATS Score", "Available")

    st.info("Recruiter can upload resumes, rank candidates and compare resumes.")
    st.stop()


elif section == "Candidate Dashboard":
    st.header("Candidate Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Resume Analysis", "Available")

    with col2:
        st.metric("Skill Extraction", "Available")

    with col3:
        st.metric("ATS Score", "Available")

    st.info("Candidate can upload resume, check ATS score and improve resume.")
    st.stop()

# -------------------------------------------------
# UPLOAD
# -------------------------------------------------

uploaded_files = st.file_uploader(
    "Upload Resume PDFs",
    type=["pdf"],
    accept_multiple_files=True
)

resume_text = ""
tokens = []
skills = []
ranking_df = pd.DataFrame()
comparison_data = {}

if uploaded_files:

    uploaded_file = uploaded_files[0]

    resume_text = extract_text(uploaded_file)
    tokens = clean_text(resume_text)
    skills = extract_skills(resume_text)

    ranking_data = []
    comparison_data = {}

    for file in uploaded_files:

        text = extract_text(file)
        file_skills = extract_skills(text)

        job_skills = [
            "Python",
            "SQL",
            "Machine Learning",
            "Power BI",
            "TensorFlow"
        ]

        score = ats_score(file_skills, job_skills)

        ranking_data.append({
            "Candidate": file.name,
            "Skills Found": len(file_skills),
            "Skills": ", ".join(file_skills),
            "ATS Score": score
        })

        comparison_data[file.name] = {
            "skills": file_skills,
            "score": score
        }

    ranking_df = pd.DataFrame(ranking_data)

    ranking_df = ranking_df.sort_values(
        by="ATS Score",
        ascending=False
    ).reset_index(drop=True)

    ranking_df.index = ranking_df.index + 1
    

    # ---------------------------------------------
    # PAGE 1
    # ---------------------------------------------

if section == "Resume Comparison":

    st.header("Resume Comparison")

    if not comparison_data:
        st.warning("Upload at least 2 resumes first")
        st.stop()

    candidates = list(comparison_data.keys())

    if len(candidates) < 2:
        st.warning("Please upload minimum 2 resumes for comparison")
        st.stop()

    col1, col2 = st.columns(2)

    with col1:
        candidate1 = st.selectbox("Select Candidate 1", candidates)

    with col2:
        candidate2 = st.selectbox("Select Candidate 2", candidates)

    if candidate1 == candidate2:
        st.warning("Please select two different candidates")
        st.stop()

    if st.button("Compare Resumes"):

        c1 = comparison_data[candidate1]
        c2 = comparison_data[candidate2]

        col1, col2 = st.columns(2)

        with col1:
            st.subheader(candidate1)
            st.metric("ATS Score", c1["score"])
            st.write("Skills:", c1["skills"])

        with col2:
            st.subheader(candidate2)
            st.metric("ATS Score", c2["score"])
            st.write("Skills:", c2["skills"])

        common_skills = set(c1["skills"]).intersection(set(c2["skills"]))
        c1_unique = set(c1["skills"]) - set(c2["skills"])
        c2_unique = set(c2["skills"]) - set(c1["skills"])

        st.success(f"Common Skills: {', '.join(common_skills)}")
        st.info(f"{candidate1} Unique Skills: {', '.join(c1_unique)}")
        st.info(f"{candidate2} Unique Skills: {', '.join(c2_unique)}")


elif section == "Upload Resume":

    if resume_text == "":
        st.warning("Upload resume first")
        st.stop()

    st.success("Resume Uploaded Successfully")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Words", len(resume_text.split()))

    with col2:
        st.metric("Skills Found", len(skills))

    with col3:
        st.metric("Tokens", len(tokens))

    st.subheader("Resume Preview")

    st.text_area(
        "",
        resume_text[:5000],
        height=400
    )

    # ---------------------------------------------
    # PAGE 2 NLP ANALYSIS
    # ---------------------------------------------

elif section == "NLP Analysis":

    st.header("NLP Processing")

    if resume_text == "":
        st.warning("Please upload resume first")
        st.stop()

    tab1, tab2, tab3 = st.tabs(
        ["Original Text", "Cleaned Tokens", "Statistics"]
    )

    with tab1:
        st.text_area("Resume Text", resume_text, height=400)

    with tab2:
        st.write(tokens)

    with tab3:
        df = pd.DataFrame({
            "Metric": ["Words", "Characters", "Tokens"],
            "Count": [len(resume_text.split()), len(resume_text), len(tokens)]
        })

        fig = px.bar(df, x="Metric", y="Count")
        st.plotly_chart(fig, use_container_width=True)


elif section == "Skills":

    st.header("🎯 Skills Extracted")

    if not skills:
        st.warning("Please upload resume first")
        st.stop()

    cols = st.columns(4)

    for i, skill in enumerate(skills):
        cols[i % 4].success(skill)

    skill_df = pd.DataFrame({
        "Skill": skills,
        "Count": [1] * len(skills)
    })

    fig = px.pie(
        skill_df,
        names="Skill",
        values="Count",
        title="Skill Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)


elif section == "Candidate Ranking":

    st.header("Candidate Ranking Dashboard")

    if ranking_df.empty:
        st.warning("Please upload resumes first")
        st.stop()

    st.dataframe(ranking_df, use_container_width=True)

    fig = px.bar(
        ranking_df,
        x="Candidate",
        y="ATS Score",
        title="Candidate Ranking"
    )

    st.plotly_chart(fig, use_container_width=True)


elif section == "ATS Score":

    st.header("ATS Score")

    if not skills:
        st.warning("Please upload resume first")
        st.stop()

    job_skills = [
        "Python",
        "SQL",
        "Machine Learning",
        "Power BI",
        "TensorFlow"
    ]

    score = ats_score(skills, job_skills)

    st.metric("ATS Score", f"{score}%")

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            gauge={
                "axis": {
                    "range": [0, 100]
                }
            }
        )
    )

    st.plotly_chart(fig, use_container_width=True)
if st.button("Save Analysis To Database"):

    save_resume_analysis(
        uploaded_file.name,
        skills,
        score,
        "Resume analysis completed"
    )

    st.success(
        "Saved successfully in PostgreSQL"
    )
    missing_skills = list(set(job_skills) - set(skills))

    if score >= 75:
        recommendation = "Strong resume match. Candidate is suitable for this role."
    elif score >= 50:
        recommendation = "Average match. Candidate should improve missing skills."
    else:
        recommendation = "Low match. Resume needs major improvement."

    pdf_file = generate_pdf_report(
        uploaded_file.name,
        score,
        skills,
        missing_skills,
        score,
        recommendation
    )

    st.download_button(
        label="Download PDF Report",
        data=pdf_file,
        file_name="resume_analysis_report.pdf",
        mime="application/pdf"
    )


elif section == "Job Matching":

    st.header("Job Matching Engine")

    if resume_text == "":
        st.warning("Please upload resume first")
        st.stop()

    jd = st.text_area("Paste Job Description")

    if st.button("Analyze Match"):

        score = match_resume_job(resume_text, jd)

        st.metric("Match Score", f"{score}%")

        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=score,
                gauge={
                    "axis": {
                        "range": [0, 100]
                    }
                }
            )
        )

        st.plotly_chart(fig, use_container_width=True)

        resume_skills = set(skills)

        jd_skills = {
            "Python",
            "SQL",
            "Machine Learning",
            "TensorFlow",
            "Docker",
            "AWS"
        }

        missing = list(jd_skills - resume_skills)

        st.subheader("Skill Gap Analysis")

        if missing:
            for skill in missing:
                st.warning(skill)
        else:
            st.success("No Skill Gap Found")

elif section == "Resume Chatbot":

    st.header("🤖 Resume Chatbot")

    if not skills:
        st.warning("Please upload resume first")
        st.stop()

    job_skills = [
        "Python",
        "SQL",
        "Machine Learning",
        "Power BI",
        "TensorFlow"
    ]

    score = ats_score(skills, job_skills)

    missing_skills = list(set(job_skills) - set(skills))

    st.subheader("Suggested Questions")

    suggested_questions = [
        "What is my ATS score?",
        "Which skills are found in my resume?",
        "Which skills are missing?",
        "How can I improve my resume?",
        "What projects are mentioned in my resume?",
        "What is my education?",
        "What experience do I have?",
        "What certifications are mentioned?",
        "What tools and technologies do I know?",
        "Is this resume good for Data Analyst role?",
        "What are my strengths?",
        "What are my weak areas?",
        "Which keywords should I add?",
        "Summarize my resume",
        "What job roles are suitable for this resume?"
    ]

    selected_question = st.selectbox(
        "Choose a question",
        suggested_questions
    )

    custom_question = st.text_input(
        "Or type your own question"
    )

    question = custom_question if custom_question else selected_question

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    if st.button("Ask"):

        answer = resume_chatbot_response(
            question,
            resume_text,
            score,
            skills,
            missing_skills
        )

        st.session_state["chat_history"].append(
            {
                "question": question,
                "answer": answer
            }
        )

    st.subheader("Chat History")

    for chat in st.session_state["chat_history"]:
        st.write(f"**You:** {chat['question']}")
        st.success(f"**Bot:** {chat['answer']}")

    if st.button("Clear Chat"):
        st.session_state["chat_history"] = []
        st.rerun()

# ---------------------------------------------
# DATABASE HISTORY PAGE
# ---------------------------------------------

elif section == "Database History":

    st.header("📂 Database History")

    records = get_all_analysis()

    if not records:
        st.warning(
            "No records found in database"
        )
        st.stop()

    data = []

    for record in records:

        data.append(
            {
                "ID": record.id,

                "Candidate Name":
                    record.candidate_name,

                "Skills":
                    record.skills_found,

                "ATS Score":
                    record.ats_score,

                "Recommendation":
                    record.recommendation
            }
        )

    history_df = pd.DataFrame(data)

    st.dataframe(
        history_df,
        use_container_width=True
    )
# ---------------------------------------------
# ANALYTICS DASHBOARD
# ---------------------------------------------

elif section == "Analytics Dashboard":

    st.header("📊 Analytics Dashboard")

    records = get_all_analysis()

    if not records:
        st.warning(
            "No data available"
        )
        st.stop()


    data = []

    for r in records:

        data.append(
            {
                "Candidate":
                    r.candidate_name,

                "ATS Score":
                    r.ats_score,

                "Skills":
                    r.skills_found
            }
        )


    df = pd.DataFrame(data)


    col1, col2, col3 = st.columns(3)


    with col1:
        st.metric(
            "Total Resumes",
            len(df)
        )


    with col2:
        st.metric(
            "Average ATS",
            round(df["ATS Score"].mean(),2)
        )


    with col3:
        st.metric(
            "Highest ATS",
            df["ATS Score"].max()
        )


    st.subheader("ATS Score Analysis")


    fig = px.bar(
        df,
        x="Candidate",
        y="ATS Score",
        title="Candidate Performance"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )    