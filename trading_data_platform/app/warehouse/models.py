from datetime import datetime
from sqlalchemy import DateTime, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.core.db import Base


class RawMarketTick(Base):
    __tablename__ = "raw_market_ticks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(50), index=True)
    symbol: Mapped[str] = mapped_column(String(30), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, index=True)
    open: Mapped[float] = mapped_column(Float)
    high: Mapped[float] = mapped_column(Float)
    low: Mapped[float] = mapped_column(Float)
    close: Mapped[float] = mapped_column(Float)
    volume: Mapped[int] = mapped_column(Integer)
    ingested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("source", "symbol", "ts", name="uq_raw_source_symbol_ts"),
    )


class DimSymbol(Base):
    __tablename__ = "dim_symbol"

    symbol_key: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    exchange: Mapped[str] = mapped_column(String(30))
    sector: Mapped[str] = mapped_column(String(60))
    country: Mapped[str] = mapped_column(String(30))
    asset_class: Mapped[str] = mapped_column(String(30))


class FactMarketData(Base):
    __tablename__ = "fact_market_data"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(30), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, index=True)
    open: Mapped[float] = mapped_column(Float)
    high: Mapped[float] = mapped_column(Float)
    low: Mapped[float] = mapped_column(Float)
    close: Mapped[float] = mapped_column(Float)
    volume: Mapped[int] = mapped_column(Integer)
    daily_return_pct: Mapped[float] = mapped_column(Float, default=0.0)
    moving_avg_5: Mapped[float] = mapped_column(Float, default=0.0)
    volatility_5: Mapped[float] = mapped_column(Float, default=0.0)

    __table_args__ = (
        UniqueConstraint("symbol", "ts", name="uq_fact_symbol_ts"),
    )


class MarketSignal(Base):
    __tablename__ = "market_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(30), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, index=True)
    signal: Mapped[str] = mapped_column(String(20))
    confidence: Mapped[float] = mapped_column(Float)
    reason: Mapped[str] = mapped_column(String(255))


class AIFeature(Base):
    __tablename__ = "mart_ai_features"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(30), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime, index=True)
    close: Mapped[float] = mapped_column(Float)
    return_1d: Mapped[float] = mapped_column(Float)
    ma_gap_pct: Mapped[float] = mapped_column(Float)
    volatility_5: Mapped[float] = mapped_column(Float)
    volume_zscore: Mapped[float] = mapped_column(Float)
    label_next_day_up: Mapped[int] = mapped_column(Integer, default=0)
