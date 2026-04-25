-- dbt-style fact model
select
    symbol,
    ts,
    open,
    high,
    low,
    close,
    volume,
    100.0 * (close - lag(close) over (partition by symbol order by ts))
        / nullif(lag(close) over (partition by symbol order by ts), 0) as daily_return_pct
from raw_market_ticks
