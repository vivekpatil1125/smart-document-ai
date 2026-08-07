import fitz  # PyMuPDF
import re

class PDFService:
    @staticmethod
    def extract_text(pdf_path: str) -> str:
        """Extract and clean text from a PDF file using PyMuPDF."""
        doc = fitz.open(pdf_path)
        full_text = []
        
        for page in doc:
            text = page.get_text()
            # Remove boilerplate page numbers and repetitive spacing
            text = re.sub(r'Page \d+ of \d+', '', text, flags=re.IGNORECASE)
            text = re.sub(r'\n\s*\n', '\n', text)
            full_text.append(text)
            
        return "\n".join(full_text).strip()