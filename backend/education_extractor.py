import re
from typing import List, Dict, Union

DEGREE_PATTERNS = [
    (r'\b(ph\.?d|doctor of philosophy|doctorate)\b', 'Ph.D.'),
    (r'\b(m\.?tech|master of technology)\b', 'M.Tech'),
    (r'\b(m\.?s|master of science|m\.?sc)\b', 'M.S. / M.Sc'),
    (r'\b(m\.?c\.?a|master of computer applications)\b', 'MCA'),
    (r'\b(m\.?b\.?a|master of business administration)\b', 'MBA'),
    (r'\b(b\.?tech|bachelor of technology)\b', 'B.Tech'),
    (r'\b(b\.?e|bachelor of engineering)\b', 'B.E.'),
    (r'\b(b\.?s|bachelor of science|b\.?sc)\b', 'B.S. / B.Sc'),
    (r'\b(b\.?c\.?a|bachelor of computer applications)\b', 'BCA'),
    (r'\b(b\.?com|bachelor of commerce)\b', 'B.Com'),
    (r'\b(b\.?b\.?a|bachelor of business administration)\b', 'BBA'),
    (r'\b(b\.?a|bachelor of arts)\b', 'B.A.'),
    (r'\b(diploma|associate degree)\b', 'Diploma / Associate'),
]

FIELD_PATTERNS = [
    (r'\b(computer science|cs|it|information technology)\b', 'Computer Science / IT'),
    (r'\b(data science|data analytics)\b', 'Data Science'),
    (r'\b(artificial intelligence|machine learning|ai/ml)\b', 'Artificial Intelligence / ML'),
    (r'\b(software engineering)\b', 'Software Engineering'),
    (r'\b(electrical|electronics|ece|eee)\b', 'Electronics & Electrical'),
    (r'\b(mechanical engineering)\b', 'Mechanical Engineering'),
    (r'\b(business administration|finance|marketing)\b', 'Business / Finance'),
]

def extract_education(text: str) -> List[str]:
    """Extract education degree titles found in text."""
    found_degrees = []
    text_lower = text.lower()

    for pattern, name in DEGREE_PATTERNS:
        if re.search(pattern, text_lower):
            if name not in found_degrees:
                found_degrees.append(name)

    return found_degrees

def extract_education_details(text: str) -> Dict[str, Union[List[str], List[str], List[str]]]:
    """Extract structured education breakdown (Degrees, Fields of Study, GPA/Marks)."""
    degrees = extract_education(text)
    
    text_lower = text.lower()
    fields = []
    for pattern, name in FIELD_PATTERNS:
        if re.search(pattern, text_lower):
            if name not in fields:
                fields.append(name)
                
    gpa_matches = re.findall(r'\b(gpa|cgpa|score)[:\s]*([0-9]\.[0-9]{1,2}|10|[0-9]{2}%)\b', text_lower)
    gpa_list = [f"{m[0].upper()}: {m[1]}" for m in gpa_matches]

    return {
        "degrees": degrees,
        "fields": fields,
        "gpa": gpa_list
    }