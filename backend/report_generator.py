from io import BytesIO
from typing import List, Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_report(
    candidate_name: str,
    skills: List[str],
    ats_score: float = 75.0,
    missing_skills: Optional[List[str]] = None,
    job_match_score: float = 70.0,
    recommendation: str = "Good Resume"
) -> BytesIO:
    """Generate a clean, professional ATS Resume Analysis Report in PDF format."""
    buffer = BytesIO()
    
    if missing_skills is None:
        missing_skills = []
        
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header Color Banner
    pdf.setFillColor(colors.HexColor("#1F2937"))
    pdf.rect(0, height - 80, width, 80, fill=1, stroke=0)

    # Title
    pdf.setFillColor(colors.white)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(40, height - 45, "AI RESUME ANALYZER REPORT")
    pdf.setFont("Helvetica", 10)
    pdf.drawString(40, height - 65, "Enterprise Candidate Evaluation & ATS Diagnostics")

    y = height - 110

    # Candidate Profile Section
    pdf.setFillColor(colors.HexColor("#111827"))
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, "Candidate Details")
    
    pdf.setStrokeColor(colors.HexColor("#3B82F6"))
    pdf.setLineWidth(1)
    pdf.line(40, y - 5, width - 40, y - 5)

    y -= 30
    pdf.setFont("Helvetica", 11)
    pdf.drawString(40, y, f"Candidate / File Name: {candidate_name}")

    y -= 25
    pdf.drawString(40, y, f"Overall ATS Score: {ats_score}%")
    pdf.drawString(250, y, f"Job Match Score: {job_match_score}%")

    y -= 40
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, "Executive Evaluation & Recommendation")
    pdf.line(40, y - 5, width - 40, y - 5)

    y -= 25
    pdf.setFont("Helvetica", 11)
    pdf.drawString(40, y, f"Status: {recommendation}")

    y -= 40
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, f"Extracted Skills ({len(skills)})")
    pdf.line(40, y - 5, width - 40, y - 5)

    y -= 25
    pdf.setFont("Helvetica", 10)
    skills_str = ", ".join(skills) if skills else "No skills extracted"
    
    # Wrap text cleanly across multiple lines
    max_char_per_line = 85
    for i in range(0, len(skills_str), max_char_per_line):
        line = skills_str[i:i+max_char_per_line]
        pdf.drawString(40, y, line)
        y -= 15
        if y < 100:
            pdf.showPage()
            y = height - 50

    y -= 20
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, "Missing / Recommended Skills")
    pdf.line(40, y - 5, width - 40, y - 5)

    y -= 25
    pdf.setFont("Helvetica", 10)
    missing_str = ", ".join(missing_skills) if missing_skills else "None - Complete Skill Coverage!"
    for i in range(0, len(missing_str), max_char_per_line):
        line = missing_str[i:i+max_char_per_line]
        pdf.drawString(40, y, line)
        y -= 15

    # Footer
    pdf.setFont("Helvetica-Oblique", 9)
    pdf.setFillColor(colors.HexColor("#6B7280"))
    pdf.drawString(40, 30, "Generated automatically by AI Resume Analyzer System • Confidential")

    pdf.save()
    buffer.seek(0)
    return buffer