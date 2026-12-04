import pandas as pd
import pytest

from src.ingestion import inspect_data


def _write_movies(tmp_path, rows):
    path = tmp_path / "movies.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def _write_ratings(tmp_path, rows):
    path = tmp_path / "ratings.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def test_inspect_movies_valid(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_movies(tmp_path, [
        {"movieId": 1, "title": "Toy Story (1995)", "genres": "Animation|Comedy"},
        {"movieId": 2, "title": "Jumanji (1995)", "genres": "Adventure"},
    ])

    movies = inspect_data.inspect_movies()

    assert len(movies) == 2
    assert list(movies.columns) == ["movieId", "title", "genres"]


def test_inspect_movies_missing_column(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_movies(tmp_path, [{"movieId": 1, "title": "Toy Story (1995)"}])

    with pytest.raises(ValueError, match="Kolom movies hilang"):
        inspect_data.inspect_movies()


def test_inspect_movies_duplicate_movie_id(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_movies(tmp_path, [
        {"movieId": 1, "title": "A", "genres": "Comedy"},
        {"movieId": 1, "title": "A dup", "genres": "Comedy"},
    ])

    with pytest.raises(ValueError, match="movieId duplikat"):
        inspect_data.inspect_movies()


def test_inspect_ratings_valid(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_ratings(tmp_path, [
        {"userId": 1, "movieId": 1, "rating": 4.0, "timestamp": 964982703},
        {"userId": 2, "movieId": 1, "rating": 3.5, "timestamp": 964982704},
    ])

    ratings = inspect_data.inspect_ratings()

    assert len(ratings) == 2
    assert ratings["rating"].between(0.5, 5.0).all()


def test_inspect_ratings_rejects_out_of_range(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_ratings(tmp_path, [
        {"userId": 1, "movieId": 1, "rating": 5.5, "timestamp": 964982703},
    ])

    with pytest.raises(ValueError, match="rentang 0.5-5.0"):
        inspect_data.inspect_ratings()


def test_validate_ratings_accepts_valid_data():
    movies = pd.DataFrame({"movieId": [1, 2], "title": ["A", "B"], "genres": ["x", "y"]})
    ratings = pd.DataFrame([
        {"userId": 10, "movieId": 1, "rating": 4.0, "timestamp": 1},
        {"userId": 10, "movieId": 2, "rating": 3.0, "timestamp": 2},
    ])

    inspect_data.validate_ratings(movies, ratings)


def test_validate_ratings_rejects_duplicate_user_movie_pair():
    movies = pd.DataFrame({"movieId": [1], "title": ["A"], "genres": ["x"]})
    ratings = pd.DataFrame([
        {"userId": 10, "movieId": 1, "rating": 4.0, "timestamp": 1},
        {"userId": 10, "movieId": 1, "rating": 4.5, "timestamp": 2},
    ])

    with pytest.raises(ValueError, match="duplikat"):
        inspect_data.validate_ratings(movies, ratings)


def test_validate_ratings_rejects_unknown_movie_id():
    movies = pd.DataFrame({"movieId": [1], "title": ["A"], "genres": ["x"]})
    ratings = pd.DataFrame([
        {"userId": 10, "movieId": 999, "rating": 4.0, "timestamp": 1},
    ])

    with pytest.raises(ValueError, match="movieId tidak dikenal"):
        inspect_data.validate_ratings(movies, ratings)

def test_inspect_movies_rejects_non_integer_movie_id(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_movies(tmp_path, [{"movieId": "abc", "title": "A", "genres": "Comedy"}])

    with pytest.raises(ValueError, match="movieId harus bertipe integer"):
        inspect_data.inspect_movies()


def test_inspect_movies_rejects_empty_title(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_movies(tmp_path, [{"movieId": 1, "title": "   ", "genres": "Comedy"}])

    with pytest.raises(ValueError, match="title kosong"):
        inspect_data.inspect_movies()


def test_inspect_ratings_rejects_non_integer_timestamp(tmp_path, monkeypatch):
    monkeypatch.setattr(inspect_data, "RAW_DIR", tmp_path)
    _write_ratings(tmp_path, [
        {"userId": 1, "movieId": 1, "rating": 4.0, "timestamp": "bad"},
    ])

    with pytest.raises(ValueError, match="timestamp harus bertipe integer"):
        inspect_data.inspect_ratings()
