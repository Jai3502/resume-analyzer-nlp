import pytest
from backend.database import save_resume_analysis, get_all_analysis

def test_database_crud():
    record = save_resume_analysis(
        candidate_name="Test Candidate",
        skills_found=["Python", "SQL"],
        ats_score=85.5,
        recommendation="Excellent Match",
        email="test@example.com",
        category="Data Science"
    )
    assert record.id is not None
    assert record.candidate_name == "Test Candidate"
    assert record.ats_score == 85.5

    all_records = get_all_analysis()
    assert len(all_records) > 0
    names = [r.candidate_name for r in all_records]
    assert "Test Candidate" in names
