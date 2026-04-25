-- 1. Latest close and return for each symbol
select f.symbol, f.ts, f.close, f.daily_return_pct
from fact_market_data f
join (
    select symbol, max(ts) as latest_ts
    from fact_market_data
    group by symbol
) latest
on f.symbol = latest.symbol and f.ts = latest.latest_ts;

-- 2. Average return by asset class using fact + dimension join
select
    d.asset_class,
    round(avg(f.daily_return_pct), 3) as avg_return_pct
from fact_market_data f
join dim_symbol d on f.symbol = d.symbol
group by d.asset_class
order by avg_return_pct desc;

-- 3. Window-function style query for 5-day moving average
select
    symbol,
    ts,
    close,
    avg(close) over (
        partition by symbol
        order by ts
        rows between 4 preceding and current row
    ) as ma_5
from fact_market_data
order by symbol, ts;

-- 4. Data freshness check
select symbol, max(ts) as latest_available_data
from raw_market_ticks
group by symbol;
