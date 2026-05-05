from datetime import datetime
import logging

from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

from app.config import settings


class MongoDBService:
    def __init__(self) -> None:
        try:
            self.client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=5000)
            # Trigger server selection on init so startup failures are visible early.
            self.client.server_info()
        except ServerSelectionTimeoutError as exc:
            logging.error(f"Could not connect to MongoDB at {settings.mongo_uri}: {exc}")
            raise
        self.db = self.client[settings.mongo_db]
        self.collection = self.db[settings.mongo_history_collection]

    def get_history(self, session_id: str) -> list[dict]:
        if not session_id:
            return []
        document = self.collection.find_one({"session_id": session_id}, {"messages": 1})
        return document.get("messages", []) if document else []

    def save_history(self, session_id: str, messages: list[dict]) -> None:
        if not session_id:
            return
        self.collection.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "messages": messages,
                    "updated_at": datetime.utcnow(),
                },
                "$setOnInsert": {"created_at": datetime.utcnow()},
            },
            upsert=True,
        )

    def clear_history(self, session_id: str) -> None:
        if not session_id:
            return
        self.collection.delete_one({"session_id": session_id})
