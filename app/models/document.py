from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    id: str
    document_id: str
    chunk_index: int
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    embedding: list[float] = Field(default_factory=list)


class DocumentRecord(BaseModel):
    id: str
    filename: str
    stored_filename: str
    file_type: str
    uploaded_at: datetime
    chunk_count: int = 0
    status: str = "processed"
    metadata: dict[str, Any] = Field(default_factory=dict)
