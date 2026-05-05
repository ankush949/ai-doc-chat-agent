from secrets import compare_digest

from fastapi import APIRouter, Header, HTTPException, status

from app.config import settings
from app.services.document_service import DocumentService


router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("")
def list_documents() -> dict:
    service = DocumentService()
    documents = service.list_documents()
    return {"documents": [document.model_dump(mode="json") for document in documents]}


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
def delete_document(
    document_id: str,
    x_delete_token: str | None = Header(default=None),
) -> dict:
    if not settings.delete_documents_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Document deletion is not configured. Set DELETE_DOCUMENTS_TOKEN on the backend.",
        )
    if not x_delete_token or not compare_digest(x_delete_token, settings.delete_documents_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid document delete password.",
        )

    service = DocumentService()
    deleted = service.delete_document(document_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    return {"message": "Document deleted successfully.", "document_id": document_id}
