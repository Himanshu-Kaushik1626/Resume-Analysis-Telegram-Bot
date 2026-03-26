import os
from templates.modern import generate_modern
from templates.minimal import generate_minimal
from templates.executive import generate_executive

def generate_all_templates(output_dir: str) -> list[str]:
    """
    Generates three resume templates as .docx files and returns their absolute paths.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    modern_path = os.path.join(output_dir, "Modern_Template.docx")
    minimal_path = os.path.join(output_dir, "Minimal_Template.docx")
    executive_path = os.path.join(output_dir, "Executive_Template.docx")
    
    generate_modern(modern_path)
    generate_minimal(minimal_path)
    generate_executive(executive_path)
    
    return [modern_path, minimal_path, executive_path]
