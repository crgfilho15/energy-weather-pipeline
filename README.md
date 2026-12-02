# energy-weather-pipeline

Data pipeline integrating hourly electricity load (PJM East) with weather data (Open-Meteo): S3 data lake and a PostgreSQL star schema, with SQL analysis on top. Work in progress; a forecasting service is the next phase (see [Roadmap](docs/ROADMAP.md)).

Weather data by Open-Meteo.com (CC BY 4.0).

## Data flow

```mermaid
flowchart LR
    K[Kaggle PJME hourly load] -->|extract_pjm| R[(S3 raw)]
    O[Open-Meteo archive API<br/>5 locations] -->|extract_weather| R
    R -->|transform_pjm<br/>UTC, quality checks| C[(S3 curated Parquet<br/>+ quality reports)]
    R -->|transform_weather<br/>hourly grid checks| C
    H[US holidays] -->|build_calendar| C
    C -->|load_postgres<br/>idempotent upsert| P[(PostgreSQL<br/>star schema dw.*)]
    P --> A[SQL analysis<br/>sql/analysis]
```

Not built yet: a BI dashboard (see Status).

## Status (Phase 0 audit, December 2026)

**Scope:** region PJME only, period 2002 to 2018 (fixed in `src/build_calendar.py` and `src/load_postgres.py`), five weather points in `config/locations.csv`.

**What it does**
- `extract_pjm`, `extract_weather`: raw files to S3, idempotent, with checksum and lineage metadata.
- `transform_pjm`, `transform_weather`: UTC conversion (source is Eastern prevailing time), data-quality checks, curated Parquet and a JSON quality report per source.
- `build_calendar`: hourly UTC calendar dimension with US holidays.
- `load_postgres`: loads the star schema (`sql/001_schema.sql`) through temp tables and `INSERT ... ON CONFLICT`, then audits row counts against the source.
- `sql/analysis`: holiday effect, load vs temperature, weather-adjusted deviation by season and month. `sql/performance`: window queries and index measurements.

**Verified in this audit**
- `ruff check` and `ruff format --check` clean.
- 54 unit tests pass; with `RUN_INTEGRATION=1` against PostgreSQL, 60 pass.
- `docker compose up` from a clean clone starts PostgreSQL and it becomes healthy.

**Not verified in this audit**
- The full run from Kaggle and the Open-Meteo API through S3 to PostgreSQL was not re-run; it needs AWS credentials.

**Known limitations**
- No BI dashboard exists. It was announced earlier and is now future work, to be revisited after the forecasting service.
- `docker-compose.yml` has the PostgreSQL service only: no application container yet. `container_name` is fixed (`ewp-postgres`), so two clones on one machine collide.
- The load dataset is a static Kaggle snapshot ending in 2018, not a live feed. Open-Meteo historical forecasts appear to cover only recent years (to be verified), so weather forecasts are likely unavailable for this period; see `docs/DECISIONS.md`.

## Setup

```
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                           # then fill in your values
python -m pytest -q
ruff check . && ruff format --check .
docker compose up -d                           # PostgreSQL on port 5433
```
