from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.services.document_service import DocumentService


router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)) -> dict:
    service = DocumentService()
    try:
        document = await service.save_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return {
        "message": "Document uploaded and indexed successfully.",
        "document": document.model_dump(mode="json"),
    }
