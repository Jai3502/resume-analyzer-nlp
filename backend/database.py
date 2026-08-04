import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from backend.config import settings

DATABASE_URL = settings.DATABASE_URL

# SQLite requires check_same_thread=False
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Candidate")
    created_at = Column(DateTime, default=datetime.utcnow)

class ResumeAnalysis(Base):
    __tablename__ = "resume_analysis"

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    skills_found = Column(Text, nullable=True)
    ats_score = Column(Float, nullable=False)
    category = Column(String, nullable=True)
    recommendation = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class JobPosting(Base):
    __tablename__ = "job_postings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

def create_tables():
    """Create database tables if they do not exist."""
    Base.metadata.create_all(bind=engine)

def get_db():
    """FastAPI dependency for database session scope."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def save_resume_analysis(
    candidate_name: str, 
    skills_found: list, 
    ats_score: float, 
    recommendation: str,
    email: str = None,
    category: str = "General"
):
    db: Session = SessionLocal()
    try:
        skills_str = ", ".join(skills_found) if isinstance(skills_found, list) else str(skills_found)
        record = ResumeAnalysis(
            candidate_name=candidate_name,
            email=email,
            skills_found=skills_str,
            ats_score=float(ats_score),
            category=category,
            recommendation=recommendation
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def get_all_analysis():
    db: Session = SessionLocal()
    try:
        records = db.query(ResumeAnalysis).order_by(ResumeAnalysis.created_at.desc()).all()
        return records
    finally:
        db.close()

# Auto create tables on import
create_tables()