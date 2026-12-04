# Data Quality Report

Generated: 2026-12-04 10:24:49 UTC

## Files

- `data/raw/movies.csv`: present (4.05 MB)
- `data/raw/ratings.csv`: present (836.45 MB)
- `data/processed/movies_clean.csv`: present (6.09 MB)
- `data/processed/ratings_clean.csv`: present (1300.40 MB)

## Movies (processed)

- Rows: 154,170
- Unique movieId: 87,585
- Missing genres: 7,080
- Duplicate rows: 0
- Columns: movieId, title, genres

## Ratings (processed)

- Rows: 32,000,204
- Null rows (key columns): 0
- Min rating: 0.5
- Max rating: 5.0
- Avg rating: 3.5404
- Min timestamp: 1995-01-09 11:46:44+00:00
- Max timestamp: 2023-10-13 02:29:07+00:00

## Database Check

- public.movies: 87,585
- public.movie_genres: 147,090
- public.ratings: 32,000,204
- Orphan ratings: 0

## Notes

- Ratings are checked in chunks to avoid loading the full 32M-row file into memory.
- Duplicate (userId, movieId) pair check is not included in this report; it is covered by ingestion validation.
- Re-generate with: `python scripts/generate_dq_report.py`
