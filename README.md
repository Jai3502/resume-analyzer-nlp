# ⚡ AI Resume Analyzer Pro (Enterprise Edition)

An industry-grade AI-powered Resume Evaluation, Candidate Ranking, and Semantic Job Matching platform built with Python, FastAPI, Streamlit, spaCy NLP, scikit-learn, and ReportLab.

![System Architecture](https://img.shields.io/badge/Architecture-FastAPI%20%7C%20Streamlit%20%7C%20PostgreSQL-blue)
![Python Version](https://img.shields.io/badge/Python-3.10%2B-green)
![License](https://img.shields.io/badge/License-MIT-purple)

---

## 🌟 Enterprise Highlights

- 🎯 **300+ Categorized Skill Taxonomy**: Precise regex word-boundary matching with alias normalization (`ML` -> `Machine Learning`, `JS` -> `JavaScript`, `K8s` -> `Kubernetes`).
- 📊 **Multi-Factor ATS Diagnostics Engine**: Evaluates Skill Match (40%), Experience Seniority (25%), Education Level (15%), and Contextual Relevance (20%).
- 💼 **Semantic Job Description Matcher**: Cosine similarity + skill overlap matrix for targeted hiring alignment.
- 🤖 **Interactive AI Resume Chatbot**: Intent routing & RAG-driven sentence similarity retrieval for automated candidate Q&A.
- 📄 **Executive PDF Report Generator**: Custom ReportLab PDF export with ATS score gauge graphics, candidate details grid, and missing skill callouts.
- 🔐 **JWT Token Auth & RBAC**: Role-based access control for **Admin**, **Recruiter**, and **Candidate** views.
- ⚡ **Dual Database Engine**: Zero-config SQLite local development default with seamless PostgreSQL production docker deployment.

---

## 📁 Repository Structure

```
Resume_Analyzer/
├── api/
│   ├── auth.py              # JWT authentication & security context
│   ├── Dockerfile           # FastAPI container definition
│   ├── main.py              # REST API endpoints & OpenAPI setup
│   └── schemas.py           # Pydantic request/response schemas
├── backend/
│   ├── ats_score.py         # Multi-factor ATS scoring algorithm
│   ├── classifier.py        # Resume role category classifier & fallback
│   ├── config.py            # Environment settings & configuration
│   ├── contact_extractor.py # Candidate name, email, phone, LinkedIn extractor
│   ├── database.py         # SQLAlchemy ORM models & session manager
│   ├── education_extractor.py # Degree, field of study & GPA extractor
│   ├── experience_extractor.py # Total years & seniority calculator
│   ├── job_matcher.py       # TF-IDF & semantic job matching engine
│   ├── pdf_parser.py        # PDF document text parser
│   ├── preprocess.py       # NLTK & spaCy text cleaning pipeline
│   ├── report_generator.py # ReportLab PDF report builder
│   ├── resume_chatbot.py    # Intent-based RAG chatbot
│   ├── skill_extractor.py   # Categorized skill taxonomy extractor
│   └── utils.py             # General helper utilities
├── data/
│   └── skills.csv           # 300+ categorized skill taxonomy database
├── frontend/
│   └── app.py               # Streamlit Glassmorphism UI application
├── tests/
│   ├── test_api.py          # FastAPI endpoint integration tests
│   ├── test_ats_score.py    # ATS scoring unit tests
│   ├── test_database.py     # Database CRUD unit tests
│   └── test_extractors.py   # NLP extractor unit tests
├── .env.example             # Environment variable template
├── docker-compose.yml       # Multi-container orchestrator
├── Dockerfile               # Streamlit Frontend container definition
├── requirements.txt         # Pinned Python package dependencies
└── README.md                # Project documentation
```

---

## 🚀 Quick Start Guide

### 1. Local Setup (Virtual Environment)

```bash
# Clone repository
git clone https://github.com/Jai3502/resume-analyzer-nlp.git
cd Resume_Analyzer

# Create & activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy language model
python -m spacy download en_core_web_sm
```

### 2. Run Applications

#### Launch Streamlit Frontend:
```bash
streamlit run frontend/app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

#### Launch FastAPI REST Server:
```bash
uvicorn api.main:app --reload --port 8000
```
Explore Interactive OpenAPI Documentation at [http://localhost:8000/docs](http://localhost:8000/docs).

---

## 🧪 Running Automated Tests

Run the test suite via `pytest`:

```bash
pytest -v
```

---

## 🐳 Docker Deployment

To launch the complete stack (FastAPI Backend + Streamlit Frontend + PostgreSQL Database):

```bash
docker-compose up --build -d
```

- **Frontend UI**: [http://localhost:8501](http://localhost:8501)
- **FastAPI Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **PostgreSQL Database**: `localhost:5432`

---

## 🔐 Credentials for Demo

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Recruiter | `recruiter` | `recruiter123` |
| Candidate | `candidate` | `candidate123` |

---

## 📄 License

This project is licensed under the MIT License.
