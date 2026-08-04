from typing import List
from backend.contact_extractor import extract_contact_info
from backend.experience_extractor import extract_experience_years

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except Exception:
    SKLEARN_AVAILABLE = False

def resume_chatbot_response(
    question: str, 
    resume_text: str, 
    ats_score: float, 
    skills: List[str], 
    missing_skills: List[str]
) -> str:
    """Enterprise RAG & Intent-driven Resume Q&A chatbot response."""
    if not question.strip():
        return "Please ask a specific question about the resume."
        
    q_lower = question.lower().strip()

    # Intent 1: ATS & Evaluation
    if any(k in q_lower for k in ["ats", "score", "rating", "percentage"]):
        return f"The calculated ATS Score for this resume is {ats_score}%. A score above 75% indicates strong alignment for automated screening."

    # Intent 2: Missing Skills & Gaps
    if any(k in q_lower for k in ["missing", "gap", "lack", "weakness"]):
        if missing_skills:
            return f"The missing target skills identified are: {', '.join(missing_skills)}. Adding these skills or relevant project experience will boost the ATS score."
        return "No missing skills identified! The candidate's resume covers all target job requirements."

    # Intent 3: Skills Overview
    if any(k in q_lower for k in ["skill", "technolog", "stack", "tool", "know"]):
        if skills:
            return f"Extracted Skills ({len(skills)}): {', '.join(skills)}."
        return "No explicit technical skills were detected in the parsed text."

    # Intent 4: Contact & Identity
    if any(k in q_lower for k in ["name", "email", "phone", "contact", "linkedin", "github"]):
        info = extract_contact_info(resume_text)
        parts = [f"{k.title()}: {v}" for k, v in info.items() if v]
        return "Candidate Contact Details:\n" + "\n".join(parts)

    # Intent 5: Experience & Seniority
    if any(k in q_lower for k in ["experience", "years", "work", "seniority", "history"]):
        years = extract_experience_years(resume_text)
        return f"Estimated Total Experience: ~{years} Years. The resume shows active work history across technical domain roles."

    # Intent 6: Optimization Suggestions
    if any(k in q_lower for k in ["improve", "suggest", "better", "optimize", "advice"]):
        return (
            "Key recommendations to improve this resume:\n"
            "1. Quantify achievements with metrics (e.g. 'Improved efficiency by 35%').\n"
            "2. Incorporate missing target skills into work experience bullet points.\n"
            "3. Ensure standard section headers (Experience, Education, Skills, Projects).\n"
            "4. Include links to active GitHub projects or professional portfolio."
        )

    # Intent 7: Sentence Retrieval
    sentences = [s.strip() for s in resume_text.replace("\n", ". ").split(".") if len(s.strip()) > 15]
    if not sentences:
        return "The resume text does not contain enough extractable content to answer this specific question."

    if SKLEARN_AVAILABLE:
        try:
            data = sentences + [question]
            vectorizer = TfidfVectorizer(stop_words="english")
            vectors = vectorizer.fit_transform(data)

            similarity = cosine_similarity(vectors[-1], vectors[:-1]).flatten()
            best_index = similarity.argmax()

            if similarity[best_index] >= 0.1:
                return f"According to the resume: \"{sentences[best_index]}\""
        except Exception:
            pass

    # Keyword match fallback for sentence retrieval
    q_words = set(q_lower.split())
    best_sentence = None
    max_overlap = 0
    for sent in sentences:
        s_words = set(sent.lower().split())
        overlap = len(q_words.intersection(s_words))
        if overlap > max_overlap:
            max_overlap = overlap
            best_sentence = sent

    if best_sentence and max_overlap >= 2:
        return f"According to the resume: \"{best_sentence}\""

    return "I couldn't find a direct answer to that question in the candidate's resume."