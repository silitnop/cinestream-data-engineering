# Contoh Output Validasi

Dokumen ini menyimpan contoh output validasi pipeline Cinestream.

## 1. Inspect (`src/ingestion/inspect_data.py`)

```text
[inspect] start
[inspect] movies OK - rows=87,585, columns=['movieId', 'title', 'genres']
[inspect] ratings OK - rows=32,000,204, users=200,948, movies=84,432
[inspect] userId-movieId pairs OK
[inspect] movieId references OK
[inspect] done
```

## 2. Load Validation (`src/loader/load_to_postgres.py`)

```text
[load] start
[load] connecting to PostgreSQL...
[load] truncating target tables...
[load] loading staging movies: movies_clean.csv
[load] building movies table...
[load] building movie_genres table...
[load] dropping ratings indexes for bulk load...
[load] loading ratings: ratings_clean.csv
[load] recreating ratings indexes...
[load] validating load...
[load] validation OK
[load] movies=87,585 movie_genres=147,090 ratings=32,000,204 orphan_ratings=0
[load] commit OK
[load] done
```

## 3. Safe DB Check (`src/loader/load_to_postgres.py --check`)

Command ini tidak mengubah database.

```text
[check] connecting to PostgreSQL...
[check] OK
[check] files movies=True ratings=True
[check] movies=87,585 movie_genres=147,090 ratings=32,000,204 staging_movies=154,170
[check] database not modified
```

## Catatan

- Jumlah baris mengikuti hasil run pipeline pada dataset MovieLens ml-32m.
- `orphan_ratings=0` berarti semua `ratings.movie_id` punya referensi di `public.movies`.
- Untuk report data quality yang lebih detail, lihat `docs/data_quality_report.md` (generate dengan `python scripts/generate_dq_report.py`).
