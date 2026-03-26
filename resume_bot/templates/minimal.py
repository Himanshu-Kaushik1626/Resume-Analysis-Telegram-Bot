import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def generate_minimal(path: str):
    doc = docx.Document()
    
    # Set document-wide font to a serif look (Times New Roman-like via style default if possible, but python-docx defaults are typically fine)
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(11)
    
    name = doc.add_paragraph("JANE DOE")
    name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name.runs[0].bold = True
    name.runs[0].font.size = Pt(16)
    
    contact = doc.add_paragraph("jane.doe@example.com | (555) 123-4567 | City, State")
    contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Summary
    doc.add_paragraph("SUMMARY").runs[0].bold = True
    doc.add_paragraph("Highly motivated professional with a strong background in technology. Known for attention to detail, strong work ethic, and ability to deliver high-quality results in fast-paced environments.")
    
    # Experience
    doc.add_paragraph()
    doc.add_paragraph("EXPERIENCE").runs[0].bold = True
    
    job = doc.add_paragraph("Software Developer - Tech Company Ltd. (2020 - Present)")
    job.runs[0].italic = True
    doc.add_paragraph("• Developed robust applications using Python and React.", style='List Bullet')
    doc.add_paragraph("• Streamlined deployment pipelines resulting in 20% faster release cycles.", style='List Bullet')
    doc.add_paragraph("• Collaborated with product managers to define feature specifications.", style='List Bullet')
    
    # Education
    doc.add_paragraph()
    doc.add_paragraph("EDUCATION").runs[0].bold = True
    doc.add_paragraph("Bachelor of Science in Information Systems - State University (2020)")
    
    # Skills
    doc.add_paragraph()
    doc.add_paragraph("SKILLS").runs[0].bold = True
    doc.add_paragraph("Python, Java, C#, SQL, React, Project Management, Agile/Scrum")

    doc.save(path)
