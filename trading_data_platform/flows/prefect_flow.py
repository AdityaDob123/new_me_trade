from pathlib import Path
import sys
from prefect import flow, task

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.db import get_conn
from app.ingestion.load_raw import ingest_raw_market_data
from app.quality.checks import assert_quality_or_raise
from app.warehouse.schema import create_tables
from app.warehouse.transformations import (
    build_dim_symbol,
    build_fact_market_data,
    build_market_signals,
    build_ai_feature_mart,
)


@task
def create_database_tables():
    with get_conn() as conn:
        create_tables(conn)
    return "tables_ready"


@task
def ingest_raw():
    with get_conn() as conn:
        return ingest_raw_market_data(conn, days=45)


@task
def transform_warehouse():
    with get_conn() as conn:
        dim = build_dim_symbol(conn)
        fact = build_fact_market_data(conn)
        return {"dim_inserted": dim, "fact_upserted": fact}


@task
def validate_quality():
    with get_conn() as conn:
        assert_quality_or_raise(conn)
    return "quality_passed"


@task
def build_serving_marts():
    with get_conn() as conn:
        signals = build_market_signals(conn)
        features = build_ai_feature_mart(conn)
        return {"signals": signals, "features": features}


@flow(name="trading-data-platform-pipeline")
def trading_data_platform_flow():
    create_database_tables()
    raw = ingest_raw()
    warehouse = transform_warehouse()
    quality = validate_quality()
    marts = build_serving_marts()
    return {"raw": raw, "warehouse": warehouse, "quality": quality, "marts": marts}


if __name__ == "__main__":
    print(trading_data_platform_flow())
