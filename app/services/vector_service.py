import logging

from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import UnexpectedResponse

from app.config import settings
from app.models.chat import RetrievedChunk
from app.models.document import DocumentChunk, DocumentRecord

logger = logging.getLogger(__name__)


class Colors:
    BLUE = '\033[94m'    # Query to Qdrant
    GREEN = '\033[92m'   # Data from Qdrant
    YELLOW = '\033[93m'  # Data to UI
    END = '\033[0m'


class VectorService:
    def __init__(self) -> None:
        self.collection_name = settings.qdrant_collection
        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key or None,
            check_compatibility=False,
        )

    def add_chunks(self, chunks: list[DocumentChunk]) -> None:
        if not chunks:
            return

        self._ensure_collection(vector_size=len(chunks[0].embedding))
        points = [
            models.PointStruct(
                id=chunk.id,
                vector=chunk.embedding,
                payload={
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.text,
                    **chunk.metadata,
                },
            )
            for chunk in chunks
        ]
        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True,
        )

    def remove_document(self, document_id: str) -> None:
        if not self._collection_exists():
            return

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(value=document_id),
                        )
                    ]
                )
            ),
            wait=True,
        )

    def search(
        self,
        query_embedding: list[float],
        documents_by_id: dict[str, DocumentRecord],
        document_ids: list[str] | None = None,
        top_k: int | None = None,
    ) -> list[RetrievedChunk]:
        top_k = top_k or settings.top_k_chunks
        logger.info(f"Vector search: top_k={top_k}, document_ids={document_ids}")
        if not self._collection_exists():
            logger.warning("Collection does not exist")
            return []

        query_filter = self._build_document_filter(document_ids)
        logger.info(f"{Colors.BLUE}Qdrant query: vector length {len(query_embedding)}, filter={query_filter}{Colors.END}")
        result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=top_k,
            with_payload=True,
            query_filter=query_filter,
        )
        logger.info(f"{Colors.GREEN}Qdrant returned {len(result)} points{Colors.END}")

        matches: list[RetrievedChunk] = []
        for point in result:
            payload = point.payload or {}
            document_id = str(payload.get("document_id", ""))
            document = documents_by_id.get(document_id)
            if document is None:
                continue

            metadata = {key: value for key, value in payload.items() if key not in {"text", "document_id"}}
            matches.append(
                RetrievedChunk(
                    chunk_id=str(point.id),
                    document_id=document_id,
                    filename=document.filename,
                    score=float(point.score),
                    text=str(payload.get("text", "")),
                    metadata=metadata,
                )
            )
        logger.info(f"{Colors.YELLOW}Returning {len(matches)} matches to UI{Colors.END}")
        return matches

    def _ensure_collection(self, vector_size: int) -> None:
        if self._collection_exists():
            return

        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE,
            ),
        )

    def _collection_exists(self) -> bool:
        try:
            self.client.get_collection(self.collection_name)
            return True
        except UnexpectedResponse as exc:
            if getattr(exc, "status_code", None) == 404:
                return False
            raise RuntimeError("Could not reach Qdrant. Check your Docker container and QDRANT_URL.") from exc
        except Exception as exc:
            raise RuntimeError("Could not reach Qdrant. Check your Docker container and QDRANT_URL.") from exc

    @staticmethod
    def _build_document_filter(document_ids: list[str] | None) -> models.Filter | None:
        if not document_ids:
            return None

        return models.Filter(
            should=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(value=document_id),
                )
                for document_id in document_ids
            ]
        )
