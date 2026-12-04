-- ETL: populate warehouse.* from public.*
-- Run against the `cinestream` database after public tables are loaded.
-- Warning: this can take a while on 32M ratings.

BEGIN;

-- Reset warehouse tables
TRUNCATE TABLE warehouse.fact_ratings;
TRUNCATE TABLE warehouse.dim_time RESTART IDENTITY CASCADE;
TRUNCATE TABLE warehouse.dim_users RESTART IDENTITY CASCADE;
TRUNCATE TABLE warehouse.dim_movies RESTART IDENTITY CASCADE;

-- Dimensions
INSERT INTO warehouse.dim_movies (movie_id, title)
SELECT movie_id, title
FROM public.movies;

INSERT INTO warehouse.dim_users (user_id)
SELECT DISTINCT user_id
FROM public.ratings
ORDER BY user_id;

INSERT INTO warehouse.dim_time (rating_date, rating_year, rating_month, rating_day)
SELECT DISTINCT
    (r."timestamp" AT TIME ZONE 'UTC')::date AS rating_date,
    EXTRACT(YEAR  FROM (r."timestamp" AT TIME ZONE 'UTC'))::int AS rating_year,
    EXTRACT(MONTH FROM (r."timestamp" AT TIME ZONE 'UTC'))::int AS rating_month,
    EXTRACT(DAY   FROM (r."timestamp" AT TIME ZONE 'UTC'))::int AS rating_day
FROM public.ratings r
ORDER BY rating_date;

-- Fact
INSERT INTO warehouse.fact_ratings (user_key, movie_key, time_key, rating)
SELECT
    du.user_key,
    dm.movie_key,
    dt.time_key,
    r.rating
FROM public.ratings r
JOIN warehouse.dim_users  du ON du.user_id = r.user_id
JOIN warehouse.dim_movies dm ON dm.movie_id = r.movie_id
JOIN warehouse.dim_time   dt ON dt.rating_date = (r."timestamp" AT TIME ZONE 'UTC')::date;

ANALYZE warehouse.dim_movies;
ANALYZE warehouse.dim_users;
ANALYZE warehouse.dim_time;
ANALYZE warehouse.fact_ratings;

COMMIT;
