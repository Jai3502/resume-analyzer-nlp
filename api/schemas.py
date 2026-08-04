from pydantic import BaseModel, EmailStr, ConfigDict
from typing import List, Optional, Dict, Any

class Token(BaseModel):
    access_token: str
    token_type: str
    username: str
    role: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    password: str
    role: Optional[str] = "Candidate"

class UserResponse(BaseModel):
    id: int
    username: str
    role: str

    model_config = ConfigDict(from_attributes=True)

class ResumeAnalysisResponse(BaseModel):
    filename: str
    candidate_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    category: str
    extracted_skills: List[str] = []
    categorized_skills: Dict[str, List[str]] = {}
    experience_years: float
    seniority_level: str
    education_degrees: List[str] = []
    ats_score: float
    rating: str
    recommendation: str
    matched_skills: List[str] = []
    missing_skills: List[str] = []

class JobMatchRequest(BaseModel):
    resume_text: str
    job_description: str

class JobMatchResponse(BaseModel):
    overall_match_score: float
    semantic_similarity_score: float
    skill_overlap_score: float
    matched_skills: List[str]
    missing_skills: List[str]

class ChatRequest(BaseModel):
    question: str
    resume_text: str
    ats_score: float
    skills: List[str]
    missing_skills: List[str]

class ChatResponse(BaseModel):
    question: str
    answer: str
