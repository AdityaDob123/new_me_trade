from fastapi import FastAPI
from app.api.routes import router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="End-to-end Data Engineering project for market data ingestion, warehousing, quality, and API serving.",
)

app.include_router(router)
