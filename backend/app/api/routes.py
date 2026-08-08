from pathlib import Path
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.services.pdf_service import PDFService
from app.services.classifier_service import classifier_service
from app.services.rag_service import RAGService  # Make sure this service is created

router = APIRouter()
rag_service = RAGService()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

class QueryRequest(BaseModel):
    filename: str
    question: str

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 1. Extract text
    text = PDFService.extract_text(str(file_path))

    # 2. Classify document
    result = classifier_service.classify(text)

    # 3. Index text chunks into Vector DB (ChromaDB) for RAG
    rag_service.index_document(file.filename, text)

    return {
        "filename": file.filename,
        "text_length": len(text),
        **result
    }

@router.post("/ask")
async def ask_question(payload: QueryRequest):
    """Ask natural language questions about an uploaded document via RAG + Gemini."""
    try:
        answer = rag_service.query_document(payload.filename, payload.question)
        return {
            "filename": payload.filename,
            "question": payload.question,
            "answer": answer
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))