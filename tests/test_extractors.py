import pytest
from backend.contact_extractor import extract_contact_info, extract_email, extract_phone
from backend.skill_extractor import extract_skills, extract_skills_categorized
from backend.education_extractor import extract_education
from backend.experience_extractor import extract_experience_years, get_seniority_level
from backend.classifier import predict_category

SAMPLE_RESUME = """
John Doe
Email: john.doe@example.com | Phone: +1 555-123-4567
LinkedIn: linkedin.com/in/johndoe | GitHub: github.com/johndoe

Summary:
Experienced Data Scientist with 5 years of experience in Python, SQL, Machine Learning, Docker, and AWS.
Holds a B.Tech in Computer Science.

Experience:
Senior Data Scientist - Tech Corp (2020 - Present)
- Developed machine learning pipelines using Scikit-Learn, TensorFlow, and Pandas.
- Deployed microservices using Docker, FastAPI, and PostgreSQL on AWS.

Education:
B.Tech in Computer Science - State University (2016 - 2020)
"""

def test_contact_extractor():
    info = extract_contact_info(SAMPLE_RESUME)
    assert info["name"] == "John Doe"
    assert info["email"] == "john.doe@example.com"
    assert info["phone"] is not None
    assert "linkedin.com/in/johndoe" in info["linkedin"]
    assert "github.com/johndoe" in info["github"]

def test_skill_extractor():
    skills = extract_skills(SAMPLE_RESUME)
    assert "Python" in skills
    assert "SQL" in skills
    assert "Machine Learning" in skills
    assert "Docker" in skills
    assert "AWS" in skills

def test_education_extractor():
    degrees = extract_education(SAMPLE_RESUME)
    assert "B.Tech" in degrees

def test_experience_extractor():
    years = extract_experience_years(SAMPLE_RESUME)
    assert years >= 5.0
    seniority = get_seniority_level(years)
    assert "Senior" in seniority

def test_classifier():
    category = predict_category(SAMPLE_RESUME)
    assert category in ["Data Science", "Software Engineering", "Web Development", "General / Technology"]
