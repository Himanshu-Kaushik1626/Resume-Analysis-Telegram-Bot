import fitz  # PyMuPDF
import docx
import os
import logging

logger = logging.getLogger(__name__)

def extract_text(file_path: str) -> str:
    """
    Extracts text from PDF, DOCX, or TXT files.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    try:
        if ext == ".pdf":
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        elif ext == ".docx":
            doc = docx.Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
        elif ext == ".txt":
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
        else:
            raise ValueError(f"Unsupported file format: {ext}")
            
    except Exception as e:
        logger.error(f"Error parsing file {file_path}: {e}")
        raise ValueError(f"Failed to parse {ext} file: {e}")
        
    # Strip excessive whitespace
    clean_text = " ".join(text.split())
    return clean_text
