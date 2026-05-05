from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "AI Document Chat"
    app_env: str = "development"
    llm_base_url: str = "http://localhost:1234/v1"
    llm_api_key: str = "lm-studio"
    chat_model: str = "local-chat-model"
    embedding_model: str = "local-embedding-model"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    qdrant_collection: str = "document_chunks"
    top_k_chunks: int = 4
    chunk_size: int = 800
    chunk_overlap: int = 120

    mongo_uri: str = "mongodb://root:example@localhost:27017"
    mongo_db: str = "ai_document_chat"
    mongo_history_collection: str = "chat_sessions"
    delete_documents_token: str = ""

    data_dir: Path = BASE_DIR / "data"
    uploads_dir: Path = data_dir / "uploads"
    extracted_dir: Path = data_dir / "extracted"
    metadata_path: Path = data_dir / "documents.json"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

for directory in (settings.data_dir, settings.uploads_dir, settings.extracted_dir):
    directory.mkdir(parents=True, exist_ok=True)
