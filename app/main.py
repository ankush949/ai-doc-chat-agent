import logging

from fastapi import FastAPI

from app.api.chat import router as chat_router
from app.api.documents import router as documents_router
from app.api.health import router as health_router
from app.api.upload import router as upload_router
from app.config import settings

logging.basicConfig(level=logging.INFO, format="%(message)s")

app = FastAPI(title=settings.app_name)
app.include_router(health_router)
app.include_router(upload_router)
app.include_router(documents_router)
app.include_router(chat_router)
