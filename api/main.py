from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, status, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from typing import List, Optional
import io

from backend.config import settings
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

from api.schemas import (
    Token, UserLogin, ResumeAnalysisResponse, 
    JobMatchRequest, JobMatchResponse, 
    ChatRequest, ChatResponse
)
from api.auth import create_access_token, verify_password, get_password_hash

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise REST API for AI Resume Parsing, ATS Scoring & Candidate Matching",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock Credentials for Demo Auth
DEMO_USERS = {
    "admin": {"password_hash": get_password_hash("admin123"), "role": "Admin"},
    "recruiter": {"password_hash": get_password_hash("recruiter123"), "role": "Recruiter"},
    "candidate": {"password_hash": get_password_hash("candidate123"), "role": "Candidate"},
}

@app.get("/", tags=["Health & Status"])
def root():
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "online",
        "docs": "/docs"
    }

@app.get("/health", tags=["Health & Status"])
def health_check():
    return {"status": "healthy"}

@app.post("/api/v1/auth/login", response_model=Token, tags=["Authentication"])
def login(user_login: UserLogin):
    user = DEMO_USERS.get(user_login.username)
    if not user or not verify_password(user_login.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    access_token = create_access_token(
        data={"sub": user_login.username, "role": user["role"]}
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": user_login.username,
        "role": user["role"]
    }

@app.post("/api/v1/resumes/analyze", response_model=ResumeAnalysisResponse, tags=["Resume Processing"])
async def analyze_resume(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
    try:
        resume_text = extract_text(file.file)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse PDF file: {str(e)}")

    contact = extract_contact_info(resume_text)
    skills = extract_skills(resume_text)
    categorized_skills = extract_skills_categorized(resume_text)
    degrees = extract_education(resume_text)
    exp_years = extract_experience_years(resume_text)
    seniority = get_seniority_level(exp_years)
    category = predict_category(resume_text)

    # Standard job skill target for baseline evaluation
    target_job_skills = ["Python", "SQL", "Machine Learning", "Docker", "Git", "REST API"]
    ats_res = calculate_comprehensive_ats_score(skills, target_job_skills, resume_text)

    # Persist analysis to DB automatically
    candidate_name = contact["name"] or file.filename
    save_resume_analysis(
        candidate_name=candidate_name,
        skills_found=skills,
        ats_score=ats_res["total_ats_score"],
        recommendation=ats_res["recommendation"],
        email=contact["email"],
        category=category
    )

    return {
        "filename": file.filename,
        "candidate_name": candidate_name,
        "email": contact["email"],
        "phone": contact["phone"],
        "linkedin": contact["linkedin"],
        "github": contact["github"],
        "category": category,
        "extracted_skills": skills,
        "categorized_skills": categorized_skills,
        "experience_years": exp_years,
        "seniority_level": seniority,
        "education_degrees": degrees,
        "ats_score": ats_res["total_ats_score"],
        "rating": ats_res["rating"],
        "recommendation": ats_res["recommendation"],
        "matched_skills": ats_res["matched_skills"],
        "missing_skills": ats_res["missing_skills"]
    }

@app.post("/api/v1/jobs/match", response_model=JobMatchResponse, tags=["Job Matching"])
def match_job(req: JobMatchRequest):
    res = match_resume_job_detailed(req.resume_text, req.job_description)
    return res

@app.post("/api/v1/chatbot/ask", response_model=ChatResponse, tags=["Resume Chatbot"])
def chatbot_ask(req: ChatRequest):
    ans = resume_chatbot_response(
        req.question, req.resume_text, req.ats_score, req.skills, req.missing_skills
    )
    return {"question": req.question, "answer": ans}

@app.get("/api/v1/history", tags=["Analytics & History"])
def get_history():
    records = get_all_analysis()
    return [
        {
            "id": r.id,
            "candidate_name": r.candidate_name,
            "email": r.email,
            "skills": r.skills_found,
            "ats_score": r.ats_score,
            "category": r.category,
            "recommendation": r.recommendation,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in records
    ]

@app.post("/api/v1/reports/pdf", tags=["Reports"])
async def download_pdf_report(candidate_name: str, ats_score: float, skills: List[str]):
    pdf_buffer = generate_pdf_report(candidate_name=candidate_name, skills=skills, ats_score=ats_score)
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={candidate_name}_resume_report.pdf"}
    )