from app.core.retry import retry
from app.ingestion.mock_market_source import generate_market_ticks


@retry(times=3, delay_seconds=0.3)
def ingest_raw_market_data(conn, days: int = 45) -> int:
    """Load market data into the raw layer.

    Keeping raw data separate is useful because if a transformation goes wrong,
    I can rebuild warehouse tables without calling the source API again. Later,
    this can be replaced with Zerodha/Kite, CRM APIs, or a Kafka consumer.
    """
    rows = generate_market_ticks(days=days)
    inserted = 0

    for row in rows:
        cur = conn.execute(
            '''
            insert or ignore into raw_market_ticks
            (source, symbol, ts, open, high, low, close, volume, ingested_at)
            values (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''',
            (
                row["source"], row["symbol"], row["ts"], row["open"], row["high"],
                row["low"], row["close"], row["volume"], row["ingested_at"]
            ),
        )
        inserted += cur.rowcount

    return inserted
