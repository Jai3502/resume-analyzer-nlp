import math
from collections import Counter
from backend.skill_extractor import extract_skills

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except Exception:
    SKLEARN_AVAILABLE = False

def _fallback_jaccard_similarity(text1: str, text2: str) -> float:
    """Fallback text similarity calculation if scikit-learn C++ DLLs are missing."""
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    if not words1 or not words2:
        return 0.0
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    return round((len(intersection) / len(union)) * 100.0, 2)

def match_resume_job(resume: str, job: str) -> float:
    """Calculate combined job match percentage using TF-IDF cosine similarity or fallback."""
    if not resume.strip() or not job.strip():
        return 0.0
        
    if SKLEARN_AVAILABLE:
        try:
            vectorizer = TfidfVectorizer(stop_words="english")
            vectors = vectorizer.fit_transform([resume, job])
            similarity = cosine_similarity(vectors)
            score = similarity[0][1] * 100.0
            return round(score, 2)
        except Exception:
            pass
            
    return _fallback_jaccard_similarity(resume, job)

def match_resume_job_detailed(resume: str, job: str) -> dict:
    """Calculate detailed match score including semantic score, skill overlap, missing skills."""
    base_match = match_resume_job(resume, job)
    
    resume_skills = set(extract_skills(resume))
    job_skills = set(extract_skills(job))
    
    matched = list(resume_skills.intersection(job_skills))
    missing = list(job_skills - resume_skills)
    
    skill_match_percent = (len(matched) / max(len(job_skills), 1)) * 100.0 if job_skills else base_match
    combined_score = round((base_match * 0.5) + (skill_match_percent * 0.5), 1)
    
    return {
        "overall_match_score": combined_score,
        "semantic_similarity_score": base_match,
        "skill_overlap_score": round(skill_match_percent, 1),
        "matched_skills": matched,
        "missing_skills": missing
    }