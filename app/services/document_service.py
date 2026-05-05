import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.config import settings
from app.models.document import DocumentChunk, DocumentRecord
from app.services.chunk_service import ChunkService
from app.services.embedding_service import EmbeddingService
from app.services.parser_service import ParserService
from app.services.vector_service import VectorService
from app.utils.file_utils import sanitize_filename


class DocumentService:
    def __init__(self) -> None:
        self.parser_service = ParserService()
        self.chunk_service = ChunkService()
        self.vector_service = VectorService()

    async def save_upload(self, file: UploadFile) -> DocumentRecord:
        if not file.filename:
            raise ValueError("Uploaded file must have a filename.")

        suffix = Path(file.filename).suffix.lower()
        if suffix not in self.parser_service.supported_extensions:
            supported = ", ".join(sorted(self.parser_service.supported_extensions))
            raise ValueError(f"Unsupported file type. Use one of: {supported}")

        document_id = str(uuid4())
        safe_name = sanitize_filename(file.filename)
        stored_filename = f"{document_id}_{safe_name}"
        upload_path = settings.uploads_dir / stored_filename

        contents = await file.read()
        upload_path.write_bytes(contents)

        text, parser_metadata = self.parser_service.parse(upload_path)
        extracted_path = settings.extracted_dir / f"{document_id}.txt"
        extracted_path.write_text(text, encoding="utf-8")

        chunk_texts = self.chunk_service.split_text(text)
        embedding_service = EmbeddingService()
        embeddings = embedding_service.embed_texts(chunk_texts)

        chunks = [
            DocumentChunk(
                id=str(uuid4()),
                document_id=document_id,
                chunk_index=index,
                text=chunk_text,
                metadata={"source": safe_name, "chunk_index": index},
                embedding=embedding,
            )
            for index, (chunk_text, embedding) in enumerate(zip(chunk_texts, embeddings))
        ]
        self.vector_service.add_chunks(chunks)

        document = DocumentRecord(
            id=document_id,
            filename=safe_name,
            stored_filename=stored_filename,
            file_type=suffix.lstrip("."),
            uploaded_at=datetime.now(timezone.utc),
            chunk_count=len(chunks),
            metadata=parser_metadata,
        )
        documents = self._load_documents()
        documents.append(document)
        self._save_documents(documents)
        return document

    def list_documents(self) -> list[DocumentRecord]:
        return self._load_documents()

    def get_latest_document(self) -> DocumentRecord | None:
        documents = self._load_documents()
        if not documents:
            return None
        return max(documents, key=lambda document: document.uploaded_at)

    def get_extracted_text(self, document_id: str) -> str:
        extracted_path = settings.extracted_dir / f"{document_id}.txt"
        if not extracted_path.exists():
            raise ValueError("Extracted document text was not found.")
        return extracted_path.read_text(encoding="utf-8")

    def get_document_map(self) -> dict[str, DocumentRecord]:
        return {document.id: document for document in self._load_documents()}

    def delete_document(self, document_id: str) -> bool:
        documents = self._load_documents()
        matching = next((document for document in documents if document.id == document_id), None)
        if matching is None:
            return False

        remaining = [document for document in documents if document.id != document_id]
        self._save_documents(remaining)
        self.vector_service.remove_document(document_id)

        upload_path = settings.uploads_dir / matching.stored_filename
        extracted_path = settings.extracted_dir / f"{document_id}.txt"
        for path in (upload_path, extracted_path):
            if path.exists():
                path.unlink()
        return True

    def _load_documents(self) -> list[DocumentRecord]:
        if not settings.metadata_path.exists():
            settings.metadata_path.write_text("[]", encoding="utf-8")
            return []

        raw = json.loads(settings.metadata_path.read_text(encoding="utf-8"))
        return [DocumentRecord.model_validate(item) for item in raw]

    def _save_documents(self, documents: list[DocumentRecord]) -> None:
        payload = [document.model_dump(mode="json") for document in documents]
        settings.metadata_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
