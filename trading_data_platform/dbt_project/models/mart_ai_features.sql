-- dbt-style AI feature mart
select
    symbol,
    ts,
    close,
    daily_return_pct as return_1d,
    moving_avg_5,
    volatility_5
from fact_market_data
