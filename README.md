# CineStream — End-to-End Data Engineering Pipeline

CineStream is a data engineering portfolio project built around the public MovieLens dataset. It demonstrates a practical workflow for inspecting raw data, validating quality, transforming datasets, and loading curated tables into PostgreSQL.

> **Status:** MVP / in progress. The core ingest → clean → load pipeline works locally; warehouse ETL, orchestration, dashboard, and automated tests are still planned.

## What This Project Does

- Inspects raw MovieLens CSV files and runs basic data quality checks.
- Cleans and transforms movie and rating data into processed CSV files.
- Loads processed data into PostgreSQL staging and curated tables.
- Stores database schema in version control (`sql/schema.sql`).
- Includes ERD artifacts for data modeling documentation.

## Tech Stack

- **Python** — ingestion, transformation, loading
- **Pandas** — data processing and validation
- **PostgreSQL / psycopg** — database storage and loading
- **SQL** — schema definition
- **Jupyter Notebook** — exploratory data analysis
- **Planned:** dbt/SQL warehouse ETL, Airflow, Power BI, Docker, automated tests

## Dataset

This project uses the [MovieLens ml-32m](https://grouplens.org/datasets/movielens/) dataset.

| File | Description | Rows |
| --- | --- | ---: |
| `movies.csv` | Movie IDs, titles, and genres | 87,585 |
| `ratings.csv` | User IDs, movie IDs, ratings, and timestamps | 32,000,204 |

Key dataset notes:
- Ratings are on a 0.5–5.0 scale.
- Timestamps are Unix seconds (UTC).
- MovieLens users are anonymized; no demographic data is included.

Please acknowledge GroupLens/MovieLens when using the dataset. Citation:

> F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets: History and Context. ACM Transactions on Interactive Intelligent Systems (TiiS) 5, 4: 19:1–19:19. <https://doi.org/10.1145/2827872>

## Project Structure

```text
Cinestream/
├── data/
│   ├── raw/                  # Raw MovieLens CSV files (not committed)
│   └── processed/            # Cleaned CSV outputs (not committed)
├── docs/
│   └── ERD/
│       └── erd.pgerd.png
├── notebooks/
│   └── 01_data_exploration.ipynb
├── sql/
│   └── schema.sql            # PostgreSQL schema (public + warehouse)
├── src/
│   ├── ingestion/
│   │   └── inspect_data.py
│   ├── transformation/
│   │   └── clean_data.py
│   └── loader/
│       └── load_to_postgres.py
├── .env.example
├── requirements.txt
└── README.md
```

## Run From Scratch

### 1. Prerequisites

- Python 3.10+ recommended
- PostgreSQL installed and running locally
- MovieLens dataset files downloaded

Download the **MovieLens ml-32m** dataset from GroupLens:
- https://grouplens.org/datasets/movielens/32m/

Extract the zip, then copy these files into `data/raw/`:

```text
data/raw/
  movies.csv
  ratings.csv
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example env file and fill in your local PostgreSQL credentials:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:

```env
PGHOST=localhost
PGPORT=5432
PGDATABASE=cinestream
PGUSER=postgres
PGPASSWORD=your_password
```

Do not commit `.env`.

### 5. Create the database and schema

Create a PostgreSQL database named `cinestream` (or match `PGDATABASE` in `.env`):

```powershell
psql -h localhost -p 5432 -U postgres -c "CREATE DATABASE cinestream;"
```

If the database already exists, skip that command. Then apply the schema:

```powershell
psql -h localhost -p 5432 -U postgres -d cinestream -f sql/schema.sql
```

You can also run the SQL in pgAdmin Query Tool. The schema includes:
- `public.staging_movies`, `public.movies`, `public.movie_genres`, `public.ratings` — used by the loader
- `warehouse.*` — data warehouse model (schema/ERD drafted)

### 6. Inspect raw data (optional but recommended)

```powershell
python src/ingestion/inspect_data.py
```

### 7. Transform/clean data

```powershell
python src/transformation/clean_data.py
```

This creates:
- `data/processed/movies_clean.csv`
- `data/processed/ratings_clean.csv`

### 8. Load into PostgreSQL

```powershell
python src/loader/load_to_postgres.py
```

The loader truncates target tables, loads movies/genres/ratings, validates counts and orphan references, then commits.

To check connection and row counts without modifying data:

```powershell
python src/loader/load_to_postgres.py --check
```

## Current Progress

- [x] Python virtual environment configured
- [x] Initial dependencies installed
- [x] Movie metadata explored
- [x] Rating dataset explored
- [x] Initial data quality checks performed
- [x] Python inspection script created
- [x] PostgreSQL schema and loading process
- [x] Data warehouse ETL/models (schema drafted, population pipeline pending)
- [ ] Dashboard development
- [ ] Automated tests and final documentation

## Data Quality Checks Implemented

Current checks include:
- Required columns present
- No nulls in key inspected columns
- No duplicate `movieId` in movies
- Ratings within 0.5–5.0
- No unknown `movieId` references in ratings
- Loader validation for expected row counts and orphan rating references

## Limitations / Disclaimer

This is an independent learning/portfolio project. MovieLens provides public movie metadata and historical rating data; it does not represent real-time streaming activity or actual subscriber behavior. Any future synthetic profiles or watch-history records should be clearly labeled as simulated data.
