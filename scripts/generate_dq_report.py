from __future__ import annotations

from pathlib import Path
from datetime import datetime, timezone
import os

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "docs" / "data_quality_report.md"


def file_info(path: Path) -> str:
    if not path.exists():
        return "missing"
    size_mb = path.stat().st_size / (1024 * 1024)
    return f"present ({size_mb:.2f} MB)"


def movies_report() -> dict:
    path = PROCESSED / "movies_clean.csv"
    if not path.exists():
        return {"status": "missing", "path": str(path)}
    df = pd.read_csv(path)
    return {
        "status": "ok",
        "rows": len(df),
        "unique_movie_id": int(df["movieId"].nunique()),
        "missing_genres": int(df["genres"].isna().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": list(df.columns),
    }


def ratings_report() -> dict:
    path = PROCESSED / "ratings_clean.csv"
    if not path.exists():
        return {"status": "missing", "path": str(path)}

    total = 0
    nulls = 0
    min_rating = None
    max_rating = None
    rating_sum = 0.0
    min_ts = None
    max_ts = None

    for chunk in pd.read_csv(path, chunksize=500_000):
        total += len(chunk)
        nulls += int(chunk[["userId", "movieId", "rating", "timestamp"]].isna().any(axis=1).sum())
        chunk_min = float(chunk["rating"].min())
        chunk_max = float(chunk["rating"].max())
        min_rating = chunk_min if min_rating is None else min(min_rating, chunk_min)
        max_rating = chunk_max if max_rating is None else max(max_rating, chunk_max)
        rating_sum += float(chunk["rating"].sum())

        ts = pd.to_datetime(chunk["timestamp"], utc=True, errors="coerce")
        cmin = ts.min()
        cmax = ts.max()
        if pd.notna(cmin):
            min_ts = cmin if min_ts is None else min(min_ts, cmin)
        if pd.notna(cmax):
            max_ts = cmax if max_ts is None else max(max_ts, cmax)

    return {
        "status": "ok",
        "rows": total,
        "null_rows": nulls,
        "min_rating": min_rating,
        "max_rating": max_rating,
        "avg_rating": round(rating_sum / total, 4) if total else None,
        "min_timestamp": str(min_ts) if min_ts is not None else None,
        "max_timestamp": str(max_ts) if max_ts is not None else None,
    }


def db_report() -> dict:
    try:
        from dotenv import load_dotenv
        import psycopg
    except Exception as e:
        return {"status": "skipped", "reason": f"dependency unavailable: {e}"}

    load_dotenv(ROOT / ".env")
    password = os.getenv("PGPASSWORD")
    if not password or password == "change_me":
        return {"status": "skipped", "reason": "PGPASSWORD not configured"}

    cfg = {
        "host": os.getenv("PGHOST", "localhost"),
        "port": os.getenv("PGPORT", "5432"),
        "dbname": os.getenv("PGDATABASE", "cinestream"),
        "user": os.getenv("PGUSER", "postgres"),
        "password": password,
    }
    try:
        with psycopg.connect(**cfg) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM public.movies")
                movies = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM public.movie_genres")
                genres = cur.fetchone()[0]
                cur.execute("SELECT COUNT(*) FROM public.ratings")
                ratings = cur.fetchone()[0]
                cur.execute("""
                    SELECT COUNT(*) FROM public.ratings r
                    LEFT JOIN public.movies m ON m.movie_id = r.movie_id
                    WHERE m.movie_id IS NULL
                """)
                orphan = cur.fetchone()[0]
        return {"status": "ok", "movies": movies, "movie_genres": genres, "ratings": ratings, "orphan_ratings": orphan}
    except Exception as e:
        return {"status": "skipped", "reason": str(e)}


def main() -> None:
    movies = movies_report()
    ratings = ratings_report()
    db = db_report()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    lines = []
    lines.append("# Data Quality Report")
    lines.append("")
    lines.append(f"Generated: {now}")
    lines.append("")
    lines.append("## Files")
    lines.append("")
    lines.append(f"- `data/raw/movies.csv`: {file_info(RAW / 'movies.csv')}")
    lines.append(f"- `data/raw/ratings.csv`: {file_info(RAW / 'ratings.csv')}")
    lines.append(f"- `data/processed/movies_clean.csv`: {file_info(PROCESSED / 'movies_clean.csv')}")
    lines.append(f"- `data/processed/ratings_clean.csv`: {file_info(PROCESSED / 'ratings_clean.csv')}")
    lines.append("")

    lines.append("## Movies (processed)")
    lines.append("")
    if movies.get("status") != "ok":
        lines.append(f"- Status: {movies.get('status')}")
    else:
        lines.append(f"- Rows: {movies['rows']:,}")
        lines.append(f"- Unique movieId: {movies['unique_movie_id']:,}")
        lines.append(f"- Missing genres: {movies['missing_genres']:,}")
        lines.append(f"- Duplicate rows: {movies['duplicate_rows']:,}")
        lines.append(f"- Columns: {', '.join(movies['columns'])}")
    lines.append("")

    lines.append("## Ratings (processed)")
    lines.append("")
    if ratings.get("status") != "ok":
        lines.append(f"- Status: {ratings.get('status')}")
    else:
        lines.append(f"- Rows: {ratings['rows']:,}")
        lines.append(f"- Null rows (key columns): {ratings['null_rows']:,}")
        lines.append(f"- Min rating: {ratings['min_rating']}")
        lines.append(f"- Max rating: {ratings['max_rating']}")
        lines.append(f"- Avg rating: {ratings['avg_rating']}")
        lines.append(f"- Min timestamp: {ratings['min_timestamp']}")
        lines.append(f"- Max timestamp: {ratings['max_timestamp']}")
    lines.append("")

    lines.append("## Database Check")
    lines.append("")
    if db.get("status") != "ok":
        lines.append(f"- Status: {db.get('status')}")
        if db.get("reason"):
            lines.append(f"- Reason: {db['reason']}")
    else:
        lines.append(f"- public.movies: {db['movies']:,}")
        lines.append(f"- public.movie_genres: {db['movie_genres']:,}")
        lines.append(f"- public.ratings: {db['ratings']:,}")
        lines.append(f"- Orphan ratings: {db['orphan_ratings']:,}")
    lines.append("")

    lines.append("## Notes")
    lines.append("")
    lines.append("- Ratings are checked in chunks to avoid loading the full 32M-row file into memory.")
    lines.append("- Duplicate (userId, movieId) pair check is not included in this report; it is covered by ingestion validation.")
    lines.append("- Re-generate with: `python scripts/generate_dq_report.py`")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report written to {OUT}")


if __name__ == "__main__":
    main()
