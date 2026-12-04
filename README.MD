# UK Weather ELT Pipeline

An end-to-end ELT pipeline that extracts two years of daily weather for five UK cities
from the Open-Meteo API, loads it into Snowflake, and transforms it with dbt using a
medallion (bronze / silver / gold) architecture.

## Architecture

Open-Meteo API → Python (extract + load) → Snowflake bronze
→ dbt staging (silver) → dbt marts (gold) → ready for BI tools

## Tech stack
Python (requests, pandas) · Snowflake · dbt · SQL · Jinja · Git

## What I built
- **Ingestion:** Python script that calls the API, handles errors, and loads into
  Snowflake with an idempotent full-refresh load
- **Silver:** dbt staging model that renames columns, casts types and deduplicates
  with a window function
- **Gold:** star schema with `dim_city` and `fct_weather_monthly` (grain: one row per city per month)
- **Testing:** generic tests (unique, not_null, accepted_values, relationships) and
  custom tests for grain and plausible temperatures
- **Docs:** model descriptions and lineage via dbt docs
- Built inside a shared, multi-user Snowflake account: namespaced schemas per layer,
  SSO authentication, and connection details kept out of the code

## How to run
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in your Snowflake settings
3. `python ingest/load_weather.py`
4. `cd uk_weather && dbt build`
