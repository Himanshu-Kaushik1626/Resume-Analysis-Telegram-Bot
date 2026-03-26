import docx
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def generate_executive(path: str):
    doc = docx.Document()
    
    name = doc.add_heading("JANE DOE", 0)
    name.alignment = WD_ALIGN_PARAGRAPH.LEFT
    name_run = name.runs[0]
    name_run.font.color.rgb = RGBColor(0, 0, 0) # Black instead of default blue
    name_run.bold = True
    
    contact = doc.add_paragraph("jane.doe@example.com | (555) 123-4567 | linkedin.com/in/janedoe | New York, NY")
    contact.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    # Rule line (fake it with underscores or paragraph border)
    doc.add_paragraph("_" * 70)
    
    # Summary
    summary_heading = doc.add_heading("EXECUTIVE SUMMARY", level=1)
    summary_heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    doc.add_paragraph("Visionary leader with 10+ years of experience driving operational excellence, spearheading digital transformations, and managing cross-functional teams to exceed revenue targets. Adept at steering corporate strategy and fostering strategic partnerships.")
    
    # Experience
    exp_heading = doc.add_heading("PROFESSIONAL EXPERIENCE", level=1)
    exp_heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    
    h2 = doc.add_heading("Vice President of Engineering", level=2)
    h2.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    doc.add_paragraph("Global Enterprise Inc. | 2018 - Present").runs[0].italic = True
    
    doc.add_paragraph("• Directed a global engineering organization of 150+ personnel.", style='List Bullet')
    doc.add_paragraph("• Oversaw the successful launch of 3 flagship enterprise SaaS products, generating $20M+ in recurring revenue.", style='List Bullet')
    doc.add_paragraph("• Reduced operational costs by 15% through strategic vendor negotiations and cloud infrastructure optimization.", style='List Bullet')
    
    # Education
    edu_heading = doc.add_heading("EDUCATION", level=1)
    edu_heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    doc.add_paragraph("Master of Business Administration (MBA)\nElite Business School | 2018")
    doc.add_paragraph("Bachelor of Science in Engineering\nState University | 2014")
    
    # Core Competencies
    skills_heading = doc.add_heading("CORE COMPETENCIES", level=1)
    skills_heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)
    doc.add_paragraph("Strategic Planning • P&L Management • Organizational Leadership • Agile & Lean Methodologies • Digital Transformation")
    
    doc.save(path)
