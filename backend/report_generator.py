from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO


def generate_pdf_report(candidate_name, ats_score, skills, missing_skills, job_match_score, recommendation):
    buffer = BytesIO()

    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "AI Resume Analyzer Report")

    y -= 40
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, y, f"Candidate / Resume: {candidate_name}")

    y -= 30
    pdf.drawString(50, y, f"ATS Score: {ats_score}%")

    y -= 30
    pdf.drawString(50, y, f"Job Match Score: {job_match_score}%")

    y -= 30
    pdf.drawString(50, y, f"Total Skills Found: {len(skills)}")

    y -= 30
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Skills Found:")

    y -= 20
    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y, ", ".join(skills)[:100])

    y -= 40
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Missing Skills:")

    y -= 20
    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y, ", ".join(missing_skills) if missing_skills else "No missing skills")

    y -= 40
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Final Recommendation:")

    y -= 20
    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y, recommendation)

    pdf.save()
    buffer.seek(0)

    return buffer