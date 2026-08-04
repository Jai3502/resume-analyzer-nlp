import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_login_endpoint():
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "Admin"

def test_job_match_endpoint():
    response = client.post(
        "/api/v1/jobs/match",
        json={
            "resume_text": "Experienced Python developer with SQL and Docker.",
            "job_description": "Looking for Python SQL engineer with Docker experience."
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "overall_match_score" in data
    assert data["overall_match_score"] > 0
