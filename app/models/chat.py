from typing import Any

from pydantic import BaseModel, Field


class RetrievedChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    score: float
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)
