from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
import logging

from app.services.db_service import MongoDBService
from app.services.rag_service import RAGService


class ChatRequest(BaseModel):
    query: str = Field(min_length=3)
    document_ids: list[str] | None = None
    history: list[dict] | None = None
    session_id: str | None = None
    top_k: int | None = Field(default=None, ge=1, le=10)


class QuestionSuggestionRequest(BaseModel):
    document_id: str | None = None
    count: int = Field(default=5, ge=1, le=8)


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("")
def chat_with_documents(payload: ChatRequest) -> dict:
    logging.info(
        f"Chat request: query='{payload.query}', document_ids={payload.document_ids}, "
        f"session_id={payload.session_id}, top_k={payload.top_k}"
    )
    service = RAGService()
    db_service = None
    stored_history: list[dict] = []
    if payload.session_id:
        try:
            db_service = MongoDBService()
            stored_history = db_service.get_history(payload.session_id)
        except Exception as exc:
            logging.error(f"MongoDB connection failed: {exc}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MongoDB is not available. Start the local Mongo container and try again.",
            ) from exc

    prompt_history = payload.history if payload.history is not None else stored_history

    try:
        result = service.answer_query(
            query=payload.query,
            document_ids=payload.document_ids,
            history=prompt_history,
            top_k=payload.top_k,
        )
        logging.info(f"Chat response: {len(result.get('sources', []))} sources returned")
    except ValueError as exc:
        logging.error(f"Chat error (ValueError): {exc}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except RuntimeError as exc:
        logging.error(f"Chat error (RuntimeError): {exc}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc

    if payload.session_id and db_service is not None:
        full_history = stored_history + [
            {"role": "user", "content": payload.query},
            {"role": "assistant", "content": result.get("answer", "")},
        ]
        db_service.save_history(payload.session_id, full_history)

    return result


@router.post("/suggestions")
def suggest_questions(payload: QuestionSuggestionRequest) -> dict:
    service = RAGService()
    try:
        return service.suggest_questions(
            document_id=payload.document_id,
            count=payload.count,
        )
    except ValueError as exc:
        logging.error(f"Suggestion error (ValueError): {exc}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except RuntimeError as exc:
        logging.error(f"Suggestion error (RuntimeError): {exc}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc


@router.get("/history/{session_id}")
def get_chat_history(session_id: str) -> dict:
    try:
        db_service = MongoDBService()
        return {"messages": db_service.get_history(session_id)}
    except Exception as exc:
        logging.error(f"MongoDB history fetch failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="MongoDB is not available. Start the local Mongo container and try again.",
        ) from exc


@router.delete("/history/{session_id}")
def delete_chat_history(session_id: str) -> dict:
    try:
        db_service = MongoDBService()
        db_service.clear_history(session_id)
        return {"message": "Chat history cleared."}
    except Exception as exc:
        logging.error(f"MongoDB history delete failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="MongoDB is not available. Start the local Mongo container and try again.",
        ) from exc
