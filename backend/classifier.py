import os
import re
from typing import Dict

CATEGORY_KEYWORDS = {
    "Data Science": ["python", "machine learning", "deep learning", "pandas", "numpy", "tensorflow", "pytorch", "scikit-learn", "data science", "nlp", "model"],
    "Software Engineering": ["java", "c++", "c#", "object oriented", "git", "algorithms", "data structures", "system design", "software engineer", "backend"],
    "Web Development": ["javascript", "typescript", "react", "node.js", "html5", "css3", "vue", "angular", "express", "frontend", "web developer"],
    "DevOps & Cloud": ["docker", "kubernetes", "aws", "azure", "gcp", "ci/cd", "terraform", "ansible", "linux", "cloud architect", "devops"],
    "Data Engineering": ["sql", "spark", "kafka", "airflow", "snowflake", "bigquery", "etl", "data warehouse", "data pipeline", "databricks"],
    "Cyber Security": ["penetration testing", "network security", "ethical hacking", "siem", "cryptography", "owasp", "soc", "security engineer"],
    "Product & Project Management": ["agile", "scrum", "jira", "roadmap", "stakeholder", "product manager", "project manager", "kpi"],
    "HR & Talent Acquisition": ["recruitment", "sourcing", "onboarding", "talent acquisition", "employee engagement", "hr manager", "payroll"]
}

MODEL = None
TFIDF = None

try:
    import joblib
    model_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models", "classifier.pkl"))
    tfidf_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models", "tfidf.pkl"))
    
    if os.path.exists(model_path) and os.path.exists(tfidf_path):
        MODEL = joblib.load(model_path)
        TFIDF = joblib.load(tfidf_path)
except Exception:
    MODEL = None
    TFIDF = None

def rule_based_classifier(text: str) -> str:
    """Fallback keyword-density category predictor."""
    text_lower = text.lower()
    scores: Dict[str, int] = {}
    
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = 0
        for kw in keywords:
            pattern = r'(?<![a-zA-Z0-9_])' + re.escape(kw) + r'(?![a-zA-Z0-9_])'
            score += len(re.findall(pattern, text_lower))
        scores[category] = score
        
    best_cat = max(scores, key=scores.get)
    if scores[best_cat] > 0:
        return best_cat
    return "General / Technology"

def predict_category(text: str) -> str:
    """Predict resume role category using ML model or Rule-based fallback."""
    if MODEL is not None and TFIDF is not None:
        try:
            vector = TFIDF.transform([text])
            pred = MODEL.predict(vector)
            return pred[0]
        except Exception:
            pass
            
    return rule_based_classifier(text)