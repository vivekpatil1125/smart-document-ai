from pathlib import Path
import shutil

from fastapi import APIRouter, UploadFile, File

from app.services.pdf_service import PDFService
from app.services.classifier_service import classifier_service

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = PDFService.extract_text(str(file_path))

    result = classifier_service.classify(text)

    return {
        "filename": file.filename,
        "text_length": len(text),
        **result
    }