from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
import shutil
from pathlib import Path

from app.services.pdf_service import PDFService
from app.services.classifier_service import ClassifierService
from app.services.rag_service import RAGService

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

classifier_service = ClassifierService()
rag_service = RAGService()

class QueryRequest(BaseModel):
    filename: str
    question: str

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = PDFService.extract_text(str(file_path))
    result = classifier_service.classify(text)
    rag_service.index_document(file.filename, text)

    category = result.get("category") or result.get("predicted_category") or "Unknown"
    confidence = result.get("confidence", 0.0)

    return {
        "filename": file.filename,
        "text_length": len(text),
        "predicted_category": category,
        "confidence": confidence
    }

@router.post("/ask")
async def ask_question(payload: QueryRequest):
    try:
        answer = rag_service.query_document(payload.filename, payload.question)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))