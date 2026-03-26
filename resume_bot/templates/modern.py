import docx
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def generate_modern(path: str):
    doc = docx.Document()
    
    # Header: Name and Contact
    name = doc.add_heading("Jane Doe", 0)
    name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = name.runs[0]
    name_run.font.color.rgb = RGBColor(0, 51, 102) # Blue accent
    
    contact = doc.add_paragraph("jane.doe@example.com | (555) 123-4567 | linkedin.com/in/janedoe | github.com/janedoe")
    contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph() # spacing
    
    # Summary
    summary_heading = doc.add_heading("Professional Summary", level=1)
    summary_heading.runs[0].font.color.rgb = RGBColor(0, 51, 102)
    doc.add_paragraph("Results-driven software engineer with over 5 years of experience in developing scalable web applications and enhancing user experiences. Proven ability to lead and collaborate in cross-functional teams.")
    
    # Experience
    exp_heading = doc.add_heading("Professional Experience", level=1)
    exp_heading.runs[0].font.color.rgb = RGBColor(0, 51, 102)
    
    job1 = doc.add_heading("Senior Software Engineer", level=2)
    tech_corp = doc.add_paragraph("Tech Corp | Jan 2020 - Present")
    tech_corp.runs[0].italic = True
    
    bullets = [
        "Led the migration of a legacy monolithic application to microservices.",
        "Improved API response times by 40% through query optimization.",
        "Mentored junior developers and instituted code review best practices."
    ]
    for b in bullets:
        doc.add_paragraph(b, style='List Bullet')
        
    # Education
    edu_heading = doc.add_heading("Education", level=1)
    edu_heading.runs[0].font.color.rgb = RGBColor(0, 51, 102)
    doc.add_heading("B.S. in Computer Science", level=2)
    doc.add_paragraph("University of Technology | 2016 - 2020")
    
    # Skills
    skills_heading = doc.add_heading("Skills & Certifications", level=1)
    skills_heading.runs[0].font.color.rgb = RGBColor(0, 51, 102)
    doc.add_paragraph("Languages: Python, JavaScript, SQL, C++\nFrameworks: Django, React, FastAPI, Node.js\nTools: Git, Docker, AWS, Kubernetes")
    
    doc.save(path)
