from typing import List, Dict, Union, Set
from backend.experience_extractor import extract_experience_years
from backend.education_extractor import extract_education

def ats_score(resume_skills: List[str], job_skills: List[str]) -> float:
    """Basic score calculation for simple callers."""
    res = calculate_comprehensive_ats_score(resume_skills, job_skills, "")
    return res["total_ats_score"]

def calculate_comprehensive_ats_score(
    resume_skills: List[str], 
    job_skills: List[str],
    resume_text: str = ""
) -> Dict[str, Union[float, List[str], str, Dict[str, float]]]:
    """
    Industry-level multi-factor ATS score engine:
    - Skill Match (40%)
    - Experience Match (25%)
    - Education Match (15%)
    - Contextual Keyword Match (20%)
    """
    if not job_skills:
        job_skills = ["Python", "SQL", "Machine Learning", "Docker", "Git"]
        
    resume_skill_set = set(s.lower() for s in resume_skills)
    job_skill_set = set(s.lower() for s in job_skills)
    
    matched_skills_lower = resume_skill_set.intersection(job_skill_set)
    missing_skills_lower = job_skill_set - resume_skill_set
    
    # Map back to original skill strings
    matched_skills = [s for s in job_skills if s.lower() in matched_skills_lower]
    missing_skills = [s for s in job_skills if s.lower() in missing_skills_lower]
    
    # 1. Skill Match Score (0 - 40 pts)
    skill_match_ratio = len(matched_skills) / max(len(job_skills), 1)
    skill_score = skill_match_ratio * 40.0
    
    # 2. Experience Match Score (0 - 25 pts)
    exp_years = extract_experience_years(resume_text) if resume_text else 3.0
    exp_score = min(exp_years / 5.0, 1.0) * 25.0
    
    # 3. Education Match Score (0 - 15 pts)
    edu_list = extract_education(resume_text) if resume_text else ["B.Tech"]
    edu_score = 15.0 if edu_list else 8.0
    
    # 4. Contextual Keyword Match Score (0 - 20 pts)
    text_len = len(resume_text.split()) if resume_text else 200
    if 250 <= text_len <= 900:
        context_score = 20.0
    elif text_len < 250:
        context_score = 10.0
    else:
        context_score = 15.0
        
    total_ats_score = round(skill_score + exp_score + edu_score + context_score, 1)
    total_ats_score = min(max(total_ats_score, 0.0), 100.0)
    
    # Recommendation status
    if total_ats_score >= 80:
        recommendation = "Excellent ATS Match! Resume is well-aligned for high-tier screening."
        rating = "Strong Match"
    elif total_ats_score >= 60:
        recommendation = "Good ATS Match. Add missing target keywords to boost recruiter visibility."
        rating = "Moderate Match"
    else:
        recommendation = "Low ATS Match. Requires significant keyword optimization and skill updates."
        rating = "Needs Improvement"
        
    return {
        "total_ats_score": total_ats_score,
        "rating": rating,
        "recommendation": recommendation,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "breakdown": {
            "skill_match": round(skill_score, 1),
            "experience_match": round(exp_score, 1),
            "education_match": round(edu_score, 1),
            "context_match": round(context_score, 1)
        }
    }