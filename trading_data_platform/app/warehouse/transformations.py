from __future__ import annotations

from statistics import mean, stdev
from app.ingestion.mock_market_source import SYMBOL_META


def build_dim_symbol(conn) -> int:
    # Small dimension table: descriptive data used to slice/filter the fact table.
    inserted = 0
    for symbol, meta in SYMBOL_META.items():
        cur = conn.execute(
            '''
            insert or ignore into dim_symbol(symbol, exchange, sector, country, asset_class)
            values (?, ?, ?, ?, ?)
            ''',
            (symbol, meta["exchange"], meta["sector"], meta["country"], meta["asset_class"]),
        )
        inserted += cur.rowcount
    return inserted


def _group_raw_by_symbol(conn) -> dict[str, list[dict]]:
    rows = conn.execute(
        "select symbol, ts, open, high, low, close, volume from raw_market_ticks order by symbol, ts"
    ).fetchall()
    grouped: dict[str, list[dict]] = {}
    for r in rows:
        grouped.setdefault(r["symbol"], []).append(dict(r))
    return grouped


def build_fact_market_data(conn) -> int:
    # Main analytics table. Kept denormalized for faster dashboard-style queries.
    grouped = _group_raw_by_symbol(conn)
    inserted = 0

    for symbol, rows in grouped.items():
        closes: list[float] = []
        returns: list[float] = []

        for row in rows:
            close = float(row["close"])
            prev_close = closes[-1] if closes else close
            daily_return_pct = 0.0 if not closes else ((close - prev_close) / prev_close) * 100
            closes.append(close)
            returns.append(daily_return_pct)

            ma_values = closes[-5:]
            ret_values = returns[-5:]
            moving_avg_5 = mean(ma_values)
            volatility_5 = stdev(ret_values) if len(ret_values) >= 2 else 0.0

            cur = conn.execute(
                '''
                insert into fact_market_data
                (symbol, ts, open, high, low, close, volume, daily_return_pct, moving_avg_5, volatility_5)
                values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                on conflict(symbol, ts) do update set
                    open=excluded.open,
                    high=excluded.high,
                    low=excluded.low,
                    close=excluded.close,
                    volume=excluded.volume,
                    daily_return_pct=excluded.daily_return_pct,
                    moving_avg_5=excluded.moving_avg_5,
                    volatility_5=excluded.volatility_5
                ''',
                (
                    symbol, row["ts"], row["open"], row["high"], row["low"], row["close"],
                    row["volume"], daily_return_pct, moving_avg_5, volatility_5
                ),
            )
            inserted += cur.rowcount

    return inserted


def build_market_signals(conn) -> int:
    conn.execute("delete from market_signals")
    rows = conn.execute("select * from fact_market_data order by symbol, ts").fetchall()
    inserted = 0

    for r in rows:
        moving_avg_5 = float(r["moving_avg_5"])
        close = float(r["close"])
        ma_gap = ((close - moving_avg_5) / moving_avg_5 * 100) if moving_avg_5 else 0
        daily_return = float(r["daily_return_pct"])

        if ma_gap > 1.0 and daily_return > 0:
            signal = "BUY"
            confidence = min(0.95, 0.60 + abs(ma_gap) / 10)
            reason = "Close is above MA5 with positive daily return."
        elif ma_gap < -1.0 and daily_return < 0:
            signal = "SELL"
            confidence = min(0.95, 0.60 + abs(ma_gap) / 10)
            reason = "Close is below MA5 with negative daily return."
        else:
            signal = "HOLD"
            confidence = 0.55
            reason = "No strong trend confirmation."

        conn.execute(
            "insert into market_signals(symbol, ts, signal, confidence, reason) values (?, ?, ?, ?, ?)",
            (r["symbol"], r["ts"], signal, round(confidence, 3), reason),
        )
        inserted += 1

    return inserted


def build_ai_feature_mart(conn) -> int:
    # ML-friendly mart: one row = one symbol-day feature vector.
    conn.execute("delete from mart_ai_features")
    rows = conn.execute("select * from fact_market_data order by symbol, ts").fetchall()

    grouped: dict[str, list[dict]] = {}
    for r in rows:
        grouped.setdefault(r["symbol"], []).append(dict(r))

    inserted = 0
    for symbol, items in grouped.items():
        volumes = [float(x["volume"]) for x in items]
        vol_mean = mean(volumes) if volumes else 0
        vol_std = stdev(volumes) if len(volumes) >= 2 else 1

        for idx, r in enumerate(items):
            close = float(r["close"])
            ma = float(r["moving_avg_5"])
            next_close = float(items[idx + 1]["close"]) if idx + 1 < len(items) else close
            ma_gap_pct = ((close - ma) / ma * 100) if ma else 0
            volume_zscore = (float(r["volume"]) - vol_mean) / vol_std if vol_std else 0
            label_next_day_up = 1 if next_close > close else 0

            conn.execute(
                '''
                insert into mart_ai_features
                (symbol, ts, close, return_1d, ma_gap_pct, volatility_5, volume_zscore, label_next_day_up)
                values (?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (
                    symbol, r["ts"], close, float(r["daily_return_pct"]), ma_gap_pct,
                    float(r["volatility_5"]), volume_zscore, label_next_day_up
                ),
            )
            inserted += 1

    return inserted
