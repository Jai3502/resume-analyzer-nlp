import re
from typing import Dict, Optional

def extract_email(text: str) -> Optional[str]:
    """Extract candidate email address."""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    match = re.search(email_pattern, text)
    return match.group(0) if match else None

def extract_phone(text: str) -> Optional[str]:
    """Extract candidate phone number."""
    phone_pattern = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}'
    matches = re.finditer(phone_pattern, text)
    for match in matches:
        digits = re.sub(r'\D', '', match.group(0))
        if 10 <= len(digits) <= 13:
            return match.group(0).strip()
    return None

def extract_linkedin(text: str) -> Optional[str]:
    """Extract LinkedIn profile link or username."""
    pattern = r'(https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?|linkedin\.com/in/[a-zA-Z0-9_-]+)'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(0) if match else None

def extract_github(text: str) -> Optional[str]:
    """Extract GitHub profile link or username."""
    pattern = r'(https?://(?:www\.)?github\.com/[a-zA-Z0-9_-]+/?|github\.com/[a-zA-Z0-9_-]+)'
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(0) if match else None

def extract_name(text: str) -> str:
    """Extract candidate name from upper text section using line heuristic."""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if not lines:
        return "Unknown Candidate"
    
    # Check top 3 non-empty lines for probable name
    for line in lines[:3]:
        # Filter out emails, URLs, or long sentences
        if '@' in line or 'http' in line or len(line.split()) > 4:
            continue
        cleaned = re.sub(r'[^a-zA-Z\s]', '', line).strip()
        if cleaned and 2 <= len(cleaned.split()) <= 4:
            return cleaned.title()
            
    return lines[0][:30].title()

def extract_contact_info(text: str) -> Dict[str, Optional[str]]:
    """Extract complete contact profile from resume text."""
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "linkedin": extract_linkedin(text),
        "github": extract_github(text)
    }
