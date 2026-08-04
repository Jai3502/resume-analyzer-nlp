import re
from typing import Dict, List, Union

def extract_experience(text: str) -> List[str]:
    """Extract raw year experience mentions (e.g. '5+ years')."""
    pattern = r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of\s+experience)?'
    matches = re.findall(pattern, text, re.IGNORECASE)
    return matches

def extract_experience_years(text: str) -> float:
    """Calculate estimated total years of experience."""
    raw_matches = extract_experience(text)
    if raw_matches:
        years = [float(m) for m in raw_matches if float(m) < 40]
        if years:
            return max(years)
            
    # Fallback date range scanning (e.g. 2018 - 2023 or Jan 2019 - Present)
    year_ranges = re.findall(r'\b(20\d{2}|19\d{2})\s*(?:-|to|until)\s*(20\d{2}|19\d{2}|present|current)\b', text, re.IGNORECASE)
    total_years = 0.0
    for start_str, end_str in year_ranges:
        start_year = int(start_str)
        end_year = 2026 if end_str.lower() in ['present', 'current'] else int(end_str)
        if end_year >= start_year:
            total_years += (end_year - start_year)
            
    return round(min(total_years, 35.0), 1)

def get_seniority_level(years: float) -> str:
    """Categorize experience level based on total years."""
    if years < 2:
        return "Entry-Level / Junior (0-2 Yrs)"
    elif years < 5:
        return "Mid-Level (2-5 Yrs)"
    elif years < 8:
        return "Senior (5-8 Yrs)"
    else:
        return "Lead / Executive (8+ Yrs)"

def extract_experience_details(text: str) -> Dict[str, Union[float, str, List[str]]]:
    """Return comprehensive experience report."""
    years = extract_experience_years(text)
    seniority = get_seniority_level(years)
    raw_mentions = extract_experience(text)
    
    return {
        "total_years": years,
        "seniority_level": seniority,
        "raw_mentions": raw_mentions
    }