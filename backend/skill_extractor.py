import os
import re
import pandas as pd
from typing import List, Dict, Union

# Global skill database cache
_SKILLS_CACHE = None

def load_skills_db():
    global _SKILLS_CACHE
    if _SKILLS_CACHE is not None:
        return _SKILLS_CACHE

    csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "skills.csv"))
    
    if not os.path.exists(csv_path):
        # Fallback basic list if CSV is missing
        _SKILLS_CACHE = [
            {"Category": "Programming", "Skill": "Python", "Aliases": ["py"]},
            {"Category": "Programming", "Skill": "SQL", "Aliases": []},
            {"Category": "AI & Machine Learning", "Skill": "Machine Learning", "Aliases": ["ml"]},
            {"Category": "Cloud & DevOps", "Skill": "Docker", "Aliases": []}
        ]
        return _SKILLS_CACHE

    df = pd.read_csv(csv_path).fillna("")
    skills_list = []
    
    for _, row in df.iterrows():
        cat = row.get("Category", "General")
        skill = str(row.get("Skill", "")).strip()
        aliases_raw = str(row.get("Aliases", "")).strip()
        aliases = [a.strip().lower() for a in aliases_raw.split("|") if a.strip()] if aliases_raw else []
        
        if skill:
            skills_list.append({
                "Category": cat,
                "Skill": skill,
                "Aliases": aliases
            })
            
    _SKILLS_CACHE = skills_list
    return _SKILLS_CACHE

def extract_skills(text: str) -> List[str]:
    """Extract flat unique skills list with exact boundary and alias matching."""
    res = extract_skills_categorized(text)
    flat_skills = []
    for cat_skills in res.values():
        flat_skills.extend(cat_skills)
    return list(dict.fromkeys(flat_skills))

def extract_skills_categorized(text: str) -> Dict[str, List[str]]:
    """Extract skills categorized by domain (e.g. Programming, Databases, Cloud)."""
    skills_db = load_skills_db()
    categorized: Dict[str, List[str]] = {}
    text_lower = text.lower()

    for item in skills_db:
        cat = item["Category"]
        skill = item["Skill"]
        aliases = item["Aliases"]
        
        # Build search terms: main skill name + all aliases
        search_terms = [skill.lower()] + aliases
        found = False
        
        for term in search_terms:
            # Escape regex special chars in term (e.g., C++, Next.js, .NET)
            pattern = r'(?<![a-zA-Z0-9_])' + re.escape(term) + r'(?![a-zA-Z0-9_])'
            if re.search(pattern, text_lower):
                found = True
                break
                
        if found:
            if cat not in categorized:
                categorized[cat] = []
            if skill not in categorized[cat]:
                categorized[cat].append(skill)

    return categorized