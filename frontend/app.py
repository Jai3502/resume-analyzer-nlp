import os
import sys

# Add root project path for imports
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from backend.pdf_parser import extract_text
from backend.contact_extractor import extract_contact_info
from backend.skill_extractor import extract_skills, extract_skills_categorized
from backend.education_extractor import extract_education
from backend.experience_extractor import extract_experience_years, get_seniority_level
from backend.classifier import predict_category
from backend.ats_score import calculate_comprehensive_ats_score
from backend.job_matcher import match_resume_job_detailed
from backend.report_generator import generate_pdf_report
from backend.resume_chatbot import resume_chatbot_response
from backend.database import save_resume_analysis, get_all_analysis

# -------------------------------------------------
# PAGE CONFIG & DESIGN SYSTEM
# -------------------------------------------------
st.set_page_config(
    page_title="AI Resume Analyzer Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Glassmorphism CSS Styling
st.markdown("""
<style>
/* Main app dark theme */
.stApp {
    background-color: #0d1117;
    color: #c9d1d9;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background-color: #161b22 !important;
    border-right: 1px solid #30363d;
}

/* Glassmorphism Metric Cards */
div[data-testid="metric-container"] {
    background: rgba(22, 27, 34, 0.75);
    backdrop-filter: blur(10px);
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
div[data-testid="metric-container"]:hover {
    border-color: #58a6ff;
    transform: translateY(-2px);
}

/* Primary Button Styling */
.stButton>button {
    background: linear-gradient(135deg, #1f6feb 0%, #238636 100%);
    color: #ffffff;
    border: none;
    border-radius: 8px;
    height: 44px;
    font-weight: 600;
    font-size: 15px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 12px rgba(31, 111, 235, 0.3);
}
.stButton>button:hover {
    background: linear-gradient(135deg, #388bfd 0%, #2ea043 100%);
    box-shadow: 0 6px 16px rgba(56, 139, 253, 0.4);
}

/* Header Gradient */
.header-title {
    background: linear-gradient(90deg, #58a6ff, #39d353);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
    text-align: center;
    font-size: 2.4rem;
    margin-bottom: 0.2rem;
}
.header-subtitle {
    color: #8b949e;
    text-align: center;
    font-size: 1.05rem;
    margin-bottom: 1.5rem;
}

/* Skill Chip Styling */
.skill-chip {
    display: inline-block;
    background: #21262d;
    border: 1px solid #30363d;
    color: #58a6ff;
    padding: 6px 14px;
    border-radius: 20px;
    margin: 4px;
    font-size: 0.9rem;
    font-weight: 500;
}
.skill-chip-missing {
    display: inline-block;
    background: #2d1517;
    border: 1px solid #7d1a1d;
    color: #ff7b72;
    padding: 6px 14px;
    border-radius: 20px;
    margin: 4px;
    font-size: 0.9rem;
    font-weight: 500;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# AUTHENTICATION & ROLE MANAGEMENT
# -------------------------------------------------
USER_CREDENTIALS = {
    "admin": {"password": "admin123", "role": "Admin"},
    "recruiter": {"password": "recruiter123", "role": "Recruiter"},
    "candidate": {"password": "candidate123", "role": "Candidate"}
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "role" not in st.session_state:
    st.session_state.role = ""
if "parsed_resumes" not in st.session_state:
    st.session_state.parsed_resumes = {}

def login_page():
    st.markdown("<h1 class='header-title'>🔐 AI Resume Analyzer Login</h1>", unsafe_allow_html=True)
    st.markdown("<p class='header-subtitle'>Enter credentials to access candidate diagnostics & recruiter portal</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.info("💡 **Demo Credentials**:\n- **Admin**: `admin` / `admin123`\n- **Recruiter**: `recruiter` / `recruiter123`\n- **Candidate**: `candidate` / `candidate123`")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        if st.button("Login to Workspace", use_container_width=True):
            if username in USER_CREDENTIALS and password == USER_CREDENTIALS[username]["password"]:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.role = USER_CREDENTIALS[username]["role"]
                st.success("Login Successful!")
                st.rerun()
            else:
                st.error("Invalid Username or Password")

if not st.session_state.logged_in:
    login_page()
    st.stop()

# -------------------------------------------------
# NAVIGATION & SIDEBAR
# -------------------------------------------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=70)
    st.markdown(f"### Welcome, **{st.session_state.username.title()}**")
    st.caption(f"Role: **{st.session_state.role}**")
    
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""
        st.session_state.parsed_resumes = {}
        st.rerun()
        
    st.divider()
    st.markdown("### Navigation")
    
    role = st.session_state.role
    if role == "Admin":
        menu_options = ["Admin Dashboard", "Upload & Parse Resume", "Skills & Categorization", "ATS Scoring & Audit", "Job Description Matcher", "Candidate Comparison Matrix", "Database History", "Generate PDF Report"]
    elif role == "Recruiter":
        menu_options = ["Recruiter Dashboard", "Upload & Parse Resume", "Candidate Comparison Matrix", "ATS Scoring & Audit", "Job Description Matcher", "Database History", "Generate PDF Report"]
    else: # Candidate
        menu_options = ["Candidate Dashboard", "Upload & Parse Resume", "Skills & Categorization", "ATS Scoring & Audit", "Job Description Matcher", "AI Resume Chatbot", "Generate PDF Report"]

    page_selection = st.radio("Go To", menu_options)

# Main Title Header
st.markdown("<h1 class='header-title'>⚡ AI Resume Analyzer Pro</h1>", unsafe_allow_html=True)
st.markdown("<p class='header-subtitle'>NLP Entity Extraction • Multi-Factor ATS Diagnostics • Semantic Job Matching</p>", unsafe_allow_html=True)
st.divider()

# Shared State
parsed_resumes = st.session_state.parsed_resumes
DEFAULT_JOB_SKILLS = ["Python", "SQL", "Machine Learning", "Docker", "Git", "REST API"]

# -------------------------------------------------
# 1. DASHBOARDS
# -------------------------------------------------
if page_selection in ["Admin Dashboard", "Recruiter Dashboard", "Candidate Dashboard"]:
    st.header(f"📊 {page_selection}")
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Uploaded Resumes", len(parsed_resumes))
    c2.metric("Skill Taxonomy Size", "300+")
    c3.metric("System Health", "Operational 🟢")
    c4.metric("ATS Scoring Engine", "Multi-Factor v2")
    
    st.markdown("---")
    st.markdown("### 🚀 Quick Start Instructions")
    st.markdown("""
    1. Navigate to **Upload & Parse Resume** in the sidebar.
    2. Upload one or multiple candidate resume PDF files.
    3. View instant **Skill Category Distribution**, **ATS Scores**, and **Experience Seniority**.
    4. Test semantic alignment under **Job Description Matcher**.
    5. Ask questions about candidate background using **AI Resume Chatbot**.
    6. Export executive reports via **Generate PDF Report**.
    """)
    
# -------------------------------------------------
# 2. UPLOAD & PARSE RESUME
# -------------------------------------------------
elif page_selection == "Upload & Parse Resume":
    st.header("📄 Upload & Parse Candidate Resumes")
    
    uploaded_files = st.file_uploader(
        "Upload Resume PDF(s)",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload PDF resumes to extract skills, education, contact details, and calculate ATS ratings."
    )
    
    if uploaded_files:
        for file in uploaded_files:
            file.seek(0)
            text = extract_text(file)
            contact = extract_contact_info(text)
            skills = extract_skills(text)
            cat_skills = extract_skills_categorized(text)
            degrees = extract_education(text)
            exp_years = extract_experience_years(text)
            seniority = get_seniority_level(exp_years)
            category = predict_category(text)
            
            ats_res = calculate_comprehensive_ats_score(skills, DEFAULT_JOB_SKILLS, text)
            
            cand_name = contact["name"] or file.name
            
            parsed_resumes[file.name] = {
                "filename": file.name,
                "text": text,
                "candidate_name": cand_name,
                "email": contact["email"],
                "phone": contact["phone"],
                "linkedin": contact["linkedin"],
                "github": contact["github"],
                "skills": skills,
                "categorized_skills": cat_skills,
                "degrees": degrees,
                "experience_years": exp_years,
                "seniority": seniority,
                "category": category,
                "ats_score": ats_res["total_ats_score"],
                "rating": ats_res["rating"],
                "recommendation": ats_res["recommendation"],
                "matched_skills": ats_res["matched_skills"],
                "missing_skills": ats_res["missing_skills"],
                "ats_breakdown": ats_res["breakdown"]
            }
            
        st.session_state.parsed_resumes = parsed_resumes
        st.success(f"Successfully processed {len(uploaded_files)} resume(s)!")

    if parsed_resumes:
        st.markdown("### Parsed Candidate Summaries")
        summary_list = []
        for name, data in parsed_resumes.items():
            summary_list.append({
                "Resume File": name,
                "Candidate Name": data["candidate_name"],
                "Predicted Role Category": data["category"],
                "Experience Years": f"{data['experience_years']} Yrs",
                "Seniority": data["seniority"],
                "ATS Score": f"{data['ats_score']}%",
                "Rating": data["rating"]
            })
            
        st.dataframe(pd.DataFrame(summary_list), use_container_width=True)
    else:
        st.info("Please upload PDF resumes above to begin parsing.")

# -------------------------------------------------
# 3. SKILLS & CATEGORIZATION
# -------------------------------------------------
elif page_selection == "Skills & Categorization":
    st.header("🎯 Extracted Skills & Domain Categorization")
    
    if not parsed_resumes:
        st.warning("Please upload a resume first under 'Upload & Parse Resume'.")
        st.stop()
        
    selected_name = st.selectbox("Select Candidate Resume", list(parsed_resumes.keys()))
    data = parsed_resumes[selected_name]
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Extracted Skill Inventory")
        chips_html = "".join([f"<span class='skill-chip'>{s}</span>" for s in data["skills"]])
        st.markdown(chips_html or "<em>No skills extracted</em>", unsafe_allow_html=True)
        
        st.markdown("---")
        st.subheader("Category Breakdown")
        for cat, cat_s in data["categorized_skills"].items():
            st.markdown(f"**{cat}** ({len(cat_s)}): {', '.join(cat_s)}")
            
    with col2:
        st.subheader("Skill Distribution Chart")
        cat_counts = {cat: len(s_list) for cat, s_list in data["categorized_skills"].items()}
        if cat_counts:
            df_cat = pd.DataFrame(list(cat_counts.items()), columns=["Category", "Count"])
            fig = px.pie(
                df_cat, names="Category", values="Count", 
                hole=0.4, color_discrete_sequence=px.colors.sequential.RdBu
            )
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#c9d1d9")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No skill categories available.")

# -------------------------------------------------
# 4. ATS SCORING & AUDIT
# -------------------------------------------------
elif page_selection == "ATS Scoring & Audit":
    st.header("📊 ATS Score & Keyword Audit")
    
    if not parsed_resumes:
        st.warning("Please upload a resume first under 'Upload & Parse Resume'.")
        st.stop()
        
    selected_name = st.selectbox("Select Candidate Resume", list(parsed_resumes.keys()))
    data = parsed_resumes[selected_name]
    
    c1, c2 = st.columns([1, 1])
    
    with c1:
        st.subheader("Overall ATS Match Score")
        gauge_fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=data["ats_score"],
            number={'suffix': "%"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#58a6ff"},
                'steps': [
                    {'range': [0, 50], 'color': "#2d1517"},
                    {'range': [50, 75], 'color': "#262c36"},
                    {'range': [75, 100], 'color': "#1a3a2a"}
                ]
            }
        ))
        gauge_fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#c9d1d9", height=250)
        st.plotly_chart(gauge_fig, use_container_width=True)
        
        st.info(f"**Recommendation**: {data['recommendation']}")
        
    with c2:
        st.subheader("ATS Scoring Dimension Breakdown")
        breakdown = data["ats_breakdown"]
        df_bd = pd.DataFrame(list(breakdown.items()), columns=["Dimension", "Score Points"])
        fig_bd = px.bar(df_bd, x="Dimension", y="Score Points", color="Score Points", color_continuous_scale="Viridis")
        fig_bd.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#c9d1d9")
        st.plotly_chart(fig_bd, use_container_width=True)
        
    st.markdown("---")
    st.subheader("Missing Target Keywords & Skills")
    if data["missing_skills"]:
        missing_html = "".join([f"<span class='skill-chip-missing'>{s}</span>" for s in data["missing_skills"]])
        st.markdown(missing_html, unsafe_allow_html=True)
    else:
        st.success("🎉 Outstanding! All target baseline skills were found in this resume.")

    if st.button("💾 Persist Analysis Record to Database"):
        save_resume_analysis(
            candidate_name=data["candidate_name"],
            skills_found=data["skills"],
            ats_score=data["ats_score"],
            recommendation=data["recommendation"],
            email=data["email"],
            category=data["category"]
        )
        st.success(f"Record for '{data['candidate_name']}' saved to database!")

# -------------------------------------------------
# 5. JOB DESCRIPTION MATCHER
# -------------------------------------------------
elif page_selection == "Job Description Matcher":
    st.header("💼 Semantic Job Description Matcher")
    
    if not parsed_resumes:
        st.warning("Please upload a resume first.")
        st.stop()
        
    selected_name = st.selectbox("Select Candidate Resume", list(parsed_resumes.keys()))
    data = parsed_resumes[selected_name]
    
    jd_input = st.text_area("Paste Target Job Description (JD)", height=200, placeholder="Paste job title, required skills, and responsibilities here...")
    
    if st.button("Analyze Alignment & Match Score"):
        if not jd_input.strip():
            st.warning("Please paste a Job Description.")
        else:
            match_res = match_resume_job_detailed(data["text"], jd_input)
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Overall Alignment Score", f"{match_res['overall_match_score']}%")
            c2.metric("Semantic Text Similarity", f"{match_res['semantic_similarity_score']}%")
            c3.metric("Skill Overlap Match", f"{match_res['skill_overlap_score']}%")
            
            st.markdown("---")
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                st.subheader("Matched Job Skills")
                st.write(", ".join(match_res["matched_skills"]) if match_res["matched_skills"] else "None")
            with col_m2:
                st.subheader("Missing JD Skills")
                st.write(", ".join(match_res["missing_skills"]) if match_res["missing_skills"] else "None")

# -------------------------------------------------
# 6. CANDIDATE COMPARISON MATRIX
# -------------------------------------------------
elif page_selection == "Candidate Comparison Matrix":
    st.header("🏆 Candidate Side-by-Side Comparison Matrix")
    
    if len(parsed_resumes) < 2:
        st.info("Upload 2 or more resumes under 'Upload & Parse Resume' to enable comparison matrix.")
    else:
        comp_rows = []
        for name, d in parsed_resumes.items():
            comp_rows.append({
                "Candidate": d["candidate_name"],
                "File": name,
                "Predicted Role": d["category"],
                "Total Skills": len(d["skills"]),
                "Experience Years": d["experience_years"],
                "Seniority": d["seniority"],
                "ATS Score": d["ats_score"]
            })
            
        df_comp = pd.DataFrame(comp_rows).sort_values(by="ATS Score", ascending=False)
        st.dataframe(df_comp, use_container_width=True)
        
        st.subheader("Candidate ATS Comparison")
        fig_bar = px.bar(df_comp, x="Candidate", y="ATS Score", color="ATS Score", color_continuous_scale="Blues")
        fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#c9d1d9")
        st.plotly_chart(fig_bar, use_container_width=True)

# -------------------------------------------------
# 7. AI RESUME CHATBOT
# -------------------------------------------------
elif page_selection == "AI Resume Chatbot":
    st.header("🤖 Conversational Resume AI Assistant")
    
    if not parsed_resumes:
        st.warning("Please upload a resume first.")
        st.stop()
        
    selected_name = st.selectbox("Select Candidate Resume", list(parsed_resumes.keys()))
    data = parsed_resumes[selected_name]
    
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
        
    user_query = st.text_input("Ask any question about this candidate's resume (e.g. 'What is their ATS score?', 'What are their missing skills?'):")
    
    if st.button("Ask Assistant"):
        if user_query.strip():
            answer = resume_chatbot_response(
                user_query, data["text"], data["ats_score"], data["skills"], data["missing_skills"]
            )
            st.session_state.chat_history.append({"q": user_query, "a": answer})
            
    for item in st.session_state.chat_history[::-1]:
        st.markdown(f"**You**: {item['q']}")
        st.success(f"**AI Assistant**: {item['a']}")
        st.markdown("---")

# -------------------------------------------------
# 8. DATABASE HISTORY
# -------------------------------------------------
elif page_selection == "Database History":
    st.header("📂 Saved Database Records")
    records = get_all_analysis()
    
    if not records:
        st.info("No records found in database.")
    else:
        hist_data = []
        for r in records:
            hist_data.append({
                "ID": r.id,
                "Candidate Name": r.candidate_name,
                "Email": r.email,
                "Category": r.category,
                "ATS Score": f"{r.ats_score}%",
                "Recommendation": r.recommendation,
                "Skills": r.skills_found[:80] + "..." if r.skills_found and len(r.skills_found) > 80 else r.skills_found
            })
            
        st.dataframe(pd.DataFrame(hist_data), use_container_width=True)

# -------------------------------------------------
# 9. GENERATE PDF REPORT
# -------------------------------------------------
elif page_selection == "Generate PDF Report":
    st.header("📄 Export PDF Executive Report")
    
    if not parsed_resumes:
        st.warning("Please upload a resume first.")
        st.stop()
        
    selected_name = st.selectbox("Select Candidate Resume", list(parsed_resumes.keys()))
    data = parsed_resumes[selected_name]
    
    st.write(f"Candidate: **{data['candidate_name']}**")
    st.write(f"ATS Score: **{data['ats_score']}%**")
    st.write(f"Extracted Skills Count: **{len(data['skills'])}**")
    
    if st.button("Generate & Prepare PDF"):
        pdf_buffer = generate_pdf_report(
            candidate_name=data["candidate_name"],
            skills=data["skills"],
            ats_score=data["ats_score"],
            missing_skills=data["missing_skills"],
            job_match_score=75.0,
            recommendation=data["recommendation"]
        )
        
        st.download_button(
            label="⬇ Download PDF Executive Report",
            data=pdf_buffer,
            file_name=f"{data['candidate_name']}_resume_analysis_report.pdf",
            mime="application/pdf"
        )