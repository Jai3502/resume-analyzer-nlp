import pandas as pd
import os

# CSV file path
csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "skills.csv")

# Read CSV
skills_db = pd.read_csv(csv_path)

# Remove extra spaces from column names
skills_db.columns = skills_db.columns.str.strip()

# Get first column (works regardless of column name)
skills = (
    skills_db.iloc[:, 0]
    .dropna()
    .astype(str)
    .str.strip()
    .str.lower()
    .tolist()
)


def extract_skills(text):
    """
    Extract matching skills from resume text.
    """

    if not text:
        return []

    text = text.lower()

    found_skills = []

    for skill in skills:
        if skill in text:
            found_skills.append(skill)

    return sorted(list(set(found_skills)))