-- dbt-style staging model
select
    source,
    symbol,
    ts,
    open,
    high,
    low,
    close,
    volume,
    ingested_at
from raw_market_ticks
where close > 0
  and volume >= 0
