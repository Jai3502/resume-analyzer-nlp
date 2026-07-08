from fastapi import FastAPI
from fastapi import UploadFile, File

from backend.pdf_parser import extract_text
from backend.skill_extractor import extract_skills
from backend.ats_score import ats_score

app = FastAPI(
    title="Resume Analyzer API",
    description="FastAPI backend for AI Resume Analyzer",
    version="1.0"
)


@app.get("/")
def home():
    return {
        "message": "Resume Analyzer API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
@app.post("/analyze-resume")
async def analyze_resume(
    file: UploadFile = File(...)
):

    resume_text = extract_text(
        file.file
    )

    skills = extract_skills(
        resume_text
    )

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


    return {
        "filename": file.filename,
        "skills": skills,
        "ats_score": score
    }