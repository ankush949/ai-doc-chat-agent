from openai import APIConnectionError, OpenAI
import json
import logging

from app.config import settings
from app.models.chat import RetrievedChunk
from app.services.document_service import DocumentService
from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService


class Colors:
    BLUE = '\033[94m'    # Query to Qdrant
    GREEN = '\033[92m'   # Data from Qdrant
    YELLOW = '\033[93m'  # Data to UI
    END = '\033[0m'


SYSTEM_PROMPT = """You are a document assistant. Answer questions only using the provided document context and the retrieved document chunks.
If the answer cannot be found in the uploaded documents, say that you could not find it.
Consider the recent conversation history when it is relevant to the current question.
Do not invent facts or use knowledge that is not present in the given text.
Keep answers clear, concise, and factual.
Mention source filenames when helpful and avoid speculation."""

QUESTION_SUGGESTION_PROMPT = """You create useful starter questions for a document chat app.
Use only the supplied document text.
Suggest questions that a user can ask to understand the latest uploaded document.
Return only a JSON array of strings. Do not include markdown or explanations."""


class RAGService:
    def __init__(self) -> None:
        self.client = OpenAI(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key,
        )
        self.embedding_service = EmbeddingService()
        self.vector_service = VectorService()
        self.document_service = DocumentService()

    def answer_query(
        self,
        query: str,
        document_ids: list[str] | None = None,
        history: list[dict] | None = None,
        top_k: int | None = None,
    ) -> dict:
        logging.info(
            f"Starting answer_query: query='{query}', document_ids={document_ids}, history_length={len(history) if history else 0}, top_k={top_k}"
        )
        documents = self.document_service.get_document_map()
        if not documents:
            logging.warning("No documents uploaded")
            raise ValueError("No documents have been uploaded yet.")

        if document_ids:
            missing = [document_id for document_id in document_ids if document_id not in documents]
            if missing:
                logging.warning(f"Unknown document ids: {missing}")
                raise ValueError(f"Unknown document ids: {', '.join(missing)}")

        query_embedding = self.embedding_service.embed_query(query)
        logging.info(f"Generated embedding for query, length: {len(query_embedding)}")
        matches = self.vector_service.search(
            query_embedding=query_embedding,
            documents_by_id=documents,
            document_ids=document_ids,
            top_k=top_k,
        )
        logging.info(f"Vector search returned {len(matches)} matches")
        if not matches:
            logging.info("No matches found, returning default response")
            return {
                "answer": "I could not find anything relevant in the uploaded documents.",
                "sources": [],
            }

        answer = self._generate_answer(query, matches, history)
        logging.info(f"Generated answer: {answer[:100]}...")
        result = {
            "answer": answer,
            "sources": [self._serialize_source(match) for match in matches],
        }
        logging.info(f"{Colors.YELLOW}Sending to UI: answer length {len(answer)}, {len(result['sources'])} sources{Colors.END}")
        return result

    def suggest_questions(self, document_id: str | None = None, count: int = 5) -> dict:
        document = None
        if document_id:
            documents = self.document_service.get_document_map()
            document = documents.get(document_id)
            if document is None:
                raise ValueError("Document not found.")
        else:
            document = self.document_service.get_latest_document()

        if document is None:
            raise ValueError("No documents have been uploaded yet.")

        text = self.document_service.get_extracted_text(document.id).strip()
        if not text:
            raise ValueError("The latest document has no extracted text to suggest questions from.")

        questions = self._generate_question_suggestions(
            filename=document.filename,
            text=text,
            count=count,
        )
        return {
            "document": document.model_dump(mode="json"),
            "questions": questions,
        }

    def _generate_answer(self, query: str, matches: list[RetrievedChunk], history: list[dict] | None = None) -> str:
        logging.info(f"Generating answer for query: '{query}' with {len(matches)} matches")
        context_parts = []
        for index, match in enumerate(matches, start=1):
            context_parts.append(
                f"[Source {index}] File: {match.filename}\n"
                f"Score: {match.score:.4f}\n"
                f"Content: {match.text}"
            )

        try:
            logging.info(f"Sending request to LLM: {settings.chat_model}")
            request_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            if history:
                for item in history:
                    if item.get("role") in {"user", "assistant"} and item.get("content"):
                        request_messages.append({"role": item["role"], "content": item["content"]})
            request_messages.append(
                {
                    "role": "user",
                    "content": f"Question: {query}\n\nDocument context:\n\n" + "\n\n".join(context_parts),
                }
            )
            response = self.client.chat.completions.create(
                model=settings.chat_model,
                messages=request_messages,
            )
            message = response.choices[0].message.content
            logging.info(f"LLM response received, length: {len(message) if message else 0}")
        except APIConnectionError as exc:
            logging.error(f"API connection error: {exc}")
            raise RuntimeError(
                "LM Studio is not reachable at "
                f"{settings.llm_base_url}. Start the local server and load your chat model."
            ) from exc
        if isinstance(message, list):
            return "".join(
                part.text for part in message if getattr(part, "type", None) == "text"
            ).strip()
        return (message or "").strip()

    def _generate_question_suggestions(self, filename: str, text: str, count: int) -> list[str]:
        trimmed_text = text[:6000]
        try:
            logging.info(f"Generating suggested questions for latest document: {filename}")
            response = self.client.chat.completions.create(
                model=settings.chat_model,
                messages=[
                    {"role": "system", "content": QUESTION_SUGGESTION_PROMPT},
                    {
                        "role": "user",
                        "content": (
                            f"Filename: {filename}\n"
                            f"Number of questions: {count}\n\n"
                            f"Document text:\n{trimmed_text}"
                        ),
                    },
                ],
            )
            message = response.choices[0].message.content
        except APIConnectionError as exc:
            logging.error(f"API connection error while generating suggestions: {exc}")
            raise RuntimeError(
                "LM Studio is not reachable at "
                f"{settings.llm_base_url}. Start the local server and load your chat model."
            ) from exc

        if isinstance(message, list):
            raw_text = "".join(
                part.text for part in message if getattr(part, "type", None) == "text"
            ).strip()
        else:
            raw_text = (message or "").strip()

        questions = self._parse_question_suggestions(raw_text)
        return questions[:count]

    @staticmethod
    def _parse_question_suggestions(raw_text: str) -> list[str]:
        candidate_text = raw_text
        start = raw_text.find("[")
        end = raw_text.rfind("]")
        if start != -1 and end != -1 and end > start:
            candidate_text = raw_text[start : end + 1]

        try:
            parsed = json.loads(candidate_text)
        except json.JSONDecodeError:
            parsed = None

        if isinstance(parsed, list):
            questions = [item.strip() for item in parsed if isinstance(item, str)]
        else:
            questions = []
            for line in raw_text.splitlines():
                question = line.strip().lstrip("-*0123456789. ")
                if question:
                    questions.append(question)

        normalized = []
        for question in questions:
            if not question:
                continue
            normalized.append(question if question.endswith("?") else f"{question}?")
        return normalized

    @staticmethod
    def _serialize_source(match: RetrievedChunk) -> dict:
        return {
            "chunk_id": match.chunk_id,
            "document_id": match.document_id,
            "filename": match.filename,
            "score": round(match.score, 4),
            "chunk_index": match.metadata.get("chunk_index"),
            "text_preview": match.text[:240],
        }
