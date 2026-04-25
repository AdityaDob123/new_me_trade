SCHEMA_SQL = [
    '''
    create table if not exists raw_market_ticks (
        id integer primary key autoincrement,
        source text not null,
        symbol text not null,
        ts text not null,
        open real not null,
        high real not null,
        low real not null,
        close real not null,
        volume integer not null,
        ingested_at text not null,
        unique(source, symbol, ts)
    )
    ''',
    '''
    create table if not exists dim_symbol (
        symbol_key integer primary key autoincrement,
        symbol text not null unique,
        exchange text not null,
        sector text not null,
        country text not null,
        asset_class text not null
    )
    ''',
    '''
    create table if not exists fact_market_data (
        id integer primary key autoincrement,
        symbol text not null,
        ts text not null,
        open real not null,
        high real not null,
        low real not null,
        close real not null,
        volume integer not null,
        daily_return_pct real not null,
        moving_avg_5 real not null,
        volatility_5 real not null,
        unique(symbol, ts)
    )
    ''',
    'create index if not exists idx_fact_symbol_ts on fact_market_data(symbol, ts)',
    'create index if not exists idx_raw_symbol_ts on raw_market_ticks(symbol, ts)',
    '''
    create table if not exists market_signals (
        id integer primary key autoincrement,
        symbol text not null,
        ts text not null,
        signal text not null,
        confidence real not null,
        reason text not null
    )
    ''',
    '''
    create table if not exists mart_ai_features (
        id integer primary key autoincrement,
        symbol text not null,
        ts text not null,
        close real not null,
        return_1d real not null,
        ma_gap_pct real not null,
        volatility_5 real not null,
        volume_zscore real not null,
        label_next_day_up integer not null
    )
    '''
]


def create_tables(conn):
    # Fact/dimension split is intentional: facts grow fast, dimensions stay small.
    # In BigQuery/Snowflake, fact_market_data would usually be partitioned by date.
    for sql in SCHEMA_SQL:
        conn.execute(sql)
