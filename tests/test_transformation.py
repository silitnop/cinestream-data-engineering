import pandas as pd
import pytest

from src.transformation import clean_data


def test_clean_movies_explodes_and_normalizes_genres(tmp_path, monkeypatch):
    monkeypatch.setattr(clean_data, "RAW_DIR", tmp_path)
    pd.DataFrame([
        {"movieId": 1, "title": " Toy Story (1995) ", "genres": "Animation|Children|Comedy"},
        {"movieId": 2, "title": "No Genre Movie (2000)", "genres": "(no genres listed)"},
    ]).to_csv(tmp_path / "movies.csv", index=False)

    result = clean_data.clean_movies()

    toy_story = result[result["movieId"] == 1]
    assert toy_story["title"].tolist() == ["Toy Story (1995)"] * 3
    assert toy_story["genres"].tolist() == ["Animation", "Children", "Comedy"]

    no_genre = result[result["movieId"] == 2]
    assert len(no_genre) == 1
    assert pd.isna(no_genre["genres"].iloc[0])


def test_clean_ratings_writes_clean_csv(tmp_path, monkeypatch):
    monkeypatch.setattr(clean_data, "RAW_DIR", tmp_path)
    monkeypatch.setattr(clean_data, "PROCESSED_DIR", tmp_path)

    pd.DataFrame([
        {"userId": 1, "movieId": 10, "rating": 4.0, "timestamp": 964982703},
        {"userId": 2, "movieId": 10, "rating": 3.5, "timestamp": 964982704},
    ]).to_csv(tmp_path / "ratings.csv", index=False)

    clean_data.clean_ratings(chunk_size=1)

    output = pd.read_csv(tmp_path / "ratings_clean.csv")
    assert len(output) == 2
    assert list(output.columns) == ["userId", "movieId", "rating", "timestamp"]
    assert output["rating"].tolist() == [4.0, 3.5]
    # timestamp should be ISO datetime string in CSV
    assert str(output["timestamp"].iloc[0]).startswith("2000-")


def test_clean_ratings_rejects_invalid_rating(tmp_path, monkeypatch):
    monkeypatch.setattr(clean_data, "RAW_DIR", tmp_path)
    monkeypatch.setattr(clean_data, "PROCESSED_DIR", tmp_path)

    pd.DataFrame([
        {"userId": 1, "movieId": 10, "rating": 7.0, "timestamp": 964982703},
    ]).to_csv(tmp_path / "ratings.csv", index=False)

    with pytest.raises(ValueError, match="rentang 0.5"):
        clean_data.clean_ratings(chunk_size=1)
