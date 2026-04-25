# Interview Notes — Trading Data Platform

## 45-second explanation

I built this project to show an end-to-end data engineering pipeline using a market-data use case. The pipeline ingests raw market data, stores it in a raw table, transforms it into warehouse-style fact and dimension tables, runs data quality checks, creates AI-ready features, and exposes the final data through FastAPI.

I used SQLite so the project runs easily on any laptop, but I designed the layers so the same idea can scale to PostgreSQL, BigQuery, Snowflake, or Redshift.

---

## Why raw layer?

Raw data is useful because transformations can be rebuilt without calling the source again. If a downstream table has a bug, I can fix the transformation and rebuild from raw.

---

## Why fact and dimension tables?

A fact table stores measurable events like price, volume, returns, volatility. A dimension table stores descriptive metadata like symbol, exchange, sector, and country. This keeps analytics cleaner and avoids repeating metadata in every fact row.

---

## How would I scale it?

- Move SQLite to BigQuery/Snowflake/PostgreSQL
- Partition `fact_market_data` by date
- Cluster/index by symbol
- Replace mock API with real broker/API/CRM sources
- Use Kafka/Redpanda for streaming ticks
- Use Airflow/Prefect retries and schedules
- Use Great Expectations for proper data contracts
- Use dashboard/BI tools on top of the serving marts

---

## What to say if asked about Kafka

I have not implemented Kafka in this version, but I understand where it fits. Instead of loading data in batch from the mock API, a Kafka producer can push market ticks into a topic, and a consumer can write them into the raw layer. The rest of the warehouse and quality pipeline can stay almost the same.

---

## What to say if asked about Snowflake/BigQuery

I used SQLite for local demo simplicity, but the table design is warehouse-ready. In BigQuery or Snowflake, I would partition the fact table by date and cluster by symbol to improve query speed and cost.

---

## Strong ending line

This project helped me understand the complete path from raw data to business/AI consumption, which is exactly what a Data Engineer is expected to own.
