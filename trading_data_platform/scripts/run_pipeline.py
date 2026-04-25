from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.db import get_conn
from app.core.logger import log_step
from app.ingestion.load_raw import ingest_raw_market_data
from app.quality.checks import assert_quality_or_raise, run_quality_checks
from app.warehouse.schema import create_tables
from app.warehouse.transformations import (
    build_dim_symbol,
    build_fact_market_data,
    build_market_signals,
    build_ai_feature_mart,
)


def main():
    log_step("Starting trading data platform pipeline")

    with get_conn() as conn:
        create_tables(conn)
        log_step("Tables are ready")

        raw_inserted = ingest_raw_market_data(conn, days=45)
        log_step(f"Raw ingestion complete: inserted={raw_inserted}")

        dim_inserted = build_dim_symbol(conn)
        fact_inserted = build_fact_market_data(conn)
        log_step(f"Warehouse build complete: dim_inserted={dim_inserted}, fact_upserted={fact_inserted}")

        assert_quality_or_raise(conn)
        log_step("Data quality checks passed")

        signals_inserted = build_market_signals(conn)
        ai_rows = build_ai_feature_mart(conn)
        log_step(f"Serving marts complete: signals={signals_inserted}, ai_features={ai_rows}")

        print("\n✅ Pipeline completed")
        print(f"raw_inserted={raw_inserted}")
        print(f"dim_inserted={dim_inserted}")
        print(f"fact_upserted={fact_inserted}")
        print(f"signals_inserted={signals_inserted}")
        print(f"ai_feature_rows={ai_rows}")

        print("\nQuality Report:")
        for result in run_quality_checks(conn):
            icon = "✅" if result.passed else "❌"
            print(f"{icon} {result.check_name}: {result.details}")


if __name__ == "__main__":
    main()
