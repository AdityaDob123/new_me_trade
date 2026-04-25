from fastapi import APIRouter
from app.core.db import get_conn
from app.quality.checks import run_quality_checks
from app.services.market_service import (
    get_market_summary,
    get_latest_signals,
    get_fact_market_data,
    get_ai_features,
)

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "service": "trading-data-platform"}


@router.get("/metrics/market-summary")
def market_summary():
    return {"data": get_market_summary()}


@router.get("/signals/latest")
def latest_signals():
    return {"data": get_latest_signals()}


@router.get("/warehouse/fact-market-data")
def fact_market_data(limit: int = 100):
    return {"data": get_fact_market_data(limit=limit)}


@router.get("/ai/features")
def ai_features(limit: int = 100):
    return {"data": get_ai_features(limit=limit)}


@router.get("/quality/report")
def quality_report():
    with get_conn() as conn:
        results = run_quality_checks(conn)
    return {"data": [r.__dict__ for r in results]}
