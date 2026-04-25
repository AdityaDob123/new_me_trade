from app.core.db import get_conn
from app.ingestion.load_raw import ingest_raw_market_data
from app.quality.checks import run_quality_checks
from app.warehouse.schema import create_tables
from app.warehouse.transformations import build_fact_market_data


def test_quality_checks_pass():
    with get_conn() as conn:
        create_tables(conn)
        ingest_raw_market_data(conn, days=10)
        build_fact_market_data(conn)
        results = run_quality_checks(conn)
        assert all(r.passed for r in results)
