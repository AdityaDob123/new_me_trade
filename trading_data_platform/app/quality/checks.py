from dataclasses import dataclass
from datetime import datetime


@dataclass
class QualityResult:
    check_name: str
    passed: bool
    details: str


def run_quality_checks(conn) -> list[QualityResult]:
    """Great-Expectations-style checks, kept lightweight for local use."""
    results: list[QualityResult] = []

    raw_count = conn.execute("select count(*) as c from raw_market_ticks").fetchone()["c"]
    fact_count = conn.execute("select count(*) as c from fact_market_data").fetchone()["c"]

    results.append(QualityResult("raw_data_available", raw_count > 0, f"raw rows={raw_count}"))
    results.append(QualityResult("fact_data_available", fact_count > 0, f"fact rows={fact_count}"))

    null_rows = conn.execute(
        '''
        select count(*) as c from raw_market_ticks
        where symbol is null or ts is null or open is null or high is null
           or low is null or close is null or volume is null
        '''
    ).fetchone()["c"]
    results.append(QualityResult("no_critical_nulls", null_rows == 0, f"null rows={null_rows}"))

    bad_prices = conn.execute(
        '''
        select count(*) as c from raw_market_ticks
        where open <= 0 or high <= 0 or low <= 0 or close <= 0 or volume < 0
        '''
    ).fetchone()["c"]
    results.append(QualityResult("positive_prices_and_volume", bad_prices == 0, f"bad rows={bad_prices}"))

    invalid_ohlc = conn.execute(
        '''
        select count(*) as c from raw_market_ticks
        where high < low or high < close or low > close
        '''
    ).fetchone()["c"]
    results.append(QualityResult("ohlc_sanity", invalid_ohlc == 0, f"invalid OHLC rows={invalid_ohlc}"))

    duplicate_rows = conn.execute(
        '''
        select count(*) as c from (
            select source, symbol, ts, count(*) as cnt
            from raw_market_ticks
            group by source, symbol, ts
            having cnt > 1
        )
        '''
    ).fetchone()["c"]
    results.append(QualityResult("no_duplicate_source_symbol_ts", duplicate_rows == 0, f"duplicate groups={duplicate_rows}"))

    latest = conn.execute("select ts from raw_market_ticks order by ts desc limit 1").fetchone()
    if latest:
        latest_ts = datetime.fromisoformat(latest["ts"])
        max_age_days = (datetime.utcnow() - latest_ts).days
        results.append(QualityResult("data_freshness", max_age_days <= 3, f"latest age days={max_age_days}"))
    else:
        results.append(QualityResult("data_freshness", False, "no rows found"))

    return results


def assert_quality_or_raise(conn) -> None:
    failed = [r for r in run_quality_checks(conn) if not r.passed]
    if failed:
        message = "; ".join(f"{r.check_name}: {r.details}" for r in failed)
        raise ValueError(f"Data quality failed: {message}")
