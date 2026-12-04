import os
from pathlib import Path

import pandas as pd
import psycopg
import pytest
from dotenv import load_dotenv

from src.loader import load_to_postgres


ROOT = Path(__file__).resolve().parents[1]


def _db_config():
    load_dotenv(ROOT / ".env")
    test_db = os.getenv("PGDATABASE_TEST")
    if not test_db:
        pytest.skip("Set PGDATABASE_TEST to a dedicated test database to run this test")
    if test_db == os.getenv("PGDATABASE", "cinestream"):
        pytest.skip("PGDATABASE_TEST must be different from PGDATABASE")
    return {
        "host": os.getenv("PGHOST", "localhost"),
        "port": os.getenv("PGPORT", "5432"),
        "dbname": test_db,
        "user": os.getenv("PGUSER", "postgres"),
        "password": os.environ.get("PGPASSWORD"),
    }


def _apply_schema(cfg):
    schema_sql = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            cur.execute(schema_sql)
        conn.commit()


def test_loader_main_loads_sample_data(tmp_path, monkeypatch):
    cfg = _db_config()
    if not cfg["password"]:
        pytest.skip("PGPASSWORD not configured")

    movies_file = tmp_path / "movies_clean.csv"
    ratings_file = tmp_path / "ratings_clean.csv"

    pd.DataFrame([
        {"movieId": 1, "title": "Toy Story (1995)", "genres": "Animation"},
        {"movieId": 1, "title": "Toy Story (1995)", "genres": "Comedy"},
        {"movieId": 2, "title": "Jumanji (1995)", "genres": "Adventure"},
    ]).to_csv(movies_file, index=False)

    pd.DataFrame([
        {"userId": 10, "movieId": 1, "rating": 4.0, "timestamp": "2000-07-30 18:45:03+00:00"},
        {"userId": 10, "movieId": 2, "rating": 3.5, "timestamp": "2000-07-30 18:45:04+00:00"},
    ]).to_csv(ratings_file, index=False)

    _apply_schema(cfg)

    monkeypatch.setattr(load_to_postgres, "MOVIES_FILE", movies_file)
    monkeypatch.setattr(load_to_postgres, "RATINGS_FILE", ratings_file)
    monkeypatch.setattr(load_to_postgres, "EXPECTED_MOVIES", 2)
    monkeypatch.setattr(load_to_postgres, "EXPECTED_RATINGS", 2)
    monkeypatch.setattr(load_to_postgres, "DB_CONFIG", cfg)

    load_to_postgres.main()

    with psycopg.connect(**cfg) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM public.movies")
            assert cur.fetchone()[0] == 2
            cur.execute("SELECT COUNT(*) FROM public.movie_genres")
            assert cur.fetchone()[0] == 3
            cur.execute("SELECT COUNT(*) FROM public.ratings")
            assert cur.fetchone()[0] == 2
            cur.execute("""
                SELECT COUNT(*) FROM public.ratings r
                LEFT JOIN public.movies m ON m.movie_id = r.movie_id
                WHERE m.movie_id IS NULL
            """)
            assert cur.fetchone()[0] == 0
