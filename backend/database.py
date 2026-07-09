from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "postgresql://postgres:jaipost@host.docker.internal:5432/resume_analyzer"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()


class ResumeAnalysis(Base):
    __tablename__ = "resume_analysis"

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String)
    skills_found = Column(String)
    ats_score = Column(Float)
    recommendation = Column(String)


def create_tables():
    Base.metadata.create_all(bind=engine)


def save_resume_analysis(candidate_name, skills_found, ats_score, recommendation):
    db = SessionLocal()

    record = ResumeAnalysis(
        candidate_name=candidate_name,
        skills_found=", ".join(skills_found),
        ats_score=ats_score,
        recommendation=recommendation
    )

    db.add(record)
    db.commit()
    db.close()

    

def get_all_analysis():
    db = SessionLocal()
    records = db.query(ResumeAnalysis).all()
    db.close()
    return records