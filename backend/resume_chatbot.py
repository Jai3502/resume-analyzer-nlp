from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def resume_chatbot_response(question, resume_text, ats_score, skills, missing_skills):
    question = question.lower().strip()

    if "ats" in question or "score" in question:
        return f"Your ATS Score is {ats_score}%"

    if "missing" in question or "gap" in question:
        return "Missing skills are: " + ", ".join(missing_skills) if missing_skills else "No missing skills found."

    if "skill" in question:
        return "Your skills are: " + ", ".join(skills) if skills else "No skills found."

    if "improve" in question or "suggest" in question:
        return "Improve your resume by adding projects, certifications, achievements, and job-related keywords."

    sentences = resume_text.replace("\n", ". ").split(".")
    sentences = [s.strip() for s in sentences if len(s.strip()) > 15]

    if not sentences:
        return "I could not find enough resume content."

    data = sentences + [question]

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(data)

    similarity = cosine_similarity(vectors[-1], vectors[:-1]).flatten()
    best_index = similarity.argmax()

    if similarity[best_index] < 0.02:
        return "I could not find this information in resume."

    return sentences[best_index]