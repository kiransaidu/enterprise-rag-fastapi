from fastapi import APIRouter, UploadFile, File
import shutil

from app.services.rag_service import process_pdf

from app.services.rag_service import ask_question

router = APIRouter()


@router.post("/upload-pdf")
def upload_pdf(file: UploadFile = File(...)):

    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = process_pdf(file_path)

    return result

@router.get("/ask")
def ask(query: str):

    answer = ask_question(query)

    return {
        "question": query,
        "answer": answer
    }