from openai import OpenAI
from openai import APIConnectionError

from app.config import settings


class EmbeddingService:
    def __init__(self) -> None:
        self.client = OpenAI(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key,
        )

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        try:
            response = self.client.embeddings.create(model=settings.embedding_model, input=texts)
        except APIConnectionError as exc:
            raise RuntimeError(
                "LM Studio is not reachable at "
                f"{settings.llm_base_url}. Start the local server and load your embedding model."
            ) from exc
        return [item.embedding for item in response.data]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
