from __future__ import annotations

from datetime import datetime, timedelta
import random


SYMBOL_META = {
    "NIFTY50": {"exchange": "NSE", "sector": "Index", "country": "India", "asset_class": "Equity Index"},
    "BANKNIFTY": {"exchange": "NSE", "sector": "Banking", "country": "India", "asset_class": "Equity Index"},
    "SPY": {"exchange": "NYSEARCA", "sector": "Index ETF", "country": "US", "asset_class": "ETF"},
    "QQQ": {"exchange": "NASDAQ", "sector": "Technology ETF", "country": "US", "asset_class": "ETF"},
    "USDINR": {"exchange": "FX", "sector": "Currency", "country": "India", "asset_class": "Forex"},
}


def generate_market_ticks(days: int = 45, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    today = datetime.utcnow().replace(hour=9, minute=15, second=0, microsecond=0)
    base_prices = {
        "NIFTY50": 22500,
        "BANKNIFTY": 48500,
        "SPY": 520,
        "QQQ": 440,
        "USDINR": 83,
    }

    rows: list[dict] = []
    for symbol, base in base_prices.items():
        price = float(base)
        for d in range(days):
            ts = today - timedelta(days=days - d)
            drift = rng.uniform(-0.012, 0.014)
            noise = rng.uniform(-0.006, 0.006)
            open_price = price
            close = max(1.0, price * (1 + drift + noise))
            high = max(open_price, close) * (1 + rng.uniform(0.001, 0.01))
            low = min(open_price, close) * (1 - rng.uniform(0.001, 0.01))
            volume = int(rng.uniform(500_000, 5_000_000))

            rows.append(
                {
                    "source": "mock_api",
                    "symbol": symbol,
                    "ts": ts.isoformat(),
                    "open": round(open_price, 2),
                    "high": round(high, 2),
                    "low": round(low, 2),
                    "close": round(close, 2),
                    "volume": volume,
                    "ingested_at": datetime.utcnow().isoformat(),
                }
            )
            price = close

    return rows
