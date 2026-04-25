# Trading Data Platform

I built this as a practical Data Engineering project around market data because I wanted a project that connects with my trading/backend interests and still shows proper data engineering concepts.

The goal is simple:

> take raw market data → clean/transform it → build analytics-ready tables → validate quality → expose it through APIs → prepare features for AI/ML use cases.

This is not meant to be a fake enterprise system. It is a student-friendly version of how a real data platform is structured.

---

## Why I built this

The Data Engineer role I am targeting asks for:

- ETL/ELT pipelines
- fact/dimension modeling
- dbt-style transformations
- quality checks
- FastAPI serving layer
- orchestration using Airflow/Prefect style thinking
- AI-ready data layers

So I converted my trading-system idea into a proper data platform.

---

## Pipeline Flow

```text
Mock Market API / future broker API
        ↓
Raw Layer: raw_market_ticks
        ↓
Warehouse Layer: dim_symbol + fact_market_data
        ↓
Quality Checks: nulls, OHLC sanity, duplicates, freshness
        ↓
Serving Marts: market_signals + mart_ai_features
        ↓
FastAPI Endpoints / dashboard / AI models
```

---

## Project Structure

```text
trading_data_platform/
├── app/
│   ├── api/             # FastAPI routes
│   ├── core/            # DB connection, simple logger, retry helper
│   ├── ingestion/       # raw market data ingestion
│   ├── quality/         # Great Expectations-like checks
│   ├── services/        # query/serving logic
│   └── warehouse/       # schema + transformations
│
├── flows/               # Prefect-style orchestration flow
├── dbt_project/         # dbt-style SQL models
├── sql_examples/        # interview-ready SQL queries
├── scripts/             # init, run pipeline, smoke test
├── trading_cli.py       # small CLI wrapper
└── INTERVIEW_NOTES.md
```

---

## How to Run

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python trading_cli.py init
python trading_cli.py run
python trading_cli.py test
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

---

## API Endpoints

| Endpoint | Why it exists |
|---|---|
| `/health` | basic service check |
| `/metrics/market-summary` | latest analytics-ready summary |
| `/signals/latest` | latest BUY/SELL/HOLD style signal |
| `/warehouse/fact-market-data` | fact table records |
| `/ai/features` | ML-ready feature dataset |
| `/quality/report` | data quality result |

---

## Data Modeling

### `raw_market_ticks`
Stores source data almost as-is. I kept this layer because raw data helps in debugging and rebuilding transformations.

### `dim_symbol`
Small descriptive table for symbol metadata like exchange, country, sector, and asset class.

### `fact_market_data`
Main analytics table. This stores measurable values like price, volume, returns, moving average, and volatility.

This is a simple star-schema style design:

```text
dim_symbol  →  fact_market_data
```

I kept facts and dimensions separate because facts grow fast while dimensions stay small. In a warehouse like BigQuery/Snowflake, the fact table could be partitioned by date and clustered by symbol.

---

## Data Quality Checks

The project checks:

- raw data availability
- fact data availability
- critical null values
- positive prices and volume
- OHLC sanity
- duplicate source-symbol-timestamp rows
- data freshness

This is similar in spirit to Great Expectations, but kept lightweight so the project runs easily on a laptop.

---

## AI/ML Readiness

The `mart_ai_features` table prepares one row per symbol-day with features like:

- 1-day return
- moving average gap
- 5-day volatility
- volume z-score
- next-day-up label

This can be used later for ML models, signal scoring, or a RAG/AI layer that explains market conditions.

---

## Scaling Plan

Current version uses SQLite because it is easy to run and show in an interview.

| Current | Production Upgrade |
|---|---|
| SQLite | PostgreSQL / BigQuery / Snowflake |
| Mock API | Zerodha/Kite, CRM, third-party APIs |
| simple retry | Airflow/Prefect retries |
| lightweight quality checks | Great Expectations |
| batch ingestion | Kafka/Redpanda for real-time ticks |
| local logs | CloudWatch/Grafana/Datadog |

---

## Sample Output

```text
✅ Pipeline completed
raw_inserted=225
dim_inserted=5
fact_upserted=225
signals_inserted=225
ai_feature_rows=225

Quality Report:
✅ raw_data_available: raw rows=225
✅ fact_data_available: fact rows=225
✅ no_critical_nulls: null rows=0
✅ positive_prices_and_volume: bad rows=0
✅ ohlc_sanity: invalid OHLC rows=0
✅ no_duplicate_source_symbol_ts: duplicate groups=0
✅ data_freshness: latest age days=1
```

---

## Interview Pitch

> I built a data engineering version of my trading project. It ingests market data into a raw layer, transforms it into fact and dimension tables, runs quality checks, creates AI-ready feature marts, and exposes the data through FastAPI. I kept it simple with SQLite for local running, but the structure is designed so it can move to BigQuery/Snowflake and Kafka later.

---

## Resume Bullets

- Built an end-to-end Python ETL/ELT pipeline for market data covering ingestion, warehouse modeling, data quality, AI feature creation, and API serving.
- Designed a star-schema-inspired model with `dim_symbol`, `fact_market_data`, and `mart_ai_features` for analytics and ML consumption.
- Implemented Great-Expectations-style validation checks for nulls, OHLC sanity, duplicate records, price validity, and freshness.
- Added FastAPI endpoints for market summary, latest signals, warehouse records, AI features, and quality reports.
- Added Prefect-style orchestration, retry handling, simple logging, SQL examples, and Docker support for reproducible execution.
