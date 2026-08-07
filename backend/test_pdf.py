from app.services.pdf_service import PDFService

text = PDFService.extract_text("sample.pdf")

print(text[:1000])