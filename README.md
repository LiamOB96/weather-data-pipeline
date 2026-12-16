# Weather Data Engineering Pipeline

An end-to-end ETL pipeline that extracts historical hourly weather data from the Open-Meteo REST API, transforms and validates it using Python and pandas, and loads it into a PostgreSQL database.

This project simulates a data engineering solution for a renewable energy company monitoring weather conditions across multiple operational sites.

It has been hand coded for learning purposes.

**Project status:** Active development — core ETL pipeline implemented and tested.

## Architecture

```mermaid
flowchart TD
    A[PostgreSQL Sites Table] --> B[Open-Meteo REST API]
    B --> C[Python Extraction]
    C --> D[Pandas Transformation]
    D --> E[Data Quality Validation]
    E --> F[Transactional Delete and Replace]
    F --> G[PostgreSQL Recordings Table]
```

## Technology Stack

- Python 3.12
- PostgreSQL 16
- pandas
- Psycopg 3
- Requests
- REST API / JSON
- Git and GitHub
- Ubuntu / WSL2

## Implemented Features

- Dynamic retrieval of site information from PostgreSQL.
- Historical weather data ingestion through a REST API.
- Transformation of nested JSON responses into structured tabular data.
- Relational database design with primary keys, foreign keys and check constraints.
- Timezone-aware UTC timestamps.
- Conversion of missing measurements into SQL NULL values.
- Parameterised SQL queries.
- Idempotent loading using a delete-and-replace strategy.
- Atomic database transactions with automatic rollback.
- Dynamic calculation of extraction and deletion boundaries.
- Preservation of requested site coordinates and API-returned grid coordinates.

## Database Design

The database contains two related tables:

```mermaid
erDiagram
    SITES ||--o{ RECORDINGS : has

    SITES {
        smallint site_id PK
        text site_name
        double latitude
        double longitude
    }

    RECORDINGS {
        smallint site_id PK,FK
        timestamptz timestamp PK
        real temperature_2m
        real wind_speed_10m
        real wind_gusts_10m
        real precipitation
        double returned_latitude
        double returned_longitude
    }
```

The grain of the recordings table is one hourly weather recording per site.

A composite primary key of `(site_id, timestamp)` prevents duplicate recordings.

## Engineering Decisions

### Idempotent Loading

The pipeline uses a delete-and-replace strategy to reload requested date ranges safely and accommodate revisions to historical weather data.

Deletion and insertion occur within a single database transaction. If an insertion fails, the transaction is rolled back, preserving previously loaded data.

### Data Quality

Incoming data is validated before existing recordings are deleted.

Validation includes:

- Required API response columns.
- Expected number of hourly recordings.
- Unique timestamps.
- Exact timestamp coverage for the requested date range.
- Database constraints on coordinates and weather measurements.

### Timezone Handling

All extraction and deletion boundaries use UTC. Half-open timestamp intervals ensure that adjacent date ranges can be processed without overlapping boundary records.

## Testing and Validation

The pipeline has been manually tested against both valid and deliberately invalid data.

| Test scenario | Result |
|---|---|
| Initial historical data load | Passed |
| Repeated loading of existing dates | Passed |
| Overlapping date ranges | Passed |
| Replacement of incorrect measurements | Passed |
| Missing measurements stored as SQL NULL | Passed |
| Transaction rollback following constraint violation | Passed |
| Incomplete API response | Correctly rejected |
| Duplicate timestamps | Correctly rejected |
| Unexpected timestamps | Correctly rejected |

Initial integration testing has been completed using historical weather data for Montrose, Scotland.

## Project Structure

```text
weather-data-pipeline/
├── extract.py
├── load.py
├── schema.sql
├── requirements.txt
├── .gitignore
└── README.md
```

## Local Setup

### 1. Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure PostgreSQL

Create a PostgreSQL database named `weather` and a database user named `weather_user` with the appropriate permissions.

Create the database tables:

```bash
psql -h localhost -U weather_user -d weather -f schema.sql
```

### 3. Register an initial site

```sql
INSERT INTO sites (site_id, site_name, latitude, longitude)
VALUES (1, 'Montrose', 56.70003, -2.5);
```

### 4. Run the pipeline

```bash
python load.py
```

The script prompts for the database password at runtime. Requested dates are currently configured within `load.py`.

## Development Roadmap

- [x] API investigation
- [x] Extraction and transformation
- [x] Database design and implementation
- [x] Python database loading
- [x] Idempotent loading and transaction management
- [x] Hourly completeness validation
- [ ] Incremental loading using per-site watermarks
- [ ] Multi-site integration testing
- [ ] Batch insertion
- [ ] Automated testing
- [ ] Retry mechanisms and structured logging
- [ ] Automated scheduling
- [ ] External configuration management

## Data Source

Historical weather data is provided by [Open-Meteo](https://open-meteo.com/) through its Historical Weather API.

## Project Objectives

This project is part of my transition towards data engineering, with an emphasis on building reliable, maintainable data pipelines and understanding the engineering decisions behind them.