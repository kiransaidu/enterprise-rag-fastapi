from fastapi import APIRouter, UploadFile, File
import shutil

from app.services.rag_service import process_pdf

from app.services.rag_service import ask_question

from fastapi import Depends

from app.dependencies.auth_dependency import get_current_user

router = APIRouter()


@router.post("/upload-pdf")
def upload_pdf(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user)
):

    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = process_pdf(file_path)

    return result


@router.get("/ask")
def ask(
    query: str,
    current_user = Depends(get_current_user)
):

    answer = ask_question(query)

    return {
        "question": query,
        "answer": answer
    }