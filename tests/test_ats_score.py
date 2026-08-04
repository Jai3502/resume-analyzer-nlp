import pytest
from backend.ats_score import calculate_comprehensive_ats_score, ats_score
from backend.job_matcher import match_resume_job, match_resume_job_detailed

def test_ats_score_calculation():
    resume_skills = ["Python", "SQL", "Machine Learning", "Docker"]
    job_skills = ["Python", "SQL", "Machine Learning", "Docker", "AWS", "Kubernetes"]
    
    score = ats_score(resume_skills, job_skills)
    assert 0.0 <= score <= 100.0

def test_comprehensive_ats_score():
    resume_skills = ["Python", "SQL", "Machine Learning", "Docker"]
    job_skills = ["Python", "SQL", "Machine Learning", "AWS"]
    resume_text = "John Doe, 5 years experience in Python, SQL, ML, Docker. B.Tech in CS."
    
    res = calculate_comprehensive_ats_score(resume_skills, job_skills, resume_text)
    assert res["total_ats_score"] > 50.0
    assert "Python" in res["matched_skills"]
    assert "AWS" in res["missing_skills"]

def test_job_matcher():
    resume = "Python SQL Machine Learning Docker Data Science"
    job = "Looking for Senior Data Scientist with Python, SQL, Machine Learning experience."
    
    score = match_resume_job(resume, job)
    assert score > 0.0
    
    detailed = match_resume_job_detailed(resume, job)
    assert detailed["overall_match_score"] > 0.0
    assert "matched_skills" in detailed
