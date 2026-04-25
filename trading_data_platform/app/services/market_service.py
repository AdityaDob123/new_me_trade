from app.core.db import get_conn


def get_market_summary() -> list[dict]:
    with get_conn() as conn:
        symbols = [r["symbol"] for r in conn.execute("select distinct symbol from fact_market_data").fetchall()]
        output = []
        for symbol in symbols:
            latest = conn.execute(
                "select * from fact_market_data where symbol=? order by ts desc limit 1",
                (symbol,),
            ).fetchone()
            if latest:
                output.append({
                    "symbol": symbol,
                    "timestamp": latest["ts"],
                    "close": latest["close"],
                    "daily_return_pct": round(latest["daily_return_pct"], 3),
                    "moving_avg_5": round(latest["moving_avg_5"], 3),
                    "volatility_5": round(latest["volatility_5"], 3),
                    "volume": latest["volume"],
                })
        return output


def get_latest_signals() -> list[dict]:
    with get_conn() as conn:
        symbols = [r["symbol"] for r in conn.execute("select distinct symbol from market_signals").fetchall()]
        output = []
        for symbol in symbols:
            latest = conn.execute(
                "select * from market_signals where symbol=? order by ts desc limit 1",
                (symbol,),
            ).fetchone()
            if latest:
                output.append({
                    "symbol": latest["symbol"],
                    "timestamp": latest["ts"],
                    "signal": latest["signal"],
                    "confidence": latest["confidence"],
                    "reason": latest["reason"],
                })
        return output


def get_fact_market_data(limit: int = 100) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("select * from fact_market_data order by ts desc limit ?", (limit,)).fetchall()
        return [dict(r) for r in rows]


def get_ai_features(limit: int = 100) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("select * from mart_ai_features order by ts desc limit ?", (limit,)).fetchall()
        return [dict(r) for r in rows]
